package io.github.jiggy4413.prisoncore.crew;

import io.github.jiggy4413.prisoncore.chat.ChatGuard;
import io.github.jiggy4413.prisoncore.util.ClientPassengers;
import io.github.jiggy4413.prisoncore.util.MenuBack;
import io.github.jiggy4413.prisoncore.util.Text;
import io.github.jiggy4413.prisoncore.util.YamlFile;
import java.io.File;
import java.io.IOException;
import java.lang.reflect.Method;
import java.text.NumberFormat;
import java.time.DayOfWeek;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.time.temporal.TemporalAdjusters;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.regex.Pattern;
import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.Material;
import org.bukkit.OfflinePlayer;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.command.TabExecutor;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.entity.Projectile;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.player.PlayerChangedWorldEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerRespawnEvent;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemFlag;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.SkullMeta;
import org.bukkit.plugin.RegisteredServiceProvider;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.potion.PotionEffectType;
import org.bukkit.scheduler.BukkitTask;

/**
 * Crews (PrisonCore 2.29.0, owner's design, Dec 2026): small teams of players.
 * - /crew create, invite, accept, kick, leave, disband, transfer
 * - a crew bank (money, deposit only by default); the bank balance decides the crew level
 * - every week each crew's level gives its members crate keys (commands in crews.yml)
 * - no friendly fire between crew members
 * - the crew name floats above members' heads (fake text display, PacketEvents), can be turned off
 * Data lives in crews-data.yml; settings in crews.yml.
 */
public final class Crews implements Listener, TabExecutor {

    private static final Pattern NAME = Pattern.compile("[A-Za-z0-9]+");

    static final class Crew {
        String id;          // lower-case name
        String name;        // as typed
        UUID leader;
        final LinkedHashMap<UUID, Long> members = new LinkedHashMap<UUID, Long>();   // uuid -> joined at
        double bank;
        long created;
    }

    private final JavaPlugin plugin;
    private final ChatGuard chatGuard;
    private YamlConfiguration config = new YamlConfiguration();
    private final File dataFile;

    private final Map<String, Crew> crews = new LinkedHashMap<String, Crew>();
    private final Map<UUID, String> byPlayer = new HashMap<UUID, String>();
    /** invited player -> (crew id -> expires at) */
    private final Map<UUID, LinkedHashMap<String, Long>> invites = new HashMap<UUID, LinkedHashMap<String, Long>>();
    private final Set<UUID> tagOff = new HashSet<UUID>();
    private final Map<UUID, List<String>> pending = new HashMap<UUID, List<String>>();
    private String lastWeekly;

    private final Map<UUID, Object> tags = new HashMap<UUID, Object>();   // CrewTag, kept as Object so the class only loads with PacketEvents
    private Boolean packets;
    private BukkitTask tagTask;
    private BukkitTask weeklyTask;

    private Object economy;
    private Method ecoHas, ecoWithdraw, ecoDeposit;

    public Crews(JavaPlugin plugin, ChatGuard chatGuard) {
        this.plugin = plugin;
        this.chatGuard = chatGuard;
        this.dataFile = new File(plugin.getDataFolder(), "crews-data.yml");
    }

    // ================================================================== load / save

    /** Loads crews.yml (and the crew data the first time). Returns a problem to show, or null. */
    public String load() {
        YamlFile f = YamlFile.load(plugin, "crews.yml");
        if (f.config == null) {
            return "crews.yml has a mistake, so crews kept their old settings: " + f.problem;
        }
        config = f.config;
        if (crews.isEmpty()) {
            loadData();
        }
        return null;
    }

    private void loadData() {
        YamlConfiguration d = YamlConfiguration.loadConfiguration(dataFile);
        crews.clear();
        byPlayer.clear();
        ConfigurationSection cs = d.getConfigurationSection("crews");
        if (cs != null) {
            for (String id : cs.getKeys(false)) {
                ConfigurationSection s = cs.getConfigurationSection(id);
                if (s == null) {
                    continue;
                }
                try {
                    Crew c = new Crew();
                    c.id = id;
                    c.name = s.getString("name", id);
                    c.leader = UUID.fromString(s.getString("leader"));
                    c.bank = s.getDouble("bank");
                    c.created = s.getLong("created");
                    ConfigurationSection m = s.getConfigurationSection("members");
                    if (m != null) {
                        for (String u : m.getKeys(false)) {
                            c.members.put(UUID.fromString(u), m.getLong(u));
                        }
                    }
                    crews.put(id, c);
                    for (UUID u : c.members.keySet()) {
                        byPlayer.put(u, id);
                    }
                } catch (Exception e) {
                    plugin.getLogger().warning("Crews: skipped broken crew '" + id + "' in crews-data.yml: " + e);
                }
            }
        }
        tagOff.clear();
        for (String u : d.getStringList("tag-off")) {
            try {
                tagOff.add(UUID.fromString(u));
            } catch (IllegalArgumentException ignored) {
                // skip
            }
        }
        pending.clear();
        ConfigurationSection ps = d.getConfigurationSection("pending-rewards");
        if (ps != null) {
            for (String u : ps.getKeys(false)) {
                try {
                    pending.put(UUID.fromString(u), new ArrayList<String>(ps.getStringList(u)));
                } catch (IllegalArgumentException ignored) {
                    // skip
                }
            }
        }
        lastWeekly = d.getString("last-weekly-rewards");
    }

    private void save() {
        YamlConfiguration d = new YamlConfiguration();
        for (Crew c : crews.values()) {
            String p = "crews." + c.id + ".";
            d.set(p + "name", c.name);
            d.set(p + "leader", c.leader.toString());
            d.set(p + "bank", c.bank);
            d.set(p + "created", c.created);
            for (Map.Entry<UUID, Long> m : c.members.entrySet()) {
                d.set(p + "members." + m.getKey(), m.getValue());
            }
        }
        List<String> off = new ArrayList<String>();
        for (UUID u : tagOff) {
            off.add(u.toString());
        }
        d.set("tag-off", off);
        for (Map.Entry<UUID, List<String>> e : pending.entrySet()) {
            d.set("pending-rewards." + e.getKey(), e.getValue());
        }
        d.set("last-weekly-rewards", lastWeekly);
        try {
            d.save(dataFile);
        } catch (IOException e) {
            plugin.getLogger().warning("Crews: couldn't save crews-data.yml: " + e.getMessage());
        }
    }

    public void start() {
        stop();
        tagTask = Bukkit.getScheduler().runTaskTimer(plugin, new Runnable() {
            @Override
            public void run() {
                tickTags();
            }
        }, 20L, 10L);
        weeklyTask = Bukkit.getScheduler().runTaskTimer(plugin, new Runnable() {
            @Override
            public void run() {
                checkWeekly();
            }
        }, 200L, 1200L);
    }

    public void stop() {
        if (tagTask != null) {
            tagTask.cancel();
            tagTask = null;
        }
        if (weeklyTask != null) {
            weeklyTask.cancel();
            weeklyTask = null;
        }
        for (UUID id : new ArrayList<UUID>(tags.keySet())) {
            removeTag(id);
        }
    }

    // ================================================================== helpers

    private String msg(String key, String def) {
        return Text.color(config.getString("prefix", "&8[&bCrew&8] &7") + config.getString("messages." + key, def));
    }

    private void tell(CommandSender to, String key, String def, String... pairs) {
        String m = msg(key, def);
        for (int i = 0; i + 1 < pairs.length; i += 2) {
            m = m.replace(pairs[i], pairs[i + 1]);
        }
        to.sendMessage(m);
    }

    Crew crewOf(UUID player) {
        String id = byPlayer.get(player);
        return id == null ? null : crews.get(id);
    }

    private static String money(double v) {
        return "$" + NumberFormat.getIntegerInstance(Locale.US).format(Math.floor(v));
    }

    /** Level thresholds from crews.yml: level -> bank balance needed. */
    private TreeMap<Integer, Double> levels() {
        TreeMap<Integer, Double> out = new TreeMap<Integer, Double>();
        ConfigurationSection s = config.getConfigurationSection("levels");
        if (s != null) {
            for (String k : s.getKeys(false)) {
                try {
                    out.put(Integer.parseInt(k), s.getDouble(k));
                } catch (NumberFormatException ignored) {
                    // skip
                }
            }
        }
        if (out.isEmpty()) {
            out.put(1, 0d);
        }
        return out;
    }

    int level(Crew c) {
        int lvl = 1;
        for (Map.Entry<Integer, Double> e : levels().entrySet()) {
            if (c.bank >= e.getValue()) {
                lvl = Math.max(lvl, e.getKey());
            }
        }
        return lvl;
    }

    /** Bank balance needed for the next level, or -1 at the top level. */
    private double nextLevelAt(Crew c) {
        Map.Entry<Integer, Double> next = levels().higherEntry(level(c));
        return next == null ? -1 : next.getValue();
    }

    private static String name(UUID u) {
        OfflinePlayer o = Bukkit.getOfflinePlayer(u);
        return o.getName() == null ? u.toString().substring(0, 8) : o.getName();
    }

    // ------------------------------------------------------------------ money (Vault, by reflection)

    private boolean eco() {
        if (economy != null) {
            return true;
        }
        try {
            Class<?> eco = Class.forName("net.milkbowl.vault.economy.Economy");
            RegisteredServiceProvider<?> rsp = Bukkit.getServicesManager().getRegistration(eco);
            if (rsp == null) {
                return false;
            }
            economy = rsp.getProvider();
            ecoHas = eco.getMethod("has", OfflinePlayer.class, double.class);
            ecoWithdraw = eco.getMethod("withdrawPlayer", OfflinePlayer.class, double.class);
            ecoDeposit = eco.getMethod("depositPlayer", OfflinePlayer.class, double.class);
            return true;
        } catch (Throwable t) {
            plugin.getLogger().warning("Crews need Vault for the crew bank: " + t);
            return false;
        }
    }

    private boolean take(Player p, double amount) {
        if (amount <= 0) {
            return true;
        }
        try {
            if (!eco() || !(Boolean) ecoHas.invoke(economy, p, amount)) {
                return false;
            }
            Object r = ecoWithdraw.invoke(economy, p, amount);
            return (Boolean) r.getClass().getMethod("transactionSuccess").invoke(r);
        } catch (Throwable t) {
            plugin.getLogger().warning("Crews couldn't take money: " + t);
            return false;
        }
    }

    private boolean give(Player p, double amount) {
        try {
            if (!eco()) {
                return false;
            }
            Object r = ecoDeposit.invoke(economy, p, amount);
            return (Boolean) r.getClass().getMethod("transactionSuccess").invoke(r);
        } catch (Throwable t) {
            plugin.getLogger().warning("Crews couldn't give money: " + t);
            return false;
        }
    }

    // ================================================================== commands

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        String sub = args.length == 0 ? "" : args[0].toLowerCase(Locale.ROOT);
        if (sub.equals("admin")) {
            admin(sender, args);
            return true;
        }
        if (!(sender instanceof Player)) {
            sender.sendMessage("Only players can use /crew (staff: /crew admin).");
            return true;
        }
        Player p = (Player) sender;
        switch (sub) {
            case "":
            case "menu":
                openMenu(p);
                break;
            case "create":
                create(p, args);
                break;
            case "invite":
                invite(p, args);
                break;
            case "accept":
            case "join":
                accept(p, args);
                break;
            case "deny":
            case "decline":
                deny(p, args);
                break;
            case "leave":
                leave(p);
                break;
            case "kick":
                kick(p, args);
                break;
            case "disband":
                disband(p, args);
                break;
            case "transfer":
                transfer(p, args);
                break;
            case "deposit":
                deposit(p, args.length > 1 ? args[1] : null);
                break;
            case "withdraw":
                withdraw(p, args);
                break;
            case "info":
                info(p, args);
                break;
            case "tag":
                tag(p, args);
                break;
            default:
                help(p);
        }
        return true;
    }

    private void help(Player p) {
        p.sendMessage(Text.color("&b&lCrews"));
        for (String line : new String[] {
                "&b/crew &7- open the crew menu",
                "&b/crew create <name> &7- start a crew",
                "&b/crew invite <player> &7- invite a player (leader)",
                "&b/crew accept [crew] &7/ &b/crew deny &7- answer an invite",
                "&b/crew kick <player> &7- remove a member (leader)",
                "&b/crew deposit <amount> &7- put money in the crew bank",
                "&b/crew info [crew] &7- crew level, bank and members",
                "&b/crew tag [on|off] &7- your crew name above your head",
                "&b/crew leave &7/ &b/crew transfer <player> &7/ &b/crew disband"}) {
            p.sendMessage(Text.color(line));
        }
    }

    private void create(Player p, String[] args) {
        if (crewOf(p.getUniqueId()) != null) {
            tell(p, "already-in-crew", "&cYou're already in a crew. Leave it first.");
            return;
        }
        if (args.length < 2) {
            tell(p, "create-usage", "&cUse: /crew create <name>");
            return;
        }
        String name = args[1];
        int min = config.getInt("name.min-length", 3), max = config.getInt("name.max-length", 12);
        if (!NAME.matcher(name).matches() || name.length() < min || name.length() > max) {
            tell(p, "bad-name", "&cCrew names are {min}-{max} letters or numbers, no spaces.",
                    "{min}", String.valueOf(min), "{max}", String.valueOf(max));
            return;
        }
        if (chatGuard != null && !chatGuard.isClean(name)) {
            tell(p, "name-not-allowed", "&cThat crew name isn't allowed.");
            return;
        }
        String id = name.toLowerCase(Locale.ROOT);
        if (crews.containsKey(id)) {
            tell(p, "name-taken", "&cThere's already a crew called {name}.", "{name}", name);
            return;
        }
        double cost = config.getDouble("create-cost", 0);
        if (cost > 0 && !take(p, cost)) {
            tell(p, "create-too-poor", "&cStarting a crew costs {cost}.", "{cost}", money(cost));
            return;
        }
        Crew c = new Crew();
        c.id = id;
        c.name = name;
        c.leader = p.getUniqueId();
        c.created = System.currentTimeMillis();
        c.members.put(p.getUniqueId(), c.created);
        crews.put(id, c);
        byPlayer.put(p.getUniqueId(), id);
        save();
        tell(p, "created", "&aYou started the crew &b{name}&a! Invite friends with &b/crew invite <player>&a.", "{name}", name);
    }

    private Crew leaderCrew(Player p) {
        Crew c = crewOf(p.getUniqueId());
        if (c == null) {
            tell(p, "not-in-crew", "&cYou're not in a crew.");
            return null;
        }
        if (!c.leader.equals(p.getUniqueId())) {
            tell(p, "leader-only", "&cOnly the crew leader can do that.");
            return null;
        }
        return c;
    }

    private void invite(Player p, String[] args) {
        Crew c = leaderCrew(p);
        if (c == null) {
            return;
        }
        if (args.length < 2) {
            tell(p, "invite-usage", "&cUse: /crew invite <player>");
            return;
        }
        Player t = Bukkit.getPlayerExact(args[1]);
        if (t == null || !p.canSee(t)) {
            tell(p, "not-online", "&c{player} isn't online.", "{player}", args[1]);
            return;
        }
        if (crewOf(t.getUniqueId()) != null) {
            tell(p, "target-in-crew", "&c{player} is already in a crew.", "{player}", t.getName());
            return;
        }
        if (c.members.size() >= config.getInt("max-members", 8)) {
            tell(p, "crew-full", "&cYour crew is full ({max} members).", "{max}", String.valueOf(config.getInt("max-members", 8)));
            return;
        }
        LinkedHashMap<String, Long> mine = invites.get(t.getUniqueId());
        if (mine == null) {
            mine = new LinkedHashMap<String, Long>();
            invites.put(t.getUniqueId(), mine);
        }
        mine.remove(c.id);
        mine.put(c.id, System.currentTimeMillis() + config.getLong("invite-expire-seconds", 300) * 1000L);
        tell(p, "invited", "&aInvited &b{player} &ato your crew.", "{player}", t.getName());
        tell(t, "got-invite", "&b{leader} &7invited you to the crew &b{name}&7. Type &a/crew accept {name} &7to join or &c/crew deny&7.",
                "{leader}", p.getName(), "{name}", c.name);
    }

    /** Invites that haven't run out, newest last. */
    private List<String> invitesOf(UUID u) {
        LinkedHashMap<String, Long> m = invites.get(u);
        List<String> out = new ArrayList<String>();
        if (m == null) {
            return out;
        }
        long now = System.currentTimeMillis();
        for (Iterator<Map.Entry<String, Long>> it = m.entrySet().iterator(); it.hasNext();) {
            Map.Entry<String, Long> e = it.next();
            if (e.getValue() < now || !crews.containsKey(e.getKey())) {
                it.remove();
            } else {
                out.add(e.getKey());
            }
        }
        return out;
    }

    private void accept(Player p, String[] args) {
        if (crewOf(p.getUniqueId()) != null) {
            tell(p, "already-in-crew", "&cYou're already in a crew. Leave it first.");
            return;
        }
        List<String> mine = invitesOf(p.getUniqueId());
        if (mine.isEmpty()) {
            tell(p, "no-invites", "&cYou don't have any crew invites.");
            return;
        }
        String id = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : mine.get(mine.size() - 1);
        if (!mine.contains(id)) {
            tell(p, "no-invite-from", "&cYou don't have an invite from that crew.");
            return;
        }
        join(p, crews.get(id));
    }

    private void join(Player p, Crew c) {
        if (c.members.size() >= config.getInt("max-members", 8)) {
            tell(p, "crew-full-join", "&cThat crew is full.");
            return;
        }
        invites.remove(p.getUniqueId());
        c.members.put(p.getUniqueId(), System.currentTimeMillis());
        byPlayer.put(p.getUniqueId(), c.id);
        save();
        broadcast(c, msg("joined", "&b{player} &ajoined the crew!").replace("{player}", p.getName()));
    }

    private void deny(Player p, String[] args) {
        List<String> mine = invitesOf(p.getUniqueId());
        if (mine.isEmpty()) {
            tell(p, "no-invites", "&cYou don't have any crew invites.");
            return;
        }
        String id = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : mine.get(mine.size() - 1);
        LinkedHashMap<String, Long> m = invites.get(p.getUniqueId());
        if (m != null) {
            m.remove(id);
        }
        tell(p, "denied", "&7Invite declined.");
    }

    private void leave(Player p) {
        Crew c = crewOf(p.getUniqueId());
        if (c == null) {
            tell(p, "not-in-crew", "&cYou're not in a crew.");
            return;
        }
        if (c.leader.equals(p.getUniqueId())) {
            if (c.members.size() > 1) {
                tell(p, "leader-cant-leave", "&cYou lead this crew. Use &b/crew transfer <player> &cfirst, or &b/crew disband&c.");
                return;
            }
            disband(p, new String[] {"disband", "confirm"});
            return;
        }
        removeMember(c, p.getUniqueId());
        tell(p, "left", "&7You left &b{name}&7.", "{name}", c.name);
        broadcast(c, msg("member-left", "&b{player} &7left the crew.").replace("{player}", p.getName()));
    }

    private void kick(Player p, String[] args) {
        Crew c = leaderCrew(p);
        if (c == null) {
            return;
        }
        if (args.length < 2) {
            tell(p, "kick-usage", "&cUse: /crew kick <player>");
            return;
        }
        UUID target = null;
        for (UUID u : c.members.keySet()) {
            if (name(u).equalsIgnoreCase(args[1])) {
                target = u;
            }
        }
        if (target == null || target.equals(p.getUniqueId())) {
            tell(p, "not-member", "&c{player} isn't in your crew.", "{player}", args[1]);
            return;
        }
        removeMember(c, target);
        broadcast(c, msg("kicked", "&b{player} &7was kicked from the crew.").replace("{player}", name(target)));
        Player t = Bukkit.getPlayer(target);
        if (t != null) {
            tell(t, "you-were-kicked", "&cYou were kicked from &b{name}&c.", "{name}", c.name);
        }
    }

    private void removeMember(Crew c, UUID u) {
        c.members.remove(u);
        byPlayer.remove(u);
        removeTag(u);
        save();
    }

    private void disband(Player p, String[] args) {
        Crew c = leaderCrew(p);
        if (c == null) {
            return;
        }
        if (args.length < 2 || !args[1].equalsIgnoreCase("confirm")) {
            tell(p, "disband-confirm", "&cThis deletes the crew and its bank ({bank}). Type &b/crew disband confirm &cto do it.",
                    "{bank}", money(c.bank));
            return;
        }
        broadcast(c, msg("disbanded", "&cThe crew &b{name} &cwas disbanded.").replace("{name}", c.name));
        deleteCrew(c);
    }

    private void deleteCrew(Crew c) {
        crews.remove(c.id);
        for (UUID u : c.members.keySet()) {
            byPlayer.remove(u);
            removeTag(u);
        }
        save();
    }

    private void transfer(Player p, String[] args) {
        Crew c = leaderCrew(p);
        if (c == null) {
            return;
        }
        if (args.length < 2) {
            tell(p, "transfer-usage", "&cUse: /crew transfer <player>");
            return;
        }
        for (UUID u : c.members.keySet()) {
            if (!u.equals(p.getUniqueId()) && name(u).equalsIgnoreCase(args[1])) {
                c.leader = u;
                save();
                broadcast(c, msg("new-leader", "&b{player} &ais the new crew leader.").replace("{player}", name(u)));
                return;
            }
        }
        tell(p, "not-member", "&c{player} isn't in your crew.", "{player}", args[1]);
    }

    private void deposit(Player p, String raw) {
        Crew c = crewOf(p.getUniqueId());
        if (c == null) {
            tell(p, "not-in-crew", "&cYou're not in a crew.");
            return;
        }
        double amount = parseAmount(raw);
        double min = config.getDouble("bank.min-deposit", 1000);
        if (amount < min) {
            tell(p, "deposit-usage", "&cUse: /crew deposit <amount> &7(at least {min}, e.g. 5m or 250k)", "{min}", money(min));
            return;
        }
        if (!take(p, amount)) {
            tell(p, "too-poor", "&cYou don't have {amount}.", "{amount}", money(amount));
            return;
        }
        int before = level(c);
        c.bank += amount;
        save();
        broadcast(c, msg("deposited", "&b{player} &7put &a{amount} &7in the crew bank. &8(Bank: {bank})")
                .replace("{player}", p.getName()).replace("{amount}", money(amount)).replace("{bank}", money(c.bank)));
        int after = level(c);
        if (after > before) {
            broadcast(c, msg("level-up", "&6&lLEVEL UP! &eYour crew is now level &6{level}&e!").replace("{level}", String.valueOf(after)));
        }
    }

    private void withdraw(Player p, String[] args) {
        if (!config.getBoolean("bank.allow-withdraw", false)) {
            tell(p, "no-withdraw", "&cMoney in the crew bank stays there: it's what levels your crew up.");
            return;
        }
        Crew c = leaderCrew(p);
        if (c == null) {
            return;
        }
        double amount = parseAmount(args.length > 1 ? args[1] : null);
        if (amount <= 0 || amount > c.bank) {
            tell(p, "withdraw-usage", "&cUse: /crew withdraw <amount> &7(bank: {bank})", "{bank}", money(c.bank));
            return;
        }
        if (!give(p, amount)) {
            tell(p, "withdraw-failed", "&cCouldn't pay that out, try again.");
            return;
        }
        c.bank -= amount;
        save();
        broadcast(c, msg("withdrew", "&b{player} &7took &c{amount} &7from the crew bank.")
                .replace("{player}", p.getName()).replace("{amount}", money(amount)));
    }

    /** "2500000", "2.5m", "250k", "1b" -> amount, or 0. */
    static double parseAmount(String raw) {
        if (raw == null) {
            return 0;
        }
        String s = raw.toLowerCase(Locale.ROOT).replace(",", "").replace("$", "");
        double mult = 1;
        if (s.endsWith("k")) {
            mult = 1e3;
        } else if (s.endsWith("m")) {
            mult = 1e6;
        } else if (s.endsWith("b")) {
            mult = 1e9;
        }
        if (mult != 1) {
            s = s.substring(0, s.length() - 1);
        }
        try {
            double v = Double.parseDouble(s) * mult;
            return Double.isNaN(v) || Double.isInfinite(v) ? 0 : Math.floor(v);
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    private void info(Player p, String[] args) {
        Crew c = args.length > 1 ? crews.get(args[1].toLowerCase(Locale.ROOT)) : crewOf(p.getUniqueId());
        if (c == null) {
            tell(p, args.length > 1 ? "no-such-crew" : "not-in-crew",
                    args.length > 1 ? "&cThere's no crew with that name." : "&cYou're not in a crew.");
            return;
        }
        p.sendMessage(Text.color("&b&l" + c.name + " &7(Level &e" + level(c) + "&7)"));
        p.sendMessage(Text.color("&7Leader: &f" + name(c.leader)));
        p.sendMessage(Text.color("&7Bank: &a" + money(c.bank)
                + (nextLevelAt(c) < 0 ? " &7(top level)" : " &7(next level at &a" + money(nextLevelAt(c)) + "&7)")));
        List<String> names = new ArrayList<String>();
        for (UUID u : c.members.keySet()) {
            names.add((Bukkit.getPlayer(u) != null ? "&a" : "&7") + name(u));
        }
        p.sendMessage(Text.color("&7Members (" + c.members.size() + "/" + config.getInt("max-members", 8) + "): "
                + String.join("&7, ", names)));
    }

    private void tag(Player p, String[] args) {
        boolean on = args.length > 1 ? args[1].equalsIgnoreCase("on") : tagOff.contains(p.getUniqueId());
        if (on) {
            tagOff.remove(p.getUniqueId());
        } else {
            tagOff.add(p.getUniqueId());
        }
        save();
        tell(p, on ? "tag-on" : "tag-off", on ? "&aYour crew name shows above your head." : "&7Your crew name is hidden.");
    }

    private void broadcast(Crew c, String text) {
        for (UUID u : c.members.keySet()) {
            Player m = Bukkit.getPlayer(u);
            if (m != null) {
                m.sendMessage(text);
            }
        }
    }

    // ------------------------------------------------------------------ /crew admin

    private void admin(CommandSender sender, String[] args) {
        if (!sender.hasPermission("prisoncore.crew.admin")) {
            sender.sendMessage(Text.color("&cYou don't have permission to do that."));
            return;
        }
        String sub = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : "";
        if (sub.equals("weekly")) {
            int n = giveWeekly();
            sender.sendMessage(Text.color("&aGave this week's crew rewards now (" + n + " players)."));
            return;
        }
        if ((sub.equals("delete") || sub.equals("setbank")) && args.length > 2) {
            Crew c = crews.get(args[2].toLowerCase(Locale.ROOT));
            if (c == null) {
                sender.sendMessage(Text.color("&cNo crew called " + args[2] + "."));
                return;
            }
            if (sub.equals("delete")) {
                broadcast(c, msg("disbanded", "&cThe crew &b{name} &cwas disbanded.").replace("{name}", c.name));
                deleteCrew(c);
                sender.sendMessage(Text.color("&aDeleted the crew " + c.name + "."));
            } else if (args.length > 3) {
                c.bank = Math.max(0, parseAmount(args[3]));
                save();
                sender.sendMessage(Text.color("&a" + c.name + "'s bank is now " + money(c.bank) + " (level " + level(c) + ")."));
            }
            return;
        }
        sender.sendMessage(Text.color("&cUse: /crew admin weekly | delete <crew> | setbank <crew> <amount>"));
    }

    @Override
    public List<String> onTabComplete(CommandSender sender, Command command, String alias, String[] args) {
        List<String> opts = new ArrayList<String>();
        if (args.length == 1) {
            opts.addAll(Arrays.asList("create", "invite", "accept", "deny", "leave", "kick", "disband", "transfer",
                    "deposit", "info", "tag"));
            if (config.getBoolean("bank.allow-withdraw", false)) {
                opts.add("withdraw");
            }
            if (sender.hasPermission("prisoncore.crew.admin")) {
                opts.add("admin");
            }
        } else if (args.length == 2) {
            String sub = args[0].toLowerCase(Locale.ROOT);
            if (sub.equals("invite")) {
                for (Player p : Bukkit.getOnlinePlayers()) {
                    opts.add(p.getName());
                }
            } else if ((sub.equals("kick") || sub.equals("transfer")) && sender instanceof Player) {
                Crew c = crewOf(((Player) sender).getUniqueId());
                if (c != null) {
                    for (UUID u : c.members.keySet()) {
                        opts.add(name(u));
                    }
                }
            } else if ((sub.equals("accept") || sub.equals("deny")) && sender instanceof Player) {
                for (String id : invitesOf(((Player) sender).getUniqueId())) {
                    opts.add(crews.get(id).name);
                }
            } else if (sub.equals("info")) {
                for (Crew c : crews.values()) {
                    opts.add(c.name);
                }
            } else if (sub.equals("tag")) {
                opts.addAll(Arrays.asList("on", "off"));
            } else if (sub.equals("admin")) {
                opts.addAll(Arrays.asList("weekly", "delete", "setbank"));
            }
        } else if (args.length == 3 && args[0].equalsIgnoreCase("admin")) {
            for (Crew c : crews.values()) {
                opts.add(c.name);
            }
        }
        String last = args[args.length - 1].toLowerCase(Locale.ROOT);
        List<String> out = new ArrayList<String>();
        for (String o : opts) {
            if (o.toLowerCase(Locale.ROOT).startsWith(last)) {
                out.add(o);
            }
        }
        return out;
    }

    // ================================================================== no friendly fire

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onHit(EntityDamageByEntityEvent event) {
        if (config.getBoolean("friendly-fire", false) || !(event.getEntity() instanceof Player)) {
            return;
        }
        Entity d = event.getDamager();
        Player attacker = null;
        if (d instanceof Player) {
            attacker = (Player) d;
        } else if (d instanceof Projectile && ((Projectile) d).getShooter() instanceof Player) {
            attacker = (Player) ((Projectile) d).getShooter();
        }
        Player victim = (Player) event.getEntity();
        if (attacker == null || attacker.equals(victim)) {
            return;
        }
        String a = byPlayer.get(attacker.getUniqueId());
        if (a != null && a.equals(byPlayer.get(victim.getUniqueId()))) {
            event.setCancelled(true);
        }
    }

    // ================================================================== weekly crate key rewards

    private ZoneId zone() {
        try {
            return ZoneId.of(config.getString("weekly-rewards.timezone", "America/Chicago"));
        } catch (Exception e) {
            return ZoneId.of("America/Chicago");
        }
    }

    /** The latest giveaway time that has already passed. */
    private ZonedDateTime lastSlot() {
        DayOfWeek day;
        try {
            day = DayOfWeek.valueOf(config.getString("weekly-rewards.day", "SUNDAY").toUpperCase(Locale.ROOT));
        } catch (IllegalArgumentException e) {
            day = DayOfWeek.SUNDAY;
        }
        String[] hm = config.getString("weekly-rewards.time", "18:00").split(":");
        int h = 18, m = 0;
        try {
            h = Integer.parseInt(hm[0].trim());
            m = hm.length > 1 ? Integer.parseInt(hm[1].trim()) : 0;
        } catch (NumberFormatException ignored) {
            // keep 18:00
        }
        ZonedDateTime now = ZonedDateTime.now(zone());
        ZonedDateTime slot = now.with(TemporalAdjusters.previousOrSame(day)).withHour(h).withMinute(m).withSecond(0).withNano(0);
        if (slot.isAfter(now)) {
            slot = slot.minusWeeks(1);
        }
        return slot;
    }

    private void checkWeekly() {
        if (!config.getBoolean("weekly-rewards.enabled", true)) {
            return;
        }
        String key = lastSlot().toLocalDateTime().toString();
        if (lastWeekly == null) {
            lastWeekly = key;           // first start: wait for the next giveaway
            save();
            return;
        }
        if (!key.equals(lastWeekly)) {
            lastWeekly = key;
            giveWeekly();
            save();
        }
    }

    /** The reward commands for a crew level (the highest configured level at or below it). */
    private List<String> rewardsFor(int level) {
        ConfigurationSection s = config.getConfigurationSection("weekly-rewards.levels");
        List<String> best = Collections.emptyList();
        int bestLvl = 0;
        if (s != null) {
            for (String k : s.getKeys(false)) {
                try {
                    int l = Integer.parseInt(k);
                    if (l <= level && l > bestLvl) {
                        bestLvl = l;
                        best = s.getStringList(k);
                    }
                } catch (NumberFormatException ignored) {
                    // skip
                }
            }
        }
        return best;
    }

    /** Gives every crew member their crew level's reward. Offline members get it when they next join. */
    private int giveWeekly() {
        long minMs = config.getLong("weekly-rewards.min-days-in-crew", 3) * 86_400_000L;
        long now = System.currentTimeMillis();
        int given = 0;
        for (Crew c : crews.values()) {
            int lvl = level(c);
            List<String> cmds = rewardsFor(lvl);
            if (cmds.isEmpty()) {
                continue;
            }
            for (Map.Entry<UUID, Long> m : c.members.entrySet()) {
                if (now - m.getValue() < minMs) {
                    continue;          // joined too recently (stops crew hopping for keys)
                }
                Player p = Bukkit.getPlayer(m.getKey());
                if (p != null) {
                    runRewards(p, cmds);
                    tell(p, "weekly-reward", "&6Weekly crew reward! &eYour crew is level &6{level}&e, enjoy your keys.",
                            "{level}", String.valueOf(lvl));
                } else {
                    List<String> q = pending.get(m.getKey());
                    if (q == null) {
                        q = new ArrayList<String>();
                        pending.put(m.getKey(), q);
                    }
                    q.addAll(cmds);
                }
                given++;
            }
        }
        save();
        return given;
    }

    private void runRewards(Player p, List<String> cmds) {
        for (String cmd : cmds) {
            String c = cmd.startsWith("/") ? cmd.substring(1) : cmd;
            Bukkit.dispatchCommand(Bukkit.getConsoleSender(), c.replace("{player}", p.getName()));
        }
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        final Player p = event.getPlayer();
        final List<String> q = pending.remove(p.getUniqueId());
        if (q == null || q.isEmpty()) {
            return;
        }
        save();
        Bukkit.getScheduler().runTaskLater(plugin, new Runnable() {
            @Override
            public void run() {
                if (p.isOnline()) {
                    runRewards(p, q);
                    tell(p, "weekly-reward-late", "&6You got your weekly crew reward while you were away!");
                } else {
                    pending.put(p.getUniqueId(), q);
                    save();
                }
            }
        }, 60L);
    }

    // ================================================================== crew name above the head

    private boolean packetsReady() {
        if (packets == null) {
            packets = Bukkit.getPluginManager().isPluginEnabled("packetevents") && CrewTag.available();
            if (!packets) {
                plugin.getLogger().warning("Crews: crew names above heads need the packetevents plugin.");
            }
        }
        return packets;
    }

    private void tickTags() {
        if (!config.getBoolean("nametag.enabled", true) || !packetsReady()) {
            if (!tags.isEmpty()) {
                for (UUID id : new ArrayList<UUID>(tags.keySet())) {
                    removeTag(id);
                }
            }
            return;
        }
        for (Player p : Bukkit.getOnlinePlayers()) {
            Crew c = crewOf(p.getUniqueId());
            boolean want = c != null && !tagOff.contains(p.getUniqueId()) && !p.isDead()
                    && p.getGameMode() != GameMode.SPECTATOR && !p.hasPotionEffect(PotionEffectType.INVISIBILITY);
            if (!want) {
                removeTag(p.getUniqueId());
                continue;
            }
            CrewTag t = (CrewTag) tags.get(p.getUniqueId());
            String text = Text.color(config.getString("nametag.format", "&b&l{name}")
                    .replace("{name}", c.name).replace("{level}", String.valueOf(level(c))));
            if (t == null) {
                t = new CrewTag((float) config.getDouble("nametag.height", 0.55),
                        config.getBoolean("nametag.background", true) ? 0x40000000 : 0);
                t.text = text;
                tags.put(p.getUniqueId(), t);
            } else if (!text.equals(t.text)) {
                t.update(text);
            }
            Set<UUID> should = new HashSet<UUID>();
            for (Player v : p.getTrackedBy()) {
                if (v.isOnline() && v.canSee(p)) {
                    should.add(v.getUniqueId());
                    if (!t.viewers.contains(v.getUniqueId())) {
                        t.show(p, v);
                    }
                }
            }
            for (UUID v : new ArrayList<UUID>(t.viewers)) {
                if (!should.contains(v)) {
                    Player vp = Bukkit.getPlayer(v);
                    if (vp != null) {
                        t.hide(vp);
                    } else {
                        t.viewers.remove(v);
                    }
                }
            }
        }
        for (UUID id : new ArrayList<UUID>(tags.keySet())) {
            if (Bukkit.getPlayer(id) == null) {
                removeTag(id);
            }
        }
    }

    private void removeTag(UUID wearer) {
        Object t = tags.remove(wearer);
        if (t != null) {
            ((CrewTag) t).hideAll(wearer);
        }
    }

    /** Seat the tag again for everyone (the game drops fake riders after respawn / teleport / world change). */
    private void reseat(final Player p) {
        Bukkit.getScheduler().runTaskLater(plugin, new Runnable() {
            @Override
            public void run() {
                Object o = tags.get(p.getUniqueId());
                if (o == null || !p.isOnline()) {
                    return;
                }
                CrewTag t = (CrewTag) o;
                for (UUID v : new ArrayList<UUID>(t.viewers)) {
                    Player vp = Bukkit.getPlayer(v);
                    if (vp != null) {
                        t.show(p, vp);
                    }
                }
            }
        }, 3L);
    }

    @EventHandler
    public void onTrack(final io.papermc.paper.event.player.PlayerTrackEntityEvent event) {
        if (!(event.getEntity() instanceof Player) || !tags.containsKey(event.getEntity().getUniqueId())) {
            return;
        }
        final Player wearer = (Player) event.getEntity();
        final Player viewer = event.getPlayer();
        // after the game has sent the wearer (and its own empty rider list) to this viewer
        Bukkit.getScheduler().runTaskLater(plugin, new Runnable() {
            @Override
            public void run() {
                Object o = tags.get(wearer.getUniqueId());
                if (o != null && wearer.isOnline() && viewer.isOnline() && viewer.canSee(wearer)) {
                    ((CrewTag) o).show(wearer, viewer);
                }
            }
        }, 2L);
    }

    @EventHandler
    public void onUntrack(io.papermc.paper.event.player.PlayerUntrackEntityEvent event) {
        if (event.getEntity() instanceof Player) {
            Object o = tags.get(event.getEntity().getUniqueId());
            if (o != null) {
                ((CrewTag) o).hide(event.getPlayer());
            }
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onTeleport(PlayerTeleportEvent event) {
        if (tags.containsKey(event.getPlayer().getUniqueId())) {
            reseat(event.getPlayer());
        }
    }

    @EventHandler
    public void onRespawn(PlayerRespawnEvent event) {
        reseat(event.getPlayer());
    }

    @EventHandler
    public void onWorld(PlayerChangedWorldEvent event) {
        reseat(event.getPlayer());
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        UUID id = event.getPlayer().getUniqueId();
        removeTag(id);
        for (Object o : tags.values()) {
            ((CrewTag) o).viewers.remove(id);
        }
        ClientPassengers.clear(id);
    }

    // ================================================================== menu

    static final class Menu implements InventoryHolder {
        Inventory inv;
        final Map<Integer, String> actions = new HashMap<Integer, String>();

        @Override
        public Inventory getInventory() {
            return inv;
        }
    }

    private static ItemStack item(Material m, String name, List<String> lore) {
        ItemStack it = new ItemStack(m);
        ItemMeta meta = it.getItemMeta();
        meta.setDisplayName(Text.color(name));
        List<String> l = new ArrayList<String>();
        for (String s : lore) {
            l.add(Text.color(s));
        }
        meta.setLore(l);
        meta.addItemFlags(ItemFlag.values());
        it.setItemMeta(meta);
        return it;
    }

    private String nextGiveaway() {
        ZonedDateTime next = lastSlot().plusWeeks(1);
        return next.format(DateTimeFormatter.ofPattern("EEEE h:mm a", Locale.US)) + " "
                + next.getZone().getDisplayName(java.time.format.TextStyle.SHORT, Locale.US);
    }

    public void openMenu(Player p) {
        Menu menu = new Menu();
        menu.inv = Bukkit.createInventory(menu, 27, Text.color(config.getString("menu.title", "&8Crew")));
        ItemStack filler = item(Material.GRAY_STAINED_GLASS_PANE, " ", Collections.<String>emptyList());
        for (int i = 0; i < 27; i++) {
            menu.inv.setItem(i, filler);
        }
        Crew c = crewOf(p.getUniqueId());
        if (c == null) {
            double cost = config.getDouble("create-cost", 0);
            menu.inv.setItem(11, item(Material.WRITABLE_BOOK, "&b&lStart a crew", Arrays.asList(
                    "&7Team up with friends, fill the", "&7crew bank and earn weekly crate keys.", "",
                    "&7Type &b/crew create <name>", cost > 0 ? "&7Costs &a" + money(cost) : "&7Free to start")));
            List<String> mine = invitesOf(p.getUniqueId());
            if (mine.isEmpty()) {
                menu.inv.setItem(15, item(Material.PAPER, "&7No invites", Arrays.asList("&7Ask a crew leader to", "&7&o/crew invite &7you.")));
            } else {
                Crew from = crews.get(mine.get(mine.size() - 1));
                menu.inv.setItem(15, item(Material.LIME_DYE, "&a&lJoin " + from.name, Arrays.asList(
                        "&7Level &e" + level(from) + " &7- " + from.members.size() + " members", "", "&aClick to join!")));
                menu.actions.put(15, "join:" + from.id);
            }
        } else {
            int lvl = level(c);
            double next = nextLevelAt(c);
            menu.inv.setItem(10, item(Material.NAME_TAG, "&b&l" + c.name, Arrays.asList(
                    "&7Level: &e" + lvl, "&7Leader: &f" + name(c.leader),
                    "&7Members: &f" + c.members.size() + "/" + config.getInt("max-members", 8))));
            List<String> bank = new ArrayList<String>(Arrays.asList("&7Balance: &a" + money(c.bank),
                    next < 0 ? "&6Top level reached!" : "&7Level " + (lvl + 1) + " at &a" + money(next), ""));
            List<Double> steps = config.getDoubleList("menu.deposit-buttons");
            if (steps.isEmpty()) {
                steps = Arrays.asList(100_000d, 1_000_000d, 10_000_000d);
            }
            bank.add("&eLeft-click &7to put in &a" + money(steps.get(0)));
            if (steps.size() > 1) {
                bank.add("&eRight-click &7to put in &a" + money(steps.get(1)));
            }
            if (steps.size() > 2) {
                bank.add("&eShift-click &7to put in &a" + money(steps.get(2)));
            }
            bank.add("&7Or type &b/crew deposit <amount>");
            menu.inv.setItem(12, item(Material.GOLD_INGOT, "&6&lCrew Bank", bank));
            menu.actions.put(12, "deposit");
            List<String> members = new ArrayList<String>();
            for (UUID u : c.members.keySet()) {
                members.add((Bukkit.getPlayer(u) != null ? "&a● &f" : "&8● &7") + name(u) + (u.equals(c.leader) ? " &6(leader)" : ""));
            }
            members.add("");
            members.add("&7Invite: &b/crew invite <player>");
            if (c.leader.equals(p.getUniqueId())) {
                members.add("&7Kick: &b/crew kick <player>");
            }
            ItemStack head = item(Material.PLAYER_HEAD, "&b&lMembers", members);
            SkullMeta sm = (SkullMeta) head.getItemMeta();
            sm.setOwningPlayer(Bukkit.getOfflinePlayer(c.leader));
            head.setItemMeta(sm);
            menu.inv.setItem(14, head);
            List<String> reward = new ArrayList<String>();
            List<String> now = rewardsFor(lvl);
            reward.add(now.isEmpty() ? "&7Your level doesn't give keys yet." : "&7Your level gives keys every week.");
            String about = config.getString("weekly-rewards.describe." + lvl, "");
            if (!about.isEmpty()) {
                reward.add("&f" + about);
            }
            reward.add("");
            reward.add("&7Next giveaway: &e" + nextGiveaway());
            reward.add("&8Members need " + config.getLong("weekly-rewards.min-days-in-crew", 3) + "+ days in the crew.");
            menu.inv.setItem(16, item(Material.TRIPWIRE_HOOK, "&e&lWeekly Crate Keys", reward));
            boolean on = !tagOff.contains(p.getUniqueId());
            if (config.getBoolean("nametag.enabled", true)) {
                menu.inv.setItem(22, item(on ? Material.LIME_DYE : Material.GRAY_DYE,
                        on ? "&aCrew name above your head: ON" : "&7Crew name above your head: OFF",
                        Collections.singletonList("&eClick to turn " + (on ? "off" : "on"))));
                menu.actions.put(22, "tag");
            }
            menu.inv.setItem(26, item(Material.BARRIER, c.leader.equals(p.getUniqueId()) ? "&c&lDisband / Leave" : "&c&lLeave crew",
                    Collections.singletonList(c.leader.equals(p.getUniqueId())
                            ? "&7Type &c/crew disband &7or &b/crew transfer <player>" : "&7Type &c/crew leave")));
        }
        if (config.getBoolean("menu.back", true)) {
            menu.inv.setItem(18, item(Material.ARROW, "&7Back", Collections.singletonList("&8Back to the server menu")));
            menu.actions.put(18, "back");
        }
        p.openInventory(menu.inv);
    }

    @EventHandler
    public void onClick(InventoryClickEvent event) {
        if (!(event.getView().getTopInventory().getHolder() instanceof Menu)) {
            return;
        }
        event.setCancelled(true);
        if (!(event.getWhoClicked() instanceof Player) || event.getRawSlot() >= event.getView().getTopInventory().getSize()) {
            return;
        }
        final Player p = (Player) event.getWhoClicked();
        String a = ((Menu) event.getView().getTopInventory().getHolder()).actions.get(event.getRawSlot());
        if (a == null || !io.github.jiggy4413.prisoncore.util.Feedback.page(p)) {
            return;
        }
        if (a.equals("back")) {
            MenuBack.open(plugin, p);
            return;
        }
        if (a.startsWith("join:")) {
            accept(p, new String[] {"accept", a.substring(5)});
        } else if (a.equals("tag")) {
            tag(p, new String[] {"tag"});
        } else if (a.equals("deposit")) {
            List<Double> steps = config.getDoubleList("menu.deposit-buttons");
            if (steps.isEmpty()) {
                steps = Arrays.asList(100_000d, 1_000_000d, 10_000_000d);
            }
            int i = event.getClick() == ClickType.SHIFT_LEFT || event.getClick() == ClickType.SHIFT_RIGHT ? 2
                    : event.getClick() == ClickType.RIGHT ? 1 : 0;
            if (i < steps.size()) {
                deposit(p, String.valueOf(steps.get(i).longValue()));
            }
        }
        Bukkit.getScheduler().runTask(plugin, new Runnable() {
            @Override
            public void run() {
                if (p.isOnline()) {
                    openMenu(p);   // show the new state
                }
            }
        });
    }

    @EventHandler
    public void onDrag(InventoryDragEvent event) {
        if (event.getView().getTopInventory().getHolder() instanceof Menu) {
            event.setCancelled(true);
        }
    }
}
