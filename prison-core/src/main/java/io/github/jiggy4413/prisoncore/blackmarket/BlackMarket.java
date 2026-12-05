package io.github.jiggy4413.prisoncore.blackmarket;

import io.github.jiggy4413.prisoncore.enchants.SpecialItems;
import io.github.jiggy4413.prisoncore.soulbound.Soulbound;
import io.github.jiggy4413.prisoncore.tokens.Tokens;
import io.github.jiggy4413.prisoncore.util.Feedback;
import io.github.jiggy4413.prisoncore.util.Text;
import java.io.File;
import java.lang.reflect.Method;
import java.text.DecimalFormat;
import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.OfflinePlayer;
import org.bukkit.Sound;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.enchantments.Enchantment;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemFlag;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.RegisteredServiceProvider;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

/**
 * The Black Market (blackmarket.yml): a shop with a few rare items from a pool that changes once a day.
 * Each item has its own price (tokens or money) and a per-player limit per day.
 * Open it for a player with /prisoncore blackmarket <player> (a Citizens NPC runs that from the console).
 */
public final class BlackMarket implements Listener {

    private static final String FILE = "blackmarket.yml";
    private static final String DATA = "blackmarket-data.yml";

    private final JavaPlugin plugin;
    private final Tokens tokens;
    private final SpecialItems specialItems;
    private final Soulbound soulbound;
    private YamlConfiguration config = new YamlConfiguration();
    private YamlConfiguration data = new YamlConfiguration();
    private BukkitTask task;
    private String announcedPeriod;

    private Object economy;
    private Method has;
    private Method withdraw;

    public BlackMarket(JavaPlugin plugin, Tokens tokens, SpecialItems specialItems, Soulbound soulbound) {
        this.plugin = plugin;
        this.tokens = tokens;
        this.specialItems = specialItems;
        this.soulbound = soulbound;
    }

    /** Reads blackmarket.yml (and the saved purchases). Returns a problem message, or null. */
    public String load() {
        File file = new File(plugin.getDataFolder(), FILE);
        if (!file.exists()) {
            plugin.saveResource(FILE, false);
        }
        YamlConfiguration c = new YamlConfiguration();
        try {
            c.load(file);
        } catch (Exception e) {
            return "blackmarket.yml has a mistake: " + e.getMessage();
        }
        config = c;
        File df = new File(plugin.getDataFolder(), DATA);
        if (df.exists()) {
            data = YamlConfiguration.loadConfiguration(df);
        }
        announcedPeriod = period();
        return null;
    }

    /** checks once a minute whether the stock changed, and announces it */
    public void start() {
        stop();
        task = Bukkit.getScheduler().runTaskTimer(plugin, new Runnable() {
            @Override
            public void run() {
                String now = period();
                if (!now.equals(announcedPeriod)) {
                    announcedPeriod = now;
                    String m = config.getString("messages.restocked", "");
                    if (m != null && !m.isEmpty() && !m.equalsIgnoreCase("none")) {
                        Bukkit.broadcastMessage(Text.color(m));
                    }
                    // purchases from older days are no longer needed
                    ConfigurationSection bought = data.getConfigurationSection("bought");
                    if (bought != null) {
                        for (String k : bought.getKeys(false)) {
                            if (!k.equals(now)) {
                                data.set("bought." + k, null);
                            }
                        }
                        save();
                    }
                }
            }
        }, 20L * 30, 20L * 60);
    }

    public void stop() {
        if (task != null) {
            task.cancel();
            task = null;
        }
    }

    private void save() {
        try {
            data.save(new File(plugin.getDataFolder(), DATA));
        } catch (Exception e) {
            plugin.getLogger().warning("Couldn't save " + DATA + ": " + e.getMessage());
        }
    }

    private String msg(String key, String def) {
        return Text.color(config.getString("messages." + key, def));
    }

    // ================================================================== the daily stock

    private ZoneId zone() {
        try {
            return ZoneId.of(config.getString("timezone", "America/Chicago"));
        } catch (Exception e) {
            return ZoneId.systemDefault();
        }
    }

    private LocalTime resetTime() {
        try {
            return LocalTime.parse(config.getString("reset-time", "00:00"));
        } catch (Exception e) {
            return LocalTime.MIDNIGHT;
        }
    }

    /** the day the current stock belongs to, e.g. "2026-11-29" (a day starts at reset-time) */
    String period() {
        ZonedDateTime now = ZonedDateTime.now(zone());
        LocalDate day = now.toLocalDate();
        if (now.toLocalTime().isBefore(resetTime())) {
            day = day.minusDays(1);
        }
        return day.toString();
    }

    private Duration untilRestock() {
        ZonedDateTime now = ZonedDateTime.now(zone());
        ZonedDateTime next = LocalDateTime.of(now.toLocalDate(), resetTime()).atZone(zone());
        if (!next.isAfter(now)) {
            next = next.plusDays(1);
        }
        return Duration.between(now, next);
    }

    /** Today's items: picked from the pool by weight. The same day always gives the same picks (even after a
     *  restart); /prisoncore blackmarket reroll picks again. */
    List<String> stock() {
        ConfigurationSection pool = config.getConfigurationSection("pool");
        List<String> ids = new ArrayList<String>();
        if (pool == null) {
            return ids;
        }
        List<String> left = new ArrayList<String>(pool.getKeys(false));
        String p = period();
        long seed = p.hashCode() * 31L + data.getInt("rerolls." + p, 0) * 7919L + config.getLong("seed", 0);
        Random r = new Random(seed);
        int slots = Math.max(1, config.getInt("items-for-sale", 7));
        Map<String, Integer> inGroup = new HashMap<String, Integer>();
        while (ids.size() < slots && !left.isEmpty()) {
            // entries whose group is already full today can't be picked (e.g. at most 2 of the 3 scroll deals)
            for (int i = left.size() - 1; i >= 0; i--) {
                String g = pool.getString(left.get(i) + ".group", "");
                if (g != null && !g.isEmpty() && config.isSet("groups." + g)
                        && inGroup.getOrDefault(g, 0) >= config.getInt("groups." + g)) {
                    left.remove(i);
                }
            }
            if (left.isEmpty()) {
                break;
            }
            double total = 0;
            for (String k : left) {
                total += Math.max(0, pool.getDouble(k + ".weight", 10));
            }
            if (total <= 0) {
                break;
            }
            double roll = r.nextDouble() * total;
            for (int i = 0; i < left.size(); i++) {
                roll -= Math.max(0, pool.getDouble(left.get(i) + ".weight", 10));
                if (roll <= 0) {
                    String picked = left.remove(i);
                    ids.add(picked);
                    String g = pool.getString(picked + ".group", "");
                    if (g != null && !g.isEmpty()) {
                        inGroup.put(g, inGroup.getOrDefault(g, 0) + 1);
                    }
                    break;
                }
            }
        }
        return ids;
    }

    public void reroll() {
        String p = period();
        data.set("rerolls." + p, data.getInt("rerolls." + p, 0) + 1);
        save();
    }

    private int bought(Player p, String id) {
        return data.getInt("bought." + period() + "." + p.getUniqueId() + "." + id, 0);
    }

    // ================================================================== items

    /** what the player gets (null if the entry only runs commands) */
    private ItemStack reward(ConfigurationSection e, Player p, List<String> problems) {
        String item = e.getString("item", "");
        if (item == null || item.isEmpty()) {
            return null;
        }
        if (item.equalsIgnoreCase("soulbound-scroll")) {
            return soulbound.scroll(Math.max(1, e.getInt("amount", 1)));
        }
        ItemStack it = specialItems.build(item, p, problems);
        if (it == null) {
            Material m = Material.matchMaterial(item);
            if (m == null) {
                problems.add("unknown item " + item);
                return null;
            }
            it = new ItemStack(m);
        }
        it.setAmount(Math.max(1, e.getInt("amount", 1)));
        return it;
    }

    /** the icon in the menu: the reward itself (or the display section), plus price and limit lines */
    private ItemStack icon(ConfigurationSection e, Player p, int boughtToday) {
        List<String> problems = new ArrayList<String>();
        ItemStack it;
        ConfigurationSection d = e.getConfigurationSection("display");
        if (d != null) {
            Material m = Material.matchMaterial(d.getString("material", "PAPER"));
            it = new ItemStack(m == null ? Material.PAPER : m);
            ItemMeta meta = it.getItemMeta();
            if (d.isString("name")) {
                meta.setDisplayName(Text.color(d.getString("name")));
            }
            List<String> lore = new ArrayList<String>();
            for (String l : d.getStringList("lore")) {
                lore.add(Text.color(l));
            }
            meta.setLore(lore);
            String model = d.getString("item-model", "");
            if (model != null && !model.isEmpty() && NamespacedKey.fromString(model) != null) {
                meta.setItemModel(NamespacedKey.fromString(model));
            }
            if (d.getBoolean("glow", false)) {
                meta.addEnchant(Enchantment.UNBREAKING, 1, true);
                meta.addItemFlags(ItemFlag.HIDE_ENCHANTS);
            }
            it.setItemMeta(meta);
        } else {
            it = reward(e, p, problems);
            if (it == null) {
                it = new ItemStack(Material.BARRIER);
            }
        }
        ItemMeta meta = it.getItemMeta();
        List<String> lore = meta.hasLore() ? new ArrayList<String>(meta.getLore()) : new ArrayList<String>();
        int limit = Math.max(1, e.getInt("limit", 1));
        lore.add("");
        lore.add(Text.color(config.getString("menu.price-line", "&7Price: &f{price}").replace("{price}", priceText(e))));
        lore.add(Text.color(config.getString("menu.limit-line", "&7You can buy: &f{left}&7/&f{limit} &7today")
                .replace("{left}", String.valueOf(Math.max(0, limit - boughtToday))).replace("{limit}", String.valueOf(limit))));
        lore.add(Text.color(boughtToday >= limit ? config.getString("menu.sold-out-line", "&cSold out for you today")
                : config.getString("menu.buy-line", "&eClick to buy")));
        meta.setLore(lore);
        it.setItemMeta(meta);
        return it;
    }

    private static boolean money(ConfigurationSection e) {
        return e.getString("currency", "tokens").toLowerCase(Locale.ROOT).startsWith("money");
    }

    private String priceText(ConfigurationSection e) {
        double price = e.getDouble("price", 0);
        return money(e) ? "&a$" + new DecimalFormat("#,##0.##").format(price)
                : "&e" + Tokens.format((long) price) + " tokens";
    }

    // ================================================================== the menu

    private final class Menu implements InventoryHolder {
        final Inventory inventory;
        final Map<Integer, String> slots = new HashMap<Integer, String>();

        Menu(Player p) {
            int rows = Math.max(3, Math.min(6, config.getInt("menu.rows", 3)));
            inventory = Bukkit.createInventory(this, rows * 9, Text.color(config.getString("menu.title", "&8&lBlack Market")));
            render(p);
        }

        @Override
        public Inventory getInventory() {
            return inventory;
        }

        void render(Player p) {
            Material fm = Material.matchMaterial(config.getString("menu.filler", "BLACK_STAINED_GLASS_PANE"));
            ItemStack filler = new ItemStack(fm == null ? Material.BLACK_STAINED_GLASS_PANE : fm);
            ItemMeta fmeta = filler.getItemMeta();
            fmeta.setDisplayName(" ");
            filler.setItemMeta(fmeta);
            for (int i = 0; i < inventory.getSize(); i++) {
                inventory.setItem(i, filler);
            }
            List<Integer> where = config.getIntegerList("menu.item-slots");
            if (where.isEmpty()) {
                where = java.util.Arrays.asList(10, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 24, 25);
            }
            slots.clear();
            List<String> stock = stock();
            for (int i = 0; i < stock.size() && i < where.size(); i++) {
                ConfigurationSection e = config.getConfigurationSection("pool." + stock.get(i));
                if (e == null || where.get(i) >= inventory.getSize()) {
                    continue;
                }
                inventory.setItem(where.get(i), icon(e, p, bought(p, stock.get(i))));
                slots.put(where.get(i), stock.get(i));
            }
            int clock = config.getInt("menu.clock-slot", inventory.getSize() - 5);
            if (clock >= 0 && clock < inventory.getSize()) {
                ItemStack c = new ItemStack(Material.CLOCK);
                ItemMeta m = c.getItemMeta();
                Duration d = untilRestock();
                m.setDisplayName(Text.color(config.getString("menu.clock-name", "&6New stock in &f{time}")
                        .replace("{time}", d.toHours() + "h " + (d.toMinutes() % 60) + "m")));
                List<String> lore = new ArrayList<String>();
                for (String l : config.getStringList("menu.clock-lore")) {
                    lore.add(Text.color(l.replace("{tokens}", Tokens.format(tokens.get(p.getUniqueId())))));
                }
                m.setLore(lore);
                c.setItemMeta(m);
                inventory.setItem(clock, c);
            }
        }

        void click(Player p, int slot) {
            String id = slots.get(slot);
            if (id == null) {
                return;
            }
            ConfigurationSection e = config.getConfigurationSection("pool." + id);
            if (e == null || !stock().contains(id)) {
                p.sendMessage(msg("restocked-while-open", "&cThe stock just changed. Open the market again."));
                p.closeInventory();
                return;
            }
            int limit = Math.max(1, e.getInt("limit", 1));
            int done = bought(p, id);
            if (done >= limit) {
                p.sendMessage(msg("limit", "&cYou've bought all you can of that today."));
                return;
            }
            List<String> problems = new ArrayList<String>();
            ItemStack give = reward(e, p, problems);
            List<String> commands = e.getStringList("commands");
            if (give == null && commands.isEmpty()) {
                p.sendMessage(msg("broken", "&cThat item isn't set up right. Tell a staff member."));
                plugin.getLogger().warning("Black Market item " + id + " gives nothing: " + problems);
                return;
            }
            double price = Math.max(0, e.getDouble("price", 0));
            if (!pay(p, e, price)) {
                if (Feedback.deny(p)) {
                    p.sendMessage(msg("too-poor", "&cYou can't afford that.").replace("{price}", Text.color(priceText(e))));
                    p.playSound(p.getLocation(), Sound.ENTITY_VILLAGER_NO, 0.8f, 1f);
                }
                return;
            }
            if (give != null) {
                for (ItemStack left : p.getInventory().addItem(give).values()) {
                    p.getWorld().dropItemNaturally(p.getLocation(), left);
                }
            }
            for (String cmd : commands) {
                Bukkit.dispatchCommand(Bukkit.getConsoleSender(), cmd.replace("{player}", p.getName()));
            }
            data.set("bought." + period() + "." + p.getUniqueId() + "." + id, done + 1);
            save();
            String name = e.getString("name", give != null && give.getItemMeta().hasDisplayName() ? give.getItemMeta().getDisplayName() : id);
            p.sendMessage(msg("bought", "&aYou bought &f{item} &afor {price}&a.").replace("{item}", Text.color(name))
                    .replace("{price}", Text.color(priceText(e))));
            p.playSound(p.getLocation(), Sound.ENTITY_VILLAGER_TRADE, 1f, 1f);
            render(p);
        }
    }

    public void open(Player p) {
        p.openInventory(new Menu(p).getInventory());
        String sound = config.getString("menu.open-sound", "BLOCK_ENDER_CHEST_OPEN");
        try {
            p.playSound(p.getLocation(), Sound.valueOf(sound), 0.7f, 0.8f);
        } catch (Exception ignored) {
            // no sound
        }
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void onClick(InventoryClickEvent event) {
        InventoryHolder holder = event.getView().getTopInventory().getHolder();
        if (!(holder instanceof Menu)) {
            return;
        }
        event.setCancelled(true);
        if (event.getRawSlot() < event.getView().getTopInventory().getSize() && event.getWhoClicked() instanceof Player) {
            ((Menu) holder).click((Player) event.getWhoClicked(), event.getRawSlot());
        }
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void onDrag(InventoryDragEvent event) {
        if (event.getView().getTopInventory().getHolder() instanceof Menu) {
            event.setCancelled(true);
        }
    }

    // ================================================================== paying

    private boolean pay(Player p, ConfigurationSection e, double price) {
        if (price <= 0) {
            return true;
        }
        if (!money(e)) {
            return tokens.take(p, (long) Math.ceil(price));
        }
        try {
            if (economy == null) {
                Class<?> eco = Class.forName("net.milkbowl.vault.economy.Economy");
                RegisteredServiceProvider<?> rsp = Bukkit.getServicesManager().getRegistration(eco);
                if (rsp == null) {
                    return false;
                }
                economy = rsp.getProvider();
                has = eco.getMethod("has", OfflinePlayer.class, double.class);
                withdraw = eco.getMethod("withdrawPlayer", OfflinePlayer.class, double.class);
            }
            if (!(Boolean) has.invoke(economy, p, price)) {
                return false;
            }
            Object r = withdraw.invoke(economy, p, price);
            return (Boolean) r.getClass().getMethod("transactionSuccess").invoke(r);
        } catch (Throwable t) {
            plugin.getLogger().warning("Black Market couldn't take money (is Vault installed?): " + t);
            return false;
        }
    }

    // ================================================================== /prisoncore blackmarket

    /** /prisoncore blackmarket <player> | reroll | stock */
    public void command(CommandSender sender, String[] args) {
        if (!sender.hasPermission("prisoncore.admin")) {
            sender.sendMessage(Text.color("&cYou don't have permission to do that."));
            return;
        }
        if (args.length < 2) {
            sender.sendMessage(Text.color("&cUse: /prisoncore blackmarket <player> | reroll | stock"));
            return;
        }
        if (args[1].equalsIgnoreCase("reroll")) {
            reroll();
            sender.sendMessage(Text.color("&aNew Black Market stock: &f" + stock()));
            return;
        }
        if (args[1].equalsIgnoreCase("stock")) {
            Duration d = untilRestock();
            sender.sendMessage(Text.color("&6Black Market &7(" + period() + "): &f" + stock()
                    + " &7- new stock in &f" + d.toHours() + "h " + (d.toMinutes() % 60) + "m"));
            return;
        }
        Player target = Bukkit.getPlayerExact(args[1]);
        if (target == null) {
            sender.sendMessage(Text.color("&c" + args[1] + " isn't online."));
            return;
        }
        open(target);
    }
}
