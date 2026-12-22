package io.github.jiggy4413.prisoncore.quest;

import io.github.jiggy4413.prisoncore.mines.MineManager;
import io.github.jiggy4413.prisoncore.tokens.Tokens;
import io.github.jiggy4413.prisoncore.util.Feedback;
import io.github.jiggy4413.prisoncore.util.MenuBack;
import io.github.jiggy4413.prisoncore.util.MinedBlocks;
import io.github.jiggy4413.prisoncore.util.Text;
import io.github.jiggy4413.prisoncore.util.YamlFile;
import java.io.File;
import java.io.IOException;
import java.lang.reflect.Method;
import java.text.NumberFormat;
import java.time.DayOfWeek;
import java.time.Duration;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.temporal.TemporalAdjusters;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.UUID;
import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.Material;
import org.bukkit.OfflinePlayer;
import org.bukkit.Sound;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockBreakEvent;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemFlag;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.RegisteredServiceProvider;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

/**
 * Mining quests (PrisonCore 2.31.0, owner's design, Dec 2026): daily and weekly goals like "mine 20,000 stone",
 * the SAME for everyone (picked at random from quests.yml's pools, the same picks all day/week even after a
 * restart). Weekly quests are bigger and pay more. Progress counts every block a player mines (including blocks
 * broken by Explosive / Creeping Vines); finished quests are claimed in the /quest(s) menu. /quest and /quests are
 * taken over from the NPC quest plugin (its NPCs don't use commands).
 */
public final class Quests implements Listener {

    enum Period { DAILY, WEEKLY }

    static final class Quest {
        String id;
        Period period;
        String name;
        Set<Material> blocks;      // empty = any block
        long amount;
        Material icon;
        double money;
        long tokens;
        List<String> commands;
        List<String> rewardText;
    }

    private final JavaPlugin plugin;
    private final MineManager mines;
    private final Tokens tokens;
    private YamlConfiguration config = new YamlConfiguration();
    private final File dataFile;

    private final Map<String, Quest> pool = new LinkedHashMap<String, Quest>();   // "daily:id" / "weekly:id"
    /** player -> "periodKey|questKey" -> count */
    private final Map<UUID, Map<String, Long>> progress = new HashMap<UUID, Map<String, Long>>();
    private final Map<UUID, Set<String>> claimed = new HashMap<UUID, Set<String>>();
    private boolean dirty;
    private BukkitTask saveTask;

    private Object economy;
    private Method ecoDeposit;

    public Quests(JavaPlugin plugin, MineManager mines, Tokens tokens) {
        this.plugin = plugin;
        this.mines = mines;
        this.tokens = tokens;
        this.dataFile = new File(plugin.getDataFolder(), "quests-data.yml");
        loadData();
        MinedBlocks.listen((p, m) -> count(p, m));   // Explosive / Creeping Vines (always inside a mine)
    }

    // ================================================================== config / data

    public String load() {
        YamlFile f = YamlFile.load(plugin, "quests.yml");
        if (f.config == null) {
            return "quests.yml has a mistake, so quests kept their old settings: " + f.problem;
        }
        config = f.config;
        pool.clear();
        activeCache.clear();
        for (Period per : Period.values()) {
            String name = per.name().toLowerCase(Locale.ROOT);
            ConfigurationSection s = config.getConfigurationSection(name + ".pool");
            if (s == null) {
                continue;
            }
            for (String id : s.getKeys(false)) {
                ConfigurationSection q = s.getConfigurationSection(id);
                if (q == null) {
                    continue;
                }
                Quest x = new Quest();
                x.id = id;
                x.period = per;
                x.name = q.getString("name", id);
                x.blocks = new HashSet<Material>();
                for (String b : q.getStringList("blocks")) {
                    if (b.equalsIgnoreCase("ANY")) {
                        x.blocks.clear();
                        break;
                    }
                    Material m = Material.matchMaterial(b);
                    if (m == null) {
                        plugin.getLogger().warning("quests.yml " + name + "." + id + ": unknown block " + b);
                    } else {
                        x.blocks.add(m);
                    }
                }
                if (x.blocks.isEmpty() && !q.getStringList("blocks").isEmpty()
                        && !q.getStringList("blocks").get(0).equalsIgnoreCase("ANY")) {
                    // every block name was wrong: skip it, or it would count every block like [ANY]
                    plugin.getLogger().warning("quests.yml " + name + "." + id + ": no valid blocks, quest skipped");
                    continue;
                }
                x.amount = Math.max(1, q.getLong("amount", 1000));
                Material icon = Material.matchMaterial(q.getString("icon", x.blocks.isEmpty() ? "DIAMOND_PICKAXE"
                        : x.blocks.iterator().next().name()));
                x.icon = icon == null || !icon.isItem() ? Material.PAPER : icon;
                x.money = q.getDouble("reward.money", 0);
                x.tokens = q.getLong("reward.tokens", 0);
                x.commands = q.getStringList("reward.commands");
                x.rewardText = q.getStringList("reward.describe");
                pool.put(name + ":" + id, x);
            }
        }
        return null;
    }

    private void loadData() {
        YamlConfiguration d = YamlConfiguration.loadConfiguration(dataFile);
        ConfigurationSection ps = d.getConfigurationSection("progress");
        if (ps != null) {
            for (String u : ps.getKeys(false)) {
                try {
                    UUID id = UUID.fromString(u);
                    Map<String, Long> m = new HashMap<String, Long>();
                    ConfigurationSection s = ps.getConfigurationSection(u);
                    for (String k : s.getKeys(false)) {
                        m.put(k.replace(';', '|').replace(',', ':'), s.getLong(k));
                    }
                    progress.put(id, m);
                    claimed.put(id, new HashSet<String>());
                    for (String c : d.getStringList("claimed." + u)) {
                        claimed.get(id).add(c);
                    }
                } catch (IllegalArgumentException ignored) {
                    // skip
                }
            }
        }
    }

    /** Saves, dropping progress from past days/weeks. */
    public void save() {
        Set<String> live = new HashSet<String>();
        live.add(periodKey(Period.DAILY));
        live.add(periodKey(Period.WEEKLY));
        YamlConfiguration d = new YamlConfiguration();
        for (Map.Entry<UUID, Map<String, Long>> e : progress.entrySet()) {
            for (Map.Entry<String, Long> q : e.getValue().entrySet()) {
                if (live.contains(q.getKey().split("\\|", 2)[0])) {
                    // YAML keys can't hold "|" or ":" nicely: store with ; and ,
                    d.set("progress." + e.getKey() + "." + q.getKey().replace('|', ';').replace(':', ','), q.getValue());
                }
            }
            List<String> c = new ArrayList<String>();
            for (String k : claimed.getOrDefault(e.getKey(), Collections.<String>emptySet())) {
                if (live.contains(k.split("\\|", 2)[0])) {
                    c.add(k);
                }
            }
            if (!c.isEmpty()) {
                d.set("claimed." + e.getKey(), c);
            }
        }
        try {
            d.save(dataFile);
            dirty = false;
        } catch (IOException e) {
            plugin.getLogger().warning("Quests: couldn't save quests-data.yml: " + e.getMessage());
        }
    }

    public void start() {
        stop();
        saveTask = Bukkit.getScheduler().runTaskTimer(plugin, () -> {
            if (dirty) {
                save();
            }
        }, 1200L, 1200L);
    }

    public void stop() {
        if (saveTask != null) {
            saveTask.cancel();
            saveTask = null;
        }
        if (dirty) {
            save();
        }
    }

    // ================================================================== periods and today's picks

    private ZoneId zone() {
        try {
            return ZoneId.of(config.getString("timezone", "America/Chicago"));
        } catch (Exception e) {
            return ZoneId.of("America/Chicago");
        }
    }

    /** When the current day / week started (the last reset). */
    private ZonedDateTime periodStart(Period per) {
        ZonedDateTime now = ZonedDateTime.now(zone());
        String[] hm = config.getString(per == Period.DAILY ? "daily.reset-time" : "weekly.reset-time", "00:00").split(":");
        int h = 0, m = 0;
        try {
            h = Integer.parseInt(hm[0].trim());
            m = hm.length > 1 ? Integer.parseInt(hm[1].trim()) : 0;
        } catch (NumberFormatException ignored) {
            // midnight
        }
        ZonedDateTime start = now.withHour(h).withMinute(m).withSecond(0).withNano(0);
        if (per == Period.DAILY) {
            return start.isAfter(now) ? start.minusDays(1) : start;
        }
        DayOfWeek day;
        try {
            day = DayOfWeek.valueOf(config.getString("weekly.reset-day", "SUNDAY").toUpperCase(Locale.ROOT));
        } catch (IllegalArgumentException e) {
            day = DayOfWeek.SUNDAY;
        }
        start = start.with(TemporalAdjusters.previousOrSame(day));
        return start.isAfter(now) ? start.minusWeeks(1) : start;
    }

    private String periodKey(Period per) {
        return (per == Period.DAILY ? "d" : "w") + periodStart(per).toLocalDate();
    }

    private final Map<Period, List<Quest>> activeCache = new HashMap<Period, List<Quest>>();
    private final Map<Period, String> keyCache = new HashMap<Period, String>();
    private long cacheUntil;

    /** This day's / week's quests (cached for 10 s: block breaks call this a lot). */
    List<Quest> active(Period per) {
        refresh();
        return activeCache.get(per);
    }

    private void refresh() {
        long now = System.currentTimeMillis();
        if (now < cacheUntil && !activeCache.isEmpty()) {
            return;
        }
        for (Period per : Period.values()) {
            keyCache.put(per, periodKey(per));
            activeCache.put(per, pick(per));
        }
        cacheUntil = now + 10_000L;
    }

    /** Picked from the pool with a seed from the date, so everyone gets the same ones (even after a restart). */
    private List<Quest> pick(Period per) {
        List<Quest> all = new ArrayList<Quest>();
        for (Quest q : pool.values()) {
            if (q.period == per) {
                all.add(q);
            }
        }
        int n = Math.min(all.size(), Math.max(1, config.getInt(per == Period.DAILY ? "daily.count" : "weekly.count", 3)));
        Collections.shuffle(all, new Random(periodKey(per).hashCode() * 31L + config.getLong("seed", 0)));
        return new ArrayList<Quest>(all.subList(0, n));
    }

    private String key(Quest q) {
        refresh();
        return keyCache.get(q.period) + "|" + q.period.name().toLowerCase(Locale.ROOT) + ":" + q.id;
    }

    long progressOf(UUID u, Quest q) {
        Map<String, Long> m = progress.get(u);
        Long v = m == null ? null : m.get(key(q));
        return v == null ? 0 : v;
    }

    boolean isClaimed(UUID u, Quest q) {
        Set<String> c = claimed.get(u);
        return c != null && c.contains(key(q));
    }

    // ================================================================== counting

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onBreak(BlockBreakEvent event) {
        if (config.getBoolean("only-in-mines", true) && mines.mineAt(event.getBlock()) == null) {
            return;
        }
        count(event.getPlayer(), event.getBlock().getType());
    }

    private void count(Player p, Material m) {
        if (p.getGameMode() == GameMode.CREATIVE || p.getGameMode() == GameMode.SPECTATOR) {
            return;
        }
        for (Period per : Period.values()) {
            for (Quest q : active(per)) {
                if (!q.blocks.isEmpty() && !q.blocks.contains(m)) {
                    continue;
                }
                Map<String, Long> mine = progress.computeIfAbsent(p.getUniqueId(), k -> new HashMap<String, Long>());
                String k = key(q);
                long before = mine.getOrDefault(k, 0L);
                if (before >= q.amount) {
                    continue;
                }
                mine.put(k, before + 1);
                dirty = true;
                if (before + 1 >= q.amount) {
                    p.sendMessage(Text.color(p, config.getString("messages.complete",
                            "&a&lQUEST COMPLETE! &f{quest} &7- claim your reward with &e/quests")
                            .replace("{quest}", Text.color(q.name))));
                    p.playSound(p.getLocation(), Sound.UI_TOAST_CHALLENGE_COMPLETE, 0.6f, 1.2f);
                }
            }
        }
    }

    // ================================================================== claiming

    private boolean payMoney(Player p, double amount) {
        if (amount <= 0) {
            return true;
        }
        try {
            if (economy == null) {
                Class<?> eco = Class.forName("net.milkbowl.vault.economy.Economy");
                RegisteredServiceProvider<?> rsp = Bukkit.getServicesManager().getRegistration(eco);
                if (rsp == null) {
                    return false;
                }
                economy = rsp.getProvider();
                ecoDeposit = eco.getMethod("depositPlayer", OfflinePlayer.class, double.class);
            }
            ecoDeposit.invoke(economy, p, amount);
            return true;
        } catch (Throwable t) {
            plugin.getLogger().warning("Quests couldn't pay money (Vault): " + t);
            return false;
        }
    }

    private void claim(Player p, Quest q) {
        if (isClaimed(p.getUniqueId(), q) || progressOf(p.getUniqueId(), q) < q.amount) {
            return;
        }
        claimed.computeIfAbsent(p.getUniqueId(), k -> new HashSet<String>()).add(key(q));
        dirty = true;
        payMoney(p, q.money);
        if (q.tokens > 0) {
            tokens.add(p, q.tokens);
        }
        for (String cmd : q.commands) {
            String c = cmd.startsWith("/") ? cmd.substring(1) : cmd;
            Bukkit.dispatchCommand(Bukkit.getConsoleSender(), c.replace("{player}", p.getName()));
        }
        p.sendMessage(Text.color(p, config.getString("messages.claimed", "&aClaimed &f{quest}&a!")
                .replace("{quest}", Text.color(q.name))));
        p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_LEVELUP, 0.7f, 1.3f);
        save();
    }

    // ================================================================== menu

    static final class Holder implements InventoryHolder {
        Inventory inv;
        final Map<Integer, Quest> quests = new HashMap<Integer, Quest>();
        int back = -1;

        @Override
        public Inventory getInventory() {
            return inv;
        }
    }

    private static String num(long v) {
        return NumberFormat.getIntegerInstance(Locale.US).format(v);
    }

    private static String left(ZonedDateTime until) {
        Duration d = Duration.between(ZonedDateTime.now(until.getZone()), until);
        long days = d.toDays(), h = d.toHours() % 24, m = d.toMinutes() % 60;
        return days > 0 ? days + "d " + h + "h" : h > 0 ? h + "h " + m + "m" : Math.max(1, m) + "m";
    }

    private ItemStack questItem(Player p, Quest q) {
        long have = Math.min(progressOf(p.getUniqueId(), q), q.amount);
        boolean done = have >= q.amount, got = isClaimed(p.getUniqueId(), q);
        ItemStack it = new ItemStack(got ? Material.LIME_STAINED_GLASS_PANE : q.icon);
        ItemMeta m = it.getItemMeta();
        m.setDisplayName(Text.color(p, q.name));
        List<String> lore = new ArrayList<String>();
        int bars = 20, filled = (int) (bars * have / q.amount);
        StringBuilder bar = new StringBuilder(done ? "&a" : "&e");
        for (int i = 0; i < bars; i++) {
            if (i == filled) {
                bar.append("&8");
            }
            bar.append('|');
        }
        lore.add(Text.color(bar + " &f" + (100 * have / q.amount) + "%"));
        lore.add(Text.color("&7" + num(have) + " / " + num(q.amount)));
        lore.add("");
        lore.add(Text.color("&6&lReward:"));
        if (q.money > 0) {
            lore.add(Text.color("&8- &a$" + num((long) q.money)));
        }
        if (q.tokens > 0) {
            lore.add(Text.color("&8- &e" + num(q.tokens) + " Tokens"));
        }
        for (String r : q.rewardText) {
            lore.add(Text.color("&8- &f" + r));
        }
        lore.add("");
        lore.add(Text.color(got ? "&a&lCLAIMED" : done ? "&a&lCLICK TO CLAIM!" : "&7Keep mining!"));
        m.setLore(lore);
        if (done && !got) {
            m.setEnchantmentGlintOverride(true);
        }
        m.addItemFlags(ItemFlag.values());
        it.setItemMeta(m);
        return it;
    }

    private ItemStack header(Material mat, String name, List<String> lore) {
        ItemStack it = new ItemStack(mat);
        ItemMeta m = it.getItemMeta();
        m.setDisplayName(Text.color(name));
        List<String> l = new ArrayList<String>();
        for (String s : lore) {
            l.add(Text.color(s));
        }
        m.setLore(l);
        m.addItemFlags(ItemFlag.values());
        it.setItemMeta(m);
        return it;
    }

    /** Centre n items in row r (n <= 7). */
    private static int[] row(int r, int n) {
        int[] out = new int[n];
        int start = 9 * r + (9 - (n * 2 - 1)) / 2;
        for (int i = 0; i < n; i++) {
            out[i] = n <= 4 ? start + i * 2 : 9 * r + 1 + i;
        }
        return out;
    }

    public void open(Player p) {
        Holder h = new Holder();
        h.inv = Bukkit.createInventory(h, 45, Text.color(p, config.getString("menu.title", "&8Mining Quests")));
        ItemStack glass = header(Material.GRAY_STAINED_GLASS_PANE, " ", Collections.<String>emptyList());
        for (int i = 0; i < 45; i++) {
            h.inv.setItem(i, glass);
        }
        h.inv.setItem(4, header(Material.CLOCK, "&e&lDaily Quests", java.util.Arrays.asList(
                "&7Quick goals, new ones every day.", "&7Same quests for everyone.", "",
                "&7New quests in: &f" + left(periodStart(Period.DAILY).plusDays(1)))));
        List<Quest> daily = active(Period.DAILY);
        int[] ds = row(1, Math.min(7, daily.size()));
        for (int i = 0; i < ds.length; i++) {
            h.inv.setItem(ds[i], questItem(p, daily.get(i)));
            h.quests.put(ds[i], daily.get(i));
        }
        h.inv.setItem(22, header(Material.NETHER_STAR, "&d&lWeekly Quests", java.util.Arrays.asList(
                "&7Bigger goals, bigger rewards.", "&7Same quests for everyone.", "",
                "&7New quests in: &f" + left(periodStart(Period.WEEKLY).plusWeeks(1)))));
        List<Quest> weekly = active(Period.WEEKLY);
        int[] ws = row(3, Math.min(7, weekly.size()));
        for (int i = 0; i < ws.length; i++) {
            h.inv.setItem(ws[i], questItem(p, weekly.get(i)));
            h.quests.put(ws[i], weekly.get(i));
        }
        if (config.getBoolean("menu.back", true)) {
            h.back = 36;
            h.inv.setItem(36, header(Material.ARROW, "&7Back", Collections.singletonList("&8Back to the server menu")));
        }
        p.openInventory(h.inv);
    }

    @EventHandler
    public void onClick(InventoryClickEvent event) {
        if (!(event.getView().getTopInventory().getHolder() instanceof Holder)) {
            return;
        }
        event.setCancelled(true);
        if (!(event.getWhoClicked() instanceof Player) || event.getRawSlot() >= 45) {
            return;
        }
        Player p = (Player) event.getWhoClicked();
        Holder h = (Holder) event.getView().getTopInventory().getHolder();
        if (event.getRawSlot() == h.back) {
            MenuBack.open(plugin, p);
            return;
        }
        Quest q = h.quests.get(event.getRawSlot());
        if (q == null || !Feedback.page(p)) {
            return;
        }
        if (progressOf(p.getUniqueId(), q) >= q.amount && !isClaimed(p.getUniqueId(), q)) {
            claim(p, q);
            open(p);
        }
    }

    @EventHandler
    public void onDrag(InventoryDragEvent event) {
        if (event.getView().getTopInventory().getHolder() instanceof Holder) {
            event.setCancelled(true);
        }
    }

    /** /quest and /quests open this menu (taken over from the NPC quest plugin, whose NPCs don't use commands). */
    @EventHandler(priority = EventPriority.LOWEST, ignoreCancelled = true)
    public void onCommand(PlayerCommandPreprocessEvent event) {
        String msg = event.getMessage();
        if (msg.length() < 2 || !config.getBoolean("enabled", true)) {
            return;
        }
        String label = msg.substring(1).split(" ", 2)[0].toLowerCase(Locale.ROOT);
        if (label.startsWith("prisoncore:")) {
            label = label.substring(11);
        }
        if (config.getStringList("commands").isEmpty() ? !(label.equals("quest") || label.equals("quests"))
                : !config.getStringList("commands").contains(label)) {
            return;
        }
        event.setCancelled(true);
        open(event.getPlayer());
    }

    /** /prisoncore quests reset <player> (staff, testing). */
    public void resetPlayer(UUID u) {
        progress.remove(u);
        claimed.remove(u);
        dirty = true;
    }
}
