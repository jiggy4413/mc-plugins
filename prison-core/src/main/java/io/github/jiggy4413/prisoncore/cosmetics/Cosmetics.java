package io.github.jiggy4413.prisoncore.cosmetics;

import io.github.jiggy4413.prisoncore.util.Feedback;
import io.github.jiggy4413.prisoncore.util.Text;
import java.io.File;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Sound;
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Display;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemFlag;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataContainer;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.potion.PotionEffectType;
import org.bukkit.scheduler.BukkitTask;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Cosmetics (cosmetics.yml): back blings players unlock from crates and wear from the /cosmetics menu.
 *
 * Unlocks and the worn back bling are saved on the player (persistent data), so they survive logouts and
 * restarts and can't be dropped or lost. A worn back bling is an item display entity (not saved to the
 * world) that follows the player's body every tick, showing the resource pack model behind their back.
 */
public final class Cosmetics implements Listener, CommandExecutor {

    private static final String FILE = "cosmetics.yml";

    private final JavaPlugin plugin;
    private final NamespacedKey ownedKey;
    private final NamespacedKey wornKey;
    private final NamespacedKey selfKey;
    private YamlConfiguration config = new YamlConfiguration();
    private final Map<String, ConfigurationSection> backBlings = new LinkedHashMap<String, ConfigurationSection>();
    private final Map<UUID, ItemDisplay> shown = new HashMap<UUID, ItemDisplay>();
    private final Map<UUID, String> shownId = new HashMap<UUID, String>();
    private BukkitTask task;
    /** Client-side back blings (PacketEvents), by wearer. Null map entries never stored. */
    // read from the network thread by FastTurn, so it has to be thread-safe
    private final Map<UUID, PacketBackBling> packets = new java.util.concurrent.ConcurrentHashMap<UUID, PacketBackBling>();
    /** FastTurn listener (kept as Object so this class still loads without PacketEvents). */
    private Object fastTurn;
    private Boolean packetMode;
    /** Our own copy of each wearer's body rotation, worked out like the game does on players' screens. */
    private final Map<UUID, float[]> body = new HashMap<UUID, float[]>();   // {bodyYaw, lastX, lastZ}

    public Cosmetics(JavaPlugin plugin) {
        this.plugin = plugin;
        this.ownedKey = new NamespacedKey(plugin, "cosmetics_owned");
        this.wornKey = new NamespacedKey(plugin, "backbling");
        this.selfKey = new NamespacedKey(plugin, "backbling_self");
    }

    /** Reads cosmetics.yml. Returns a problem message, or null. */
    public String load() {
        File file = new File(plugin.getDataFolder(), FILE);
        if (!file.exists()) {
            plugin.saveResource(FILE, false);
        }
        config = YamlConfiguration.loadConfiguration(file);
        // size or position may have changed: drop the client-side back blings and let the next tick
        // send them again with the new settings
        for (Map.Entry<UUID, PacketBackBling> e : new ArrayList<Map.Entry<UUID, PacketBackBling>>(packets.entrySet())) {
            Player p = Bukkit.getPlayer(e.getKey());
            if (p != null) {
                for (Player v : viewers(p)) {
                    e.getValue().hide(v);
                }
            }
        }
        packets.clear();
        backBlings.clear();
        ConfigurationSection s = config.getConfigurationSection("back-blings");
        if (s != null) {
            for (String id : s.getKeys(false)) {
                ConfigurationSection c = s.getConfigurationSection(id);
                if (c != null) {
                    backBlings.put(id.toLowerCase(Locale.ROOT), c);
                }
            }
        }
        removeAll();   // rebuilt next tick with the new settings
        return null;
    }

    public void start() {
        stop();
        task = Bukkit.getScheduler().runTaskTimer(plugin, new Runnable() {
            @Override
            public void run() {
                tick();
            }
        }, 1L, 1L);
    }

    public void stop() {
        if (task != null) {
            task.cancel();
            task = null;
        }
        // only touch the FastTurn class when one exists (it needs PacketEvents to load)
        if (fastTurn != null && fastTurn != Boolean.FALSE) {
            try {
                ((FastTurn) fastTurn).unregister();
            } catch (Throwable ignored) {
                // PacketEvents already gone
            }
            fastTurn = null;
        }
        removeAll();
    }

    /**
     * Called by FastTurn on the network thread as soon as a wearer's turn arrives: if the turn swings the
     * body (the head can only lead the body by 50 degrees), turn their back bling on their own screen right
     * away. The normal tick keeps everyone (the wearer too) in sync afterwards.
     */
    void fastTurn(Player p, float head) {
        PacketBackBling b = packets.get(p.getUniqueId());
        if (b == null || !seesOwn(p)) {
            return;
        }
        float body = Float.isNaN(b.selfYaw) ? b.lastYaw : b.selfYaw;
        if (Float.isNaN(body)) {
            return;
        }
        float lead = wrap(head - body);
        if (Math.abs(lead) <= 50f) {
            return;
        }
        body = wrap(body + lead - Math.signum(lead) * 50f);
        b.selfYaw = body;
        b.rotate(p, body);
    }

    // ------------------------------------------------------------------ unlocks (saved on the player)

    private Set<String> owned(Player p) {
        String s = p.getPersistentDataContainer().get(ownedKey, PersistentDataType.STRING);
        Set<String> out = new LinkedHashSet<String>();
        if (s != null) {
            for (String id : s.split(",")) {
                if (!id.trim().isEmpty()) {
                    out.add(id.trim().toLowerCase(Locale.ROOT));
                }
            }
        }
        return out;
    }

    private void saveOwned(Player p, Set<String> ids) {
        StringBuilder sb = new StringBuilder();
        for (String id : ids) {
            if (sb.length() > 0) {
                sb.append(',');
            }
            sb.append(id);
        }
        p.getPersistentDataContainer().set(ownedKey, PersistentDataType.STRING, sb.toString());
    }

    private String worn(Player p) {
        String s = p.getPersistentDataContainer().get(wornKey, PersistentDataType.STRING);
        return s == null || s.isEmpty() ? null : s;
    }

    private void wear(Player p, String id) {
        PersistentDataContainer pdc = p.getPersistentDataContainer();
        if (id == null) {
            pdc.remove(wornKey);
        } else {
            pdc.set(wornKey, PersistentDataType.STRING, id);
        }
    }

    /** /prisoncore cosmetic unlock|lock <player> <id|all|tab> (console / admins, for crate rewards). 2.30.1: `all`
     *  = every back bling, a tab name (special, cosmetics) = every back bling in that tab. */
    public void adminCommand(CommandSender sender, String[] args) {
        if (!sender.hasPermission("prisoncore.admin")) {
            sender.sendMessage(Text.color("&cYou don't have permission to do that."));
            return;
        }
        if (args.length < 4 || !(args[1].equalsIgnoreCase("unlock") || args[1].equalsIgnoreCase("lock"))) {
            sender.sendMessage(Text.color("&cUsage: /prisoncore cosmetic <unlock|lock> <player> <id|all|tab>  &7(ids: "
                    + String.join(", ", backBlings.keySet()) + ")"));
            return;
        }
        Player target = Bukkit.getPlayerExact(args[2]);
        if (target == null) {
            sender.sendMessage(Text.color("&c" + args[2] + " isn't online."));
            return;
        }
        String id = args[3].toLowerCase(Locale.ROOT);
        if (id.equals("all") || tabs().contains(id)) {
            // every back bling (all), or every back bling in one tab (e.g. cosmetics, special)
            Set<String> ids = owned(target);
            int changed = 0;
            for (Map.Entry<String, ConfigurationSection> e : backBlings.entrySet()) {
                if (!id.equals("all") && !tabOf(e.getValue()).equals(id)) {
                    continue;
                }
                if (args[1].equalsIgnoreCase("unlock") ? ids.add(e.getKey()) : ids.remove(e.getKey())) {
                    changed++;
                }
            }
            saveOwned(target, ids);
            String what = id.equals("all") ? "back blings" : id + " back blings";
            if (args[1].equalsIgnoreCase("unlock")) {
                if (changed > 0) {
                    target.sendMessage(Text.color("&aYou unlocked " + changed + " " + what + "! &7Wear them with &f/cosmetics&7."));
                }
                sender.sendMessage(Text.color("&aUnlocked " + changed + " " + what + " for " + target.getName() + "."));
            } else {
                String w = worn(target);
                if (w != null && !ids.contains(w)) {
                    wear(target, null);
                }
                sender.sendMessage(Text.color("&7Took " + changed + " " + what + " from " + target.getName() + "."));
            }
            return;
        }
        ConfigurationSection c = backBlings.get(id);
        if (c == null) {
            sender.sendMessage(Text.color("&cNo cosmetic called " + id + ". Ids: " + String.join(", ", backBlings.keySet())));
            return;
        }
        Set<String> ids = owned(target);
        if (args[1].equalsIgnoreCase("unlock")) {
            boolean isNew = ids.add(id);
            saveOwned(target, ids);
            if (isNew) {
                msg(target, "unlocked", c);
            }
            sender.sendMessage(Text.color("&a" + target.getName() + (isNew ? " unlocked " : " already had ") + id + "."));
        } else {
            ids.remove(id);
            saveOwned(target, ids);
            if (id.equals(worn(target))) {
                wear(target, null);
            }
            sender.sendMessage(Text.color("&7Took " + id + " from " + target.getName() + "."));
        }
    }

    private void msg(Player p, String key, ConfigurationSection c) {
        String m = config.getString("messages." + key, "");
        if (!m.isEmpty()) {
            p.sendMessage(Text.color(p, m.replace("{name}", c == null ? "" : c.getString("name", ""))));
        }
    }

    // ------------------------------------------------------------------ the back bling on the player

    private boolean packetMode() {
        if (packetMode == null) {
            packetMode = Bukkit.getPluginManager().isPluginEnabled("packetevents") && PacketBackBling.available();
            plugin.getLogger().info(packetMode
                    ? "Back blings: client-side riders via PacketEvents (no lag, teleports unaffected)."
                    : "Back blings: PacketEvents not found, using a following entity (may trail slightly).");
        }
        return packetMode;
    }

    private void tick() {
        boolean pm = packetMode();
        if (pm && fastTurn == null) {
            try {
                FastTurn ft = new FastTurn(this);
                ft.register();
                fastTurn = ft;
            } catch (Throwable t) {
                plugin.getLogger().warning("Back blings: couldn't listen for turns (" + t + ")");
                fastTurn = Boolean.FALSE;   // don't try again every tick
            }
        }
        for (Player p : Bukkit.getOnlinePlayers()) {
            String id = worn(p);
            ConfigurationSection c = id == null ? null : backBlings.get(id);
            boolean hide = c == null || p.isDead() || p.getGameMode() == GameMode.SPECTATOR
                    || p.hasPotionEffect(PotionEffectType.INVISIBILITY) || !owned(p).contains(id);
            if (pm) {
                tickPacket(p, hide ? null : id, c);
                continue;
            }
            ItemDisplay d = shown.get(p.getUniqueId());
            if (hide) {
                if (d != null) {
                    remove(p.getUniqueId());
                }
                continue;
            }
            Location at = backLocation(p);
            if (d == null || !d.isValid() || !id.equals(shownId.get(p.getUniqueId())) || d.getWorld() != p.getWorld()) {
                remove(p.getUniqueId());
                d = spawn(at, c);
                shown.put(p.getUniqueId(), d);
                if (!seesOwn(p)) {
                    p.hideEntity(plugin, d);
                }
                shownId.put(p.getUniqueId(), id);
            } else {
                d.teleport(at);
            }
        }
        // players who left without a quit event (shouldn't happen, but never leave entities behind)
        if (!shown.isEmpty()) {
            for (UUID id : new ArrayList<UUID>(shown.keySet())) {
                if (Bukkit.getPlayer(id) == null) {
                    remove(id);
                }
            }
        }
    }

    // ------------------------------------------------------------------ client-side mode (PacketEvents)

    private List<Player> viewers(Player wearer) {
        List<Player> out = new ArrayList<Player>(wearer.getTrackedBy());
        if (seesOwn(wearer)) {
            out.add(wearer);
        }
        return out;
    }

    // ------------------------------------------------------------------ seeing your own back bling (2.31.4)
    // A back bling can't be glued to the body on a vanilla client: the server can only turn it after the player's
    // turn arrives, so on fast turns it swings into the wearer's own view. Other players never see that (they get
    // body and back bling together). Owner: hide it from the wearer by default; a menu button turns it on (F5).

    boolean seesOwn(Player p) {
        Byte v = p.getPersistentDataContainer().get(selfKey, PersistentDataType.BYTE);
        return v == null ? config.getBoolean("show-own-default", false) : v == 1;
    }

    private void setSeesOwn(Player p, boolean on) {
        p.getPersistentDataContainer().set(selfKey, PersistentDataType.BYTE, (byte) (on ? 1 : 0));
        PacketBackBling b = packets.get(p.getUniqueId());
        if (b != null) {
            if (on) {
                b.show(p, p);
            } else {
                b.hide(p);
            }
        }
        ItemDisplay d = shown.get(p.getUniqueId());
        if (d != null && d.isValid()) {
            if (on) {
                p.showEntity(plugin, d);
            } else {
                p.hideEntity(plugin, d);
            }
        }
    }

    private void tickPacket(Player p, String id, ConfigurationSection c) {
        PacketBackBling b = packets.get(p.getUniqueId());
        if (id == null) {
            if (b != null) {
                packets.remove(p.getUniqueId());
                for (Player v : viewers(p)) {
                    b.hide(v);
                }
            }
            return;
        }
        if (b == null || !b.cosmeticId.equals(id)) {
            if (b != null) {
                for (Player v : viewers(p)) {
                    b.hide(v);
                }
            }
            b = new PacketBackBling(Bukkit.getUnsafe().nextEntityId(), id, icon(c, false),
                    (float) c.getDouble("size", 1.2),
                    (float) (config.getDouble("rider-up", -0.5) + c.getDouble("raise", 0)),   // per back bling `raise:`
                    (float) -c.getDouble("back-offset", config.getDouble("back-offset", 0.32)),   // or its own back-offset
                    c.getBoolean("flip", false));
            packets.put(p.getUniqueId(), b);
            b.lastYaw = bodyYaw(p);
            for (Player v : viewers(p)) {
                b.show(p, v);
            }
            return;
        }
        float yaw = bodyYaw(p);
        b.selfYaw = yaw;
        if (Float.isNaN(b.lastYaw) || Math.abs(wrap(yaw - b.lastYaw)) > 0.3f) {
            b.lastYaw = yaw;
            for (Player v : viewers(p)) {
                b.rotate(v, yaw);
            }
        }
    }

    private static float wrap(float d) {
        d %= 360f;
        if (d >= 180f) {
            d -= 360f;
        }
        if (d < -180f) {
            d += 360f;
        }
        return d;
    }

    /**
     * The body's facing, worked out every tick the same way Minecraft does on players' screens (the server's
     * own copy of a player's body rotation trails behind after fast turns):
     * - while walking, the body turns toward the direction of movement (facing forward when walking backwards)
     * - it eases 30% of the way toward that each tick
     * - and it never lets the head get more than 50 degrees ahead, so fast mouse turns pull it round instantly.
     */
    private float bodyYaw(Player p) {
        Location l = p.getLocation();
        float head = l.getYaw();
        float[] st = body.get(p.getUniqueId());
        if (st == null) {
            st = new float[] {head, (float) l.getX(), (float) l.getZ()};
            body.put(p.getUniqueId(), st);
            return head;
        }
        double dx = l.getX() - st[1], dz = l.getZ() - st[2];
        st[1] = (float) l.getX();
        st[2] = (float) l.getZ();
        float target = st[0];
        if (dx * dx + dz * dz > 0.0025) {
            target = (float) Math.toDegrees(Math.atan2(dz, dx)) - 90f;
            float off = Math.abs(wrap(head - target));
            if (off > 95f && off < 265f) {
                target -= 180f;                                  // walking backwards: body still faces forward
            }
        }
        st[0] += wrap(target - st[0]) * 0.3f;
        float lead = wrap(head - st[0]);
        if (Math.abs(lead) > 50f) {
            st[0] += lead - Math.signum(lead) * 50f;
        }
        st[0] = wrap(st[0]);
        return st[0];
    }

    /** Send the wearer's back bling again (after respawn, world change, teleport...). */
    private void resend(final Player p, long delay) {
        Bukkit.getScheduler().runTaskLater(plugin, new Runnable() {
            @Override
            public void run() {
                PacketBackBling b = packets.remove(p.getUniqueId());
                if (b != null && p.isOnline()) {
                    for (Player v : viewers(p)) {
                        b.hide(v);
                    }
                }
                // the next tick spawns it again for everyone who can see the player
            }
        }, delay);
    }

    @EventHandler
    public void onTrack(final io.papermc.paper.event.player.PlayerTrackEntityEvent event) {
        if (!(event.getEntity() instanceof Player)) {
            return;
        }
        final Player wearer = (Player) event.getEntity();
        final Player viewer = event.getPlayer();
        if (!packets.containsKey(wearer.getUniqueId())) {
            return;
        }
        // after the game has sent the wearer to this viewer
        Bukkit.getScheduler().runTaskLater(plugin, new Runnable() {
            @Override
            public void run() {
                PacketBackBling b = packets.get(wearer.getUniqueId());
                if (b != null && wearer.isOnline() && viewer.isOnline()) {
                    b.show(wearer, viewer);
                }
            }
        }, 2L);
    }

    @EventHandler
    public void onUntrack(io.papermc.paper.event.player.PlayerUntrackEntityEvent event) {
        if (event.getEntity() instanceof Player) {
            PacketBackBling b = packets.get(event.getEntity().getUniqueId());
            if (b != null) {
                b.hide(event.getPlayer());
            }
        }
    }

    @EventHandler(priority = org.bukkit.event.EventPriority.MONITOR, ignoreCancelled = true)
    public void onTeleport(org.bukkit.event.player.PlayerTeleportEvent event) {
        if (packets.containsKey(event.getPlayer().getUniqueId())) {
            resend(event.getPlayer(), 3L);
        }
    }

    @EventHandler
    public void onRespawn(org.bukkit.event.player.PlayerRespawnEvent event) {
        resend(event.getPlayer(), 3L);
    }

    @EventHandler
    public void onWorld(org.bukkit.event.player.PlayerChangedWorldEvent event) {
        resend(event.getPlayer(), 3L);
    }

    // ------------------------------------------------------------------ following-entity mode (fallback)

    private Location backLocation(Player p) {
        Location l = p.getLocation();
        float yaw = bodyYaw(p);
        double rad = Math.toRadians(yaw);
        double fx = -Math.sin(rad), fz = Math.cos(rad);          // the way the body faces
        double back = config.getDouble("back-offset", 0.32);
        double up = config.getDouble("back-height", 1.32) - (p.isSneaking() ? config.getDouble("sneak-drop", 0.18) : 0);
        String wornId = worn(p);
        ConfigurationSection wc = wornId == null ? null : backBlings.get(wornId);
        if (wc != null) {
            up += wc.getDouble("raise", 0);   // per back bling `raise:` (blocks, + = higher)
            back = wc.getDouble("back-offset", back);
        }
        Location at = l.clone().add(-fx * back, up, -fz * back);
        at.setYaw(yaw);
        at.setPitch(0);
        return at;
    }

    private ItemDisplay spawn(Location at, final ConfigurationSection c) {
        final ItemStack model = icon(c, false);
        final float size = (float) c.getDouble("size", 1.2);
        return at.getWorld().spawn(at, ItemDisplay.class, new java.util.function.Consumer<ItemDisplay>() {
            @Override
            public void accept(ItemDisplay d) {
                d.setPersistent(false);
                d.setItemStack(model);
                d.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.FIXED);
                d.setBillboard(Display.Billboard.FIXED);
                d.setTeleportDuration(2);                         // smooth movement between ticks
                d.setTransformation(new Transformation(new Vector3f(0, 0, 0),
                        c.getBoolean("flip", false) ? new Quaternionf().rotateY((float) Math.PI) : new Quaternionf(),
                        new Vector3f(size, size, size), new Quaternionf()));
                d.setViewRange(0.6f);
            }
        });
    }

    private void remove(UUID id) {
        ItemDisplay d = shown.remove(id);
        shownId.remove(id);
        if (d != null && d.isValid()) {
            d.remove();
        }
    }

    private void removeAll() {
        for (UUID id : new ArrayList<UUID>(shown.keySet())) {
            remove(id);
        }
        for (Map.Entry<UUID, PacketBackBling> e : new ArrayList<Map.Entry<UUID, PacketBackBling>>(packets.entrySet())) {
            Player p = Bukkit.getPlayer(e.getKey());
            if (p != null) {
                for (Player v : viewers(p)) {
                    e.getValue().hide(v);
                }
            }
        }
        packets.clear();
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        remove(event.getPlayer().getUniqueId());
        packets.remove(event.getPlayer().getUniqueId());   // viewers drop the player and its riders anyway
        body.remove(event.getPlayer().getUniqueId());
    }

    // ------------------------------------------------------------------ /cosmetics menu

    private static final class Holder implements InventoryHolder {
        Inventory inventory;
        int removeSlot;
        int selfSlot = -1;
        int backSlot = -1;
        String tab;
        final Map<Integer, String> tabSlots = new java.util.HashMap<Integer, String>();
        final List<String> slots = new ArrayList<String>();

        @Override
        public Inventory getInventory() {
            return inventory;
        }
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (!(sender instanceof Player)) {
            sender.sendMessage("Only players can use this.");
            return true;
        }
        open((Player) sender, null);
        return true;
    }

    // ------------------------------------------------------------------ tabs (2.30.0)
    // Each back bling has `tab:` in cosmetics.yml (default "special"); menu.tabs lists the tabs in order. The owner's
    // split: Special (limited crates like Winter) and Cosmetics (the year-round Cosmetics Crate).

    private List<String> tabs() {
        List<String> out = new ArrayList<String>();
        ConfigurationSection s = config.getConfigurationSection("menu.tabs");
        if (s != null) {
            out.addAll(s.getKeys(false));
        }
        if (out.isEmpty()) {
            out.add("special");
            out.add("cosmetics");
        }
        return out;
    }

    private String tabOf(ConfigurationSection c) {
        return c.getString("tab", tabs().get(0)).toLowerCase(Locale.ROOT);
    }

    /** The back blings in one tab, in cosmetics.yml order (only owned ones when menu.locked is hide). */
    private List<String> inTab(Player p, String tab) {
        Set<String> mine = owned(p);
        List<String> out = new ArrayList<String>();
        for (Map.Entry<String, ConfigurationSection> e : backBlings.entrySet()) {
            if (tabOf(e.getValue()).equals(tab) && (!hideLocked() || mine.contains(e.getKey()))) {
                out.add(e.getKey());
            }
        }
        return out;
    }

    private void open(Player p, String tab) {
        Holder h = new Holder();
        List<String> tabs = tabs();
        h.tab = tab != null && tabs.contains(tab) ? tab : tabs.get(0);
        // up to 5 rows of 7 back blings, then the bottom row: Back, tab buttons, Remove
        int shown = inTab(p, h.tab).size();
        int rows = Math.max(1, Math.min(5, (shown + 6) / 7));
        int size = 9 * (rows + 1);
        h.removeSlot = size - 5;
        h.selfSlot = size - 1;   // bottom right: see your own back bling on/off
        // back button (bottom left): goes to the server menu by default (cosmetics.yml menu.back)
        h.backSlot = config.getBoolean("menu.back.enabled", true) ? size - 9 : -1;
        if (tabs.size() > 1) {
            int[] spots = tabs.size() == 2 ? new int[] {size - 7, size - 3}
                    : new int[] {size - 8, size - 7, size - 6, size - 4, size - 3, size - 2};
            for (int i = 0; i < Math.min(tabs.size(), spots.length); i++) {
                h.tabSlots.put(spots[i], tabs.get(i));
            }
        }
        Inventory inv = Bukkit.createInventory(h, size, Text.color(p, config.getString("menu.title", "&8Cosmetics")));
        h.inventory = inv;
        fill(p, h);
        p.openInventory(inv);
    }

    private void fill(Player p, Holder h) {
        Inventory inv = h.inventory;
        inv.clear();
        h.slots.clear();
        ItemStack glass = new ItemStack(Material.GRAY_STAINED_GLASS_PANE);
        ItemMeta gm = glass.getItemMeta();
        gm.setDisplayName(" ");
        glass.setItemMeta(gm);
        for (int i = 0; i < inv.getSize(); i++) {
            inv.setItem(i, glass);
            h.slots.add(null);
        }
        Set<String> mine = owned(p);
        String wearing = worn(p);
        int rows = inv.getSize() / 9 - 1;
        int[] layout = new int[rows * 7];
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < 7; c++) {
                layout[r * 7 + c] = 9 * r + 1 + c;
            }
        }
        int n = 0;
        for (String id : inTab(p, h.tab)) {
            if (n >= layout.length) {
                break;
            }
            Map.Entry<String, ConfigurationSection> e = new java.util.AbstractMap.SimpleEntry<String, ConfigurationSection>(id, backBlings.get(id));
            boolean have = mine.contains(id);
            boolean mystery = !have && "mystery".equalsIgnoreCase(config.getString("menu.locked", "mystery"));
            ItemStack it = mystery ? mysteryIcon(p) : icon(e.getValue(), true);
            ItemMeta m = it.getItemMeta();
            List<String> lore = m.hasLore() ? new ArrayList<String>(m.getLore()) : new ArrayList<String>();
            lore.add("");
            if (!have) {
                lore.add(Text.color("&c&lLOCKED"));
            } else if (id.equals(wearing)) {
                lore.add(Text.color("&a&lWEARING &7(click to remove)"));
                m.setEnchantmentGlintOverride(true);
            } else {
                lore.add(Text.color("&eClick to wear"));
            }
            m.setLore(lore);
            it.setItemMeta(m);
            inv.setItem(layout[n], it);
            h.slots.set(layout[n], id);
            n++;
        }
        ItemStack none = new ItemStack(Material.BARRIER);
        ItemMeta nm = none.getItemMeta();
        nm.setDisplayName(Text.color("&cRemove back bling"));
        none.setItemMeta(nm);
        inv.setItem(h.removeSlot, none);
        if (h.selfSlot >= 0) {
            boolean own = seesOwn(p);
            ItemStack eye = new ItemStack(own ? Material.ENDER_EYE : Material.ENDER_PEARL);
            ItemMeta em = eye.getItemMeta();
            em.setDisplayName(Text.color(own ? "&aSee your own back bling: ON" : "&7See your own back bling: OFF"));
            em.setLore(java.util.Arrays.asList(Text.color("&7Others always see it. Turn this on"),
                    Text.color("&7to see it yourself in third person (F5)."), "", Text.color("&eClick to turn " + (own ? "off" : "on"))));
            eye.setItemMeta(em);
            inv.setItem(h.selfSlot, eye);
        }
        for (Map.Entry<Integer, String> ts : h.tabSlots.entrySet()) {
            String tid = ts.getValue();
            String path = "menu.tabs." + tid + ".";
            Material tm = Material.matchMaterial(config.getString(path + "icon", tid.equals("special") ? "NETHER_STAR" : "ARMOR_STAND"));
            ItemStack tb = new ItemStack(tm == null || !tm.isItem() ? Material.PAPER : tm);
            ItemMeta tmeta = tb.getItemMeta();
            tmeta.setDisplayName(Text.color(p, config.getString(path + "name", tid)));
            List<String> tl = new ArrayList<String>();
            for (String line : config.getStringList(path + "lore")) {
                tl.add(Text.color(p, line));
            }
            int have = 0, all = 0;
            for (Map.Entry<String, ConfigurationSection> e : backBlings.entrySet()) {
                if (tabOf(e.getValue()).equals(tid)) {
                    all++;
                    if (mine.contains(e.getKey())) {
                        have++;
                    }
                }
            }
            tl.add(Text.color("&7Unlocked: &f" + have + "/" + all));
            tl.add("");
            tl.add(Text.color(tid.equals(h.tab) ? "&a&lVIEWING" : "&eClick to view"));
            tmeta.setLore(tl);
            if (tid.equals(h.tab)) {
                tmeta.setEnchantmentGlintOverride(true);
            }
            tmeta.addItemFlags(ItemFlag.values());
            tb.setItemMeta(tmeta);
            inv.setItem(ts.getKey(), tb);
        }
        if (h.backSlot >= 0) {
            Material bm = Material.matchMaterial(config.getString("menu.back.material", "ARROW"));
            ItemStack back = new ItemStack(bm == null ? Material.ARROW : bm);
            ItemMeta bmeta = back.getItemMeta();
            bmeta.setDisplayName(Text.color(p, config.getString("menu.back.name", "&7Back")));
            back.setItemMeta(bmeta);
            inv.setItem(h.backSlot, back);
        }
    }

    /** menu.locked: "hide" = locked back blings aren't in the menu at all. */
    private boolean hideLocked() {
        return "hide".equalsIgnoreCase(config.getString("menu.locked", "mystery"));
    }

    /** The "???" icon a locked back bling shows as (menu.locked: mystery), so players can't see what it is. */
    private ItemStack mysteryIcon(Player p) {
        Material mat = Material.matchMaterial(config.getString("menu.mystery-icon", "GRAY_DYE"));
        ItemStack it = new ItemStack(mat == null || !mat.isItem() ? Material.GRAY_DYE : mat);
        ItemMeta m = it.getItemMeta();
        m.setDisplayName(Text.color(p, config.getString("menu.mystery-name", "&8&l???")));
        List<String> lore = new ArrayList<String>();
        List<String> cfg = config.isList("menu.mystery-lore") ? config.getStringList("menu.mystery-lore")
                : java.util.Arrays.asList("&7A mystery back bling.", "&7Find it in a crate to see what it is.");
        for (String line : cfg) {
            lore.add(Text.color(p, line));
        }
        m.setLore(lore);
        m.addItemFlags(ItemFlag.values());
        it.setItemMeta(m);
        return it;
    }

    private ItemStack icon(ConfigurationSection c, boolean withText) {
        ItemStack it = new ItemStack(Material.PAPER);
        ItemMeta m = it.getItemMeta();
        NamespacedKey model = NamespacedKey.fromString(c.getString("item-model", "minecraft:paper").toLowerCase(Locale.ROOT));
        if (model != null) {
            m.setItemModel(model);
        }
        if (withText) {
            m.setDisplayName(Text.color(c.getString("name", "Back bling")));
            List<String> lore = new ArrayList<String>();
            for (String line : c.getStringList("lore")) {
                lore.add(Text.color(line));
            }
            m.setLore(lore);
        }
        m.addItemFlags(ItemFlag.values());
        it.setItemMeta(m);
        return it;
    }

    @EventHandler
    public void onClick(InventoryClickEvent event) {
        if (!(event.getView().getTopInventory().getHolder() instanceof Holder)) {
            return;
        }
        event.setCancelled(true);
        if (!(event.getWhoClicked() instanceof Player) || event.getClickedInventory() != event.getView().getTopInventory()) {
            return;
        }
        Player p = (Player) event.getWhoClicked();
        Holder h = (Holder) event.getView().getTopInventory().getHolder();
        int slot = event.getRawSlot();
        if (slot == h.backSlot) {
            final String cmd = config.getString("menu.back.command", "menu").trim().replaceFirst("^/", "");
            final Player who = p;
            p.closeInventory();
            if (!cmd.isEmpty()) {
                Bukkit.getScheduler().runTask(plugin, new Runnable() {
                    @Override
                    public void run() {
                        who.performCommand(cmd);
                    }
                });
            }
            return;
        }
        if (h.tabSlots.containsKey(slot)) {
            String tid = h.tabSlots.get(slot);
            if (!tid.equals(h.tab) && Feedback.page(p)) {
                p.playSound(p.getLocation(), Sound.UI_BUTTON_CLICK, 0.6f, 1.2f);
                open(p, tid);
            }
            return;
        }
        if (slot == h.selfSlot) {
            if (Feedback.page(p)) {
                setSeesOwn(p, !seesOwn(p));
                p.playSound(p.getLocation(), Sound.UI_BUTTON_CLICK, 0.6f, 1.0f);
                fill(p, h);
            }
            return;
        }
        if (slot == h.removeSlot) {
            if (worn(p) != null) {
                wear(p, null);
                msg(p, "removed", null);
                p.playSound(p.getLocation(), Sound.UI_BUTTON_CLICK, 0.6f, 1.0f);
            }
            fill(p, h);
            return;
        }
        String id = slot >= 0 && slot < h.slots.size() ? h.slots.get(slot) : null;
        if (id == null) {
            return;
        }
        ConfigurationSection c = backBlings.get(id);
        if (!owned(p).contains(id)) {
            if (Feedback.deny(p)) {
                msg(p, "locked", c);
                p.playSound(p.getLocation(), Sound.ENTITY_VILLAGER_NO, 0.6f, 1.0f);
            }
            return;
        }
        if (id.equals(worn(p))) {
            wear(p, null);
            msg(p, "removed", c);
        } else {
            wear(p, id);
            msg(p, "equipped", c);
        }
        p.playSound(p.getLocation(), Sound.ITEM_ARMOR_EQUIP_GENERIC, 0.7f, 1.2f);
        fill(p, h);
    }

    @EventHandler
    public void onDrag(InventoryDragEvent event) {
        if (event.getView().getTopInventory().getHolder() instanceof Holder) {
            event.setCancelled(true);
        }
    }

    /** The cosmetic's menu icon (name + lore), or null if there's no such cosmetic. */
    public ItemStack menuIcon(String id) {
        ConfigurationSection c = backBlings.get(id.toLowerCase(Locale.ROOT));
        return c == null ? null : icon(c, true);
    }

    /** Unlocks a cosmetic for a player (from the admin items menu). */
    public void unlock(Player p, String id) {
        String key = id.toLowerCase(Locale.ROOT);
        ConfigurationSection c = backBlings.get(key);
        if (c == null) {
            return;
        }
        Set<String> ids = owned(p);
        if (ids.add(key)) {
            saveOwned(p, ids);
            msg(p, "unlocked", c);
        } else {
            p.sendMessage(Text.color("&7You already have " + c.getString("name", key) + "&7."));
        }
    }

    public List<String> ids() {
        return new ArrayList<String>(backBlings.keySet());
    }

    static List<String> list(String... s) {
        return Collections.unmodifiableList(Arrays.asList(s));
    }
}
