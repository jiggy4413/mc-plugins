package io.github.jiggy4413.prisoncore.menu;

import io.github.jiggy4413.prisoncore.util.Feedback;
import io.github.jiggy4413.prisoncore.util.ItemTemplate;
import io.github.jiggy4413.prisoncore.util.Text;
import io.github.jiggy4413.prisoncore.util.YamlFile;
import java.io.File;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Sound;
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.MemoryConfiguration;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.Action;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.player.PlayerChangedWorldEvent;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.event.player.PlayerDropItemEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerRespawnEvent;
import org.bukkit.event.player.PlayerSwapHandItemsEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.PlayerInventory;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.java.JavaPlugin;

/**
 * The server menu: an item in the last hotbar slot that opens a menu of shortcuts (mines, kits, store,
 * cosmetics, vaults ...), plus a kits menu built from EssentialsX's kits. Settings: server-menu.yml.
 */
public final class ServerMenu implements Listener, CommandExecutor {

    public static final String FILE = "server-menu.yml";

    private final JavaPlugin plugin;
    private final NamespacedKey key;
    private FileConfiguration config;

    public ServerMenu(JavaPlugin plugin) {
        this.plugin = plugin;
        this.key = new NamespacedKey(plugin, "server_menu");
    }

    public String load() {
        YamlFile f = YamlFile.load(plugin, FILE);
        if (f.problem != null) {
            plugin.getLogger().severe(FILE + " has a mistake: " + f.problem);
            if (config == null) {
                config = YamlFile.builtIn(plugin, FILE);
            }
            return FILE + " has a mistake, so the server menu didn't change: " + f.problem;
        }
        config = f.config;
        for (Player p : Bukkit.getOnlinePlayers()) {
            giveItem(p);
        }
        return null;
    }

    // ------------------------------------------------------------------ the hotbar item

    private int slot() {
        return Math.max(0, Math.min(8, config.getInt("item.slot", 8)));
    }

    private boolean enabledFor(Player p) {
        if (!config.getBoolean("item.enabled", true)) {
            return false;
        }
        for (String w : config.getStringList("item.disabled-worlds")) {
            if (w.equalsIgnoreCase(p.getWorld().getName())) {
                return false;
            }
        }
        return true;
    }

    public boolean isMenuItem(ItemStack item) {
        if (item == null || item.getType() == Material.AIR || !item.hasItemMeta()) {
            return false;
        }
        return item.getItemMeta().getPersistentDataContainer().has(key, PersistentDataType.BYTE);
    }

    private ItemStack makeItem(Player p) {
        ConfigurationSection s = config.getConfigurationSection("item");
        ItemStack item = ItemTemplate.of(s).build(p, Collections.<String, String>emptyMap(), null);
        ItemMeta meta = item.getItemMeta();
        if (meta != null) {
            meta.getPersistentDataContainer().set(key, PersistentDataType.BYTE, (byte) 1);
            item.setItemMeta(meta);
        }
        return item;
    }

    /** Puts the menu item in its slot (moving whatever was there), and removes stray copies. */
    public void giveItem(Player p) {
        PlayerInventory inv = p.getInventory();
        int slot = slot();
        boolean enabled = enabledFor(p);
        for (int i = 0; i < inv.getSize(); i++) {
            if (isMenuItem(inv.getItem(i)) && (!enabled || i != slot)) {
                inv.setItem(i, null);
            }
        }
        if (isMenuItem(inv.getItemInOffHand())) {
            inv.setItemInOffHand(null);
        }
        if (!enabled) {
            return;
        }
        ItemStack there = inv.getItem(slot);
        ItemStack fresh = makeItem(p);
        if (isMenuItem(there)) {
            inv.setItem(slot, fresh); // refresh the look after a config change
            return;
        }
        inv.setItem(slot, fresh);
        if (there != null && there.getType() != Material.AIR) {
            for (ItemStack left : inv.addItem(there).values()) {
                p.getWorld().dropItemNaturally(p.getLocation(), left);
            }
        }
    }

    private void giveLater(final Player p) {
        Bukkit.getScheduler().runTaskLater(plugin, new Runnable() {
            @Override
            public void run() {
                if (p.isOnline()) {
                    giveItem(p);
                }
            }
        }, 2L);
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent e) {
        giveLater(e.getPlayer());
    }

    @EventHandler
    public void onRespawn(PlayerRespawnEvent e) {
        giveLater(e.getPlayer());
    }

    @EventHandler
    public void onWorld(PlayerChangedWorldEvent e) {
        giveLater(e.getPlayer());
    }

    @EventHandler(priority = EventPriority.LOW)
    public void onUse(PlayerInteractEvent e) {
        if (e.getHand() != EquipmentSlot.HAND || !isMenuItem(e.getItem())) {
            return;
        }
        e.setCancelled(true);
        if (e.getAction() == Action.RIGHT_CLICK_AIR || e.getAction() == Action.RIGHT_CLICK_BLOCK) {
            openMain(e.getPlayer());
        }
    }

    @EventHandler(priority = EventPriority.LOW)
    public void onUseOnEntity(PlayerInteractEntityEvent e) {
        if (e.getHand() == EquipmentSlot.HAND && isMenuItem(e.getPlayer().getInventory().getItemInMainHand())) {
            e.setCancelled(true);
            openMain(e.getPlayer());
        }
    }

    @EventHandler(priority = EventPriority.LOW)
    public void onDrop(PlayerDropItemEvent e) {
        if (isMenuItem(e.getItemDrop().getItemStack())) {
            e.setCancelled(true);
        }
    }

    @EventHandler(priority = EventPriority.LOW)
    public void onSwapHands(PlayerSwapHandItemsEvent e) {
        if (isMenuItem(e.getOffHandItem()) || isMenuItem(e.getMainHandItem())) {
            e.setCancelled(true);
        }
    }

    @EventHandler
    public void onDeath(PlayerDeathEvent e) {
        List<ItemStack> drops = e.getDrops();
        for (int i = drops.size() - 1; i >= 0; i--) {
            if (isMenuItem(drops.get(i))) {
                drops.remove(i);
            }
        }
    }

    /** The item can't be moved, swapped or put in a chest; clicking it in the inventory opens the menu. */
    @EventHandler(priority = EventPriority.LOW)
    public void onInventoryClick(InventoryClickEvent e) {
        if (!(e.getWhoClicked() instanceof Player)) {
            return;
        }
        Player p = (Player) e.getWhoClicked();
        if (p.getGameMode() == GameMode.CREATIVE) {
            return; // creative inventory clicks can't be cancelled cleanly; it comes back on rejoin
        }
        boolean current = isMenuItem(e.getCurrentItem());
        boolean cursor = isMenuItem(e.getCursor());
        boolean hotbarSwap = (e.getClick() == ClickType.NUMBER_KEY && isMenuItem(p.getInventory().getItem(e.getHotbarButton())))
                || (e.getClick() == ClickType.SWAP_OFFHAND && current);
        if (!current && !cursor && !hotbarSwap) {
            return;
        }
        e.setCancelled(true);
        // only from the player's own inventory screen, so it never replaces another plugin's menu
        if (current && e.getView().getTopInventory().getType() == org.bukkit.event.inventory.InventoryType.CRAFTING
                && (e.getClick() == ClickType.LEFT || e.getClick() == ClickType.RIGHT)) {
            openLater(p, null);
        }
    }

    @EventHandler(priority = EventPriority.LOW)
    public void onInventoryDrag(InventoryDragEvent e) {
        if (isMenuItem(e.getOldCursor())) {
            e.setCancelled(true);
        }
    }

    // ------------------------------------------------------------------ menus

    /** Our menus. "kits" = the kits page, otherwise the main page. Slot -> button/kit id. */
    static final class MenuHolder implements InventoryHolder {
        final String page;
        final Map<Integer, String> actions = new HashMap<Integer, String>();
        Inventory inventory;

        MenuHolder(String page) {
            this.page = page;
        }

        @Override
        public Inventory getInventory() {
            return inventory;
        }
    }

    private void openLater(final Player p, final String page) {
        Bukkit.getScheduler().runTask(plugin, new Runnable() {
            @Override
            public void run() {
                if (!p.isOnline()) {
                    return;
                }
                if ("kits".equals(page)) {
                    openKits(p);
                } else if ("vaults".equals(page)) {
                    openVaults(p);
                } else {
                    openMain(p);
                }
            }
        });
    }

    private void fill(Inventory inv, Player p, ConfigurationSection filler) {
        if (filler == null) {
            return;
        }
        ItemStack pane = ItemTemplate.of(filler).build(p, Collections.<String, String>emptyMap(), null);
        for (int i = 0; i < inv.getSize(); i++) {
            if (inv.getItem(i) == null) {
                inv.setItem(i, pane);
            }
        }
    }

    public void openMain(Player p) {
        int rows = Math.max(1, Math.min(6, config.getInt("menu.rows", 3)));
        MenuHolder holder = new MenuHolder("main");
        Inventory inv = Bukkit.createInventory(holder, rows * 9, Text.color(p, config.getString("menu.title", "Menu")));
        holder.inventory = inv;
        ConfigurationSection buttons = config.getConfigurationSection("menu.buttons");
        if (buttons != null) {
            for (String id : buttons.getKeys(false)) {
                ConfigurationSection b = buttons.getConfigurationSection(id);
                if (b == null) {
                    continue;
                }
                String perm = b.getString("permission", "");
                if (!perm.isEmpty() && !p.hasPermission(perm)) {
                    continue;
                }
                int slot = b.getInt("slot", -1);
                if (slot < 0 || slot >= inv.getSize()) {
                    continue;
                }
                inv.setItem(slot, ItemTemplate.of(b).build(p, Collections.<String, String>emptyMap(), null));
                holder.actions.put(slot, id);
            }
        }
        fill(inv, p, config.getConfigurationSection("menu.filler"));
        p.openInventory(inv);
    }

    public void openKits(Player p) {
        ConfigurationSection km = config.getConfigurationSection("kits-menu");
        int rows = Math.max(1, Math.min(6, km == null ? 4 : km.getInt("rows", 4)));
        MenuHolder holder = new MenuHolder("kits");
        Inventory inv = Bukkit.createInventory(holder, rows * 9,
                Text.color(p, km == null ? "Kits" : km.getString("title", "Kits")));
        holder.inventory = inv;

        Map<String, ConfigurationSection> kits = shownKits(km, essentialsKits());
        List<Integer> free = new ArrayList<Integer>(km == null ? Collections.<Integer>emptyList() : km.getIntegerList("slots"));
        ConfigurationSection overrides = config.getConfigurationSection("kits");
        // kits with their own slot first, so the auto slots skip them
        for (String name : kits.keySet()) {
            ConfigurationSection o = overrides == null ? null : overrides.getConfigurationSection(name);
            if (o != null && o.isInt("slot")) {
                free.remove(Integer.valueOf(o.getInt("slot")));
            }
        }
        for (Map.Entry<String, ConfigurationSection> kit : kits.entrySet()) {
            String name = kit.getKey();
            ConfigurationSection o = overrides == null ? null : overrides.getConfigurationSection(name);
            if (o != null && o.getBoolean("hidden", false)) {
                continue;
            }
            int slot;
            if (o != null && o.isInt("slot")) {
                slot = o.getInt("slot");
            } else if (!free.isEmpty()) {
                slot = free.remove(0);
            } else {
                continue;
            }
            if (slot < 0 || slot >= inv.getSize()) {
                continue;
            }
            inv.setItem(slot, kitIcon(p, name, kit.getValue(), o, km));
            holder.actions.put(slot, "kit:" + name);
        }
        if (km != null && km.isConfigurationSection("back")) {
            int back = km.getInt("back-slot", -1);
            if (back >= 0 && back < inv.getSize()) {
                inv.setItem(back, ItemTemplate.of(km.getConfigurationSection("back"))
                        .build(p, Collections.<String, String>emptyMap(), null));
                holder.actions.put(back, "back");
            }
        }
        fill(inv, p, km == null ? null : km.getConfigurationSection("filler"));
        p.openInventory(inv);
    }

    /**
     * The vaults page: one icon per AxVaults vault the player has (axvaults.vault.<n>), plus locked ones up to
     * vaults-menu.max. Clicking runs vaults-menu.command ("axvault {number}") so AxVaults opens the vault itself.
     */
    public void openVaults(Player p) {
        ConfigurationSection vm = config.getConfigurationSection("vaults-menu");
        int rows = Math.max(2, Math.min(6, vm == null ? 4 : vm.getInt("rows", 4)));
        MenuHolder holder = new MenuHolder("vaults");
        Inventory inv = Bukkit.createInventory(holder, rows * 9,
                Text.color(p, vm == null ? "Vaults" : vm.getString("title", "Vaults")));
        holder.inventory = inv;
        List<Integer> slots = vm == null ? Collections.<Integer>emptyList() : vm.getIntegerList("slots");
        int max = Math.min(slots.size(), vm == null ? 0 : vm.getInt("max", 14));
        boolean showLocked = vm == null || vm.getBoolean("show-locked", true);
        // "highest": axvaults.vault.10 = vaults 1-10 (AxVaults' permission-mode the server uses);
        // "exact": each axvaults.vault.<n> opens only vault n.
        boolean highestMode = !"exact".equalsIgnoreCase(vm == null ? "highest" : vm.getString("permission-mode", "highest"));
        int highest = 0;
        if (highestMode) {
            for (int n = Math.max(max, 100); n >= 1; n--) {
                if (p.hasPermission("axvaults.vault." + n)) {
                    highest = n;
                    break;
                }
            }
        }
        int placed = 0;
        for (int n = 1; n <= max; n++) {
            boolean have = highestMode ? n <= highest : p.hasPermission("axvaults.vault." + n);
            if (!have && !showLocked) {
                continue;
            }
            int slot = slots.get(placed++);
            if (slot < 0 || slot >= inv.getSize()) {
                continue;
            }
            Map<String, String> ph = Collections.singletonMap("{number}", String.valueOf(n));
            ConfigurationSection look = vm == null ? null : vm.getConfigurationSection(have ? "vault" : "locked");
            ItemStack icon = ItemTemplate.of(look).build(p, ph, null);
            if (have) {
                icon.setAmount(Math.min(64, n));
            }
            inv.setItem(slot, icon);
            holder.actions.put(slot, have ? "vault:" + n : "locked");
        }
        if (vm != null && vm.isConfigurationSection("back")) {
            int back = vm.getInt("back-slot", -1);
            if (back >= 0 && back < inv.getSize()) {
                inv.setItem(back, ItemTemplate.of(vm.getConfigurationSection("back"))
                        .build(p, Collections.<String, String>emptyMap(), null));
                holder.actions.put(back, "back");
            }
        }
        fill(inv, p, vm == null ? null : vm.getConfigurationSection("filler"));
        p.openInventory(inv);
    }

    private ItemStack kitIcon(Player p, String name, ConfigurationSection kit, ConfigurationSection override,
                              ConfigurationSection km) {
        String state;
        String cooldown = "";
        long delay = kit.getLong("delay", 0);
        if (!p.hasPermission("essentials.kits." + name.toLowerCase(Locale.ROOT))) {
            state = "locked";
        } else {
            long last = kitTimestamp(p, name);
            if (last <= 0) {
                state = "ready";
            } else if (delay < 0) {
                state = "claimed";
            } else {
                long left = last + delay * 1000L - System.currentTimeMillis();
                if (left > 0) {
                    state = "cooldown";
                    cooldown = formatTime(left);
                } else {
                    state = "ready";
                }
            }
        }
        List<?> items = kit.getList("items", Collections.emptyList());
        Map<String, String> ph = new LinkedHashMap<String, String>();
        ph.put("{kit}", pretty(name));
        ph.put("{status}", state);
        ph.put("{cooldown}", cooldown);
        ph.put("{items}", String.valueOf(items.size()));
        MemoryConfiguration base = new MemoryConfiguration();
        base.set("material", firstMaterial(items).name());
        ConfigurationSection look = km == null ? null : km.getConfigurationSection(state);
        return ItemTemplate.of(override, look, base).build(p, ph, null);
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void onMenuClick(InventoryClickEvent e) {
        InventoryHolder h = e.getView().getTopInventory().getHolder();
        if (!(h instanceof MenuHolder)) {
            return;
        }
        e.setCancelled(true);
        if (!(e.getWhoClicked() instanceof Player) || e.getRawSlot() >= e.getView().getTopInventory().getSize()) {
            return;
        }
        MenuHolder holder = (MenuHolder) h;
        final String action = holder.actions.get(e.getRawSlot());
        if (action == null) {
            return;
        }
        final Player p = (Player) e.getWhoClicked();
        if (!Feedback.page(p)) {
            return; // at most two clicks a second
        }
        if (action.equals("back")) {
            openLater(p, null);
            return;
        }
        if (action.startsWith("vault:")) {
            final String number = action.substring(6);
            final String template = config.getString("vaults-menu.command", "axvault {number}");
            p.closeInventory();
            Bukkit.getScheduler().runTask(plugin, new Runnable() {
                @Override
                public void run() {
                    p.chat("/" + template.trim().replaceFirst("^/", "").replace("{number}", number));
                }
            });
            return;
        }
        if (action.equals("locked")) {
            if (Feedback.deny(p)) {
                p.playSound(p.getLocation(), Sound.ENTITY_VILLAGER_NO, 0.6f, 1f);
                String msg = config.getString("vaults-menu.locked-message", "");
                if (!msg.isEmpty()) {
                    p.sendMessage(Text.color(p, msg));
                }
            }
            return;
        }
        if (action.startsWith("kit:")) {
            final String kit = action.substring(4);
            p.closeInventory();
            Bukkit.getScheduler().runTask(plugin, new Runnable() {
                @Override
                public void run() {
                    p.performCommand("kit " + kit);
                }
            });
            return;
        }
        ConfigurationSection b = config.getConfigurationSection("menu.buttons." + action);
        if (b == null) {
            return;
        }
        p.playSound(p.getLocation(), Sound.UI_BUTTON_CLICK, 0.6f, 1.2f);
        String open = b.getString("open", "");
        if ("kits".equalsIgnoreCase(open) || "vaults".equalsIgnoreCase(open)) {
            openLater(p, open.toLowerCase(Locale.ROOT));
            return;
        }
        final String cmd = b.getString("command", "").trim().replaceFirst("^/", "");
        if (cmd.isEmpty()) {
            return;
        }
        p.closeInventory();
        Bukkit.getScheduler().runTask(plugin, new Runnable() {
            @Override
            public void run() {
                // chat("/...") instead of performCommand: it goes through the normal command path, so commands
                // other plugins take over (PrisonCore's /warps and /ranks menus) open those menus too
                p.chat("/" + cmd.replace("{player}", p.getName()));
            }
        });
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void onMenuDrag(InventoryDragEvent e) {
        if (e.getView().getTopInventory().getHolder() instanceof MenuHolder) {
            e.setCancelled(true);
        }
    }

    /** "/kits" with nothing after it opens the kits menu instead of Essentials' list. */
    @EventHandler(priority = EventPriority.LOWEST, ignoreCancelled = true)
    public void onCommand(PlayerCommandPreprocessEvent e) {
        String[] parts = e.getMessage().substring(1).trim().split("\\s+");
        if (parts.length != 1) {
            return;
        }
        String label = parts[0].toLowerCase(Locale.ROOT);
        int colon = label.indexOf(':');
        if (colon >= 0) {
            label = label.substring(colon + 1);
        }
        for (String c : config.getStringList("kits-menu.open-commands")) {
            if (c.trim().replaceFirst("^/", "").equalsIgnoreCase(label)) {
                if (essentials() == null) {
                    return; // no Essentials, nothing to show
                }
                e.setCancelled(true);
                openKits(e.getPlayer());
                return;
            }
        }
    }

    /** /menu: opens the menu (and gives the item back if it went missing). */
    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (!(sender instanceof Player)) {
            sender.sendMessage("Players only.");
            return true;
        }
        Player p = (Player) sender;
        giveItem(p);
        openMain(p);
        return true;
    }

    // ------------------------------------------------------------------ EssentialsX kits

    private Plugin essentials() {
        Plugin ess = Bukkit.getPluginManager().getPlugin("Essentials");
        return ess != null && ess.isEnabled() ? ess : null;
    }

    /** Kit name -> its section, from plugins/Essentials/kits.yml (or the old "kits:" in config.yml). */
    private Map<String, ConfigurationSection> essentialsKits() {
        Map<String, ConfigurationSection> out = new LinkedHashMap<String, ConfigurationSection>();
        Plugin ess = essentials();
        if (ess == null) {
            return out;
        }
        File file = new File(ess.getDataFolder(), "kits.yml");
        ConfigurationSection kits = null;
        if (file.exists()) {
            kits = YamlConfiguration.loadConfiguration(file).getConfigurationSection("kits");
        }
        if (kits == null) {
            kits = ess.getConfig().getConfigurationSection("kits");
        }
        if (kits == null) {
            return out;
        }
        // Essentials looks kits up in lower case, so "VIP" and "vip" are the same kit and only "vip" is ever given.
        // Show each kit once: the lower-case entry when both exist.
        Map<String, String> byLower = new LinkedHashMap<String, String>();
        for (String name : kits.getKeys(false)) {
            String lower = name.toLowerCase(Locale.ROOT);
            String seen = byLower.get(lower);
            if (seen == null || name.equals(lower)) {
                byLower.put(lower, name);
            }
        }
        for (String name : byLower.values()) {
            ConfigurationSection s = kits.getConfigurationSection(name);
            if (s != null) {
                out.put(name, s);
            }
        }
        return out;
    }

    /**
     * kits-menu.show: only these kits, in this order (owner's rule: donor kits, food and starter; crate kits like
     * fighter/legends and any kit added later stay out until they're added to the list). Empty = every kit.
     */
    private static Map<String, ConfigurationSection> shownKits(ConfigurationSection km, Map<String, ConfigurationSection> all) {
        List<String> show = km == null ? Collections.<String>emptyList() : km.getStringList("show");
        if (show.isEmpty()) {
            return all;
        }
        Map<String, ConfigurationSection> out = new LinkedHashMap<String, ConfigurationSection>();
        for (String want : show) {
            for (Map.Entry<String, ConfigurationSection> e : all.entrySet()) {
                if (e.getKey().equalsIgnoreCase(want.trim()) && !out.containsKey(e.getKey())) {
                    out.put(e.getKey(), e.getValue());
                    break;
                }
            }
        }
        return out;
    }

    /** When the player last claimed this kit (ms), from Essentials' own user data. 0 = never. */
    private long kitTimestamp(Player p, String kit) {
        Plugin ess = essentials();
        if (ess == null) {
            return 0;
        }
        try {
            Method getUser = ess.getClass().getMethod("getUser", Player.class);
            Object user = getUser.invoke(ess, p);
            Method ts = user.getClass().getMethod("getKitTimestamp", String.class);
            Object v = ts.invoke(user, kit.toLowerCase(Locale.ROOT));
            return v instanceof Number ? ((Number) v).longValue() : 0;
        } catch (Throwable t) {
            // older/newer Essentials: read the user file instead
            File f = new File(ess.getDataFolder(), "userdata/" + p.getUniqueId() + ".yml");
            if (!f.exists()) {
                return 0;
            }
            return YamlConfiguration.loadConfiguration(f).getLong("timestamps.kits." + kit.toLowerCase(Locale.ROOT), 0);
        }
    }

    private static Material firstMaterial(List<?> items) {
        for (Object o : items) {
            String s = String.valueOf(o).trim();
            if (s.isEmpty() || s.startsWith("/") || s.startsWith("@") || s.startsWith("$")) {
                continue;
            }
            String tok = s.split("\\s+")[0];
            Material m = Material.matchMaterial(tok);
            if (m == null && tok.indexOf(':') > 0 && !tok.startsWith("minecraft:")) {
                m = Material.matchMaterial(tok.substring(0, tok.indexOf(':'))); // old "id:data" style
            }
            if (m != null && m.isItem() && m != Material.AIR) {
                return m;
            }
        }
        return Material.CHEST;
    }

    private static String pretty(String name) {
        String n = name.replace('_', ' ').replace('-', ' ');
        StringBuilder sb = new StringBuilder();
        for (String w : n.split(" ")) {
            if (w.isEmpty()) {
                continue;
            }
            if (sb.length() > 0) {
                sb.append(' ');
            }
            sb.append(Character.toUpperCase(w.charAt(0))).append(w.substring(1));
        }
        return sb.toString();
    }

    private static String formatTime(long ms) {
        long s = Math.max(1, ms / 1000);
        long d = s / 86400;
        long h = (s % 86400) / 3600;
        long m = (s % 3600) / 60;
        long sec = s % 60;
        if (d > 0) {
            return d + "d " + h + "h";
        }
        if (h > 0) {
            return h + "h " + m + "m";
        }
        if (m > 0) {
            return m + "m " + sec + "s";
        }
        return sec + "s";
    }
}
