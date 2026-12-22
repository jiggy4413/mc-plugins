package io.github.jiggy4413.prisoncore;

import io.github.jiggy4413.prisoncore.menu.MenuListener;
import io.github.jiggy4413.prisoncore.menu.RanksMenu;
import io.github.jiggy4413.prisoncore.mines.MineCommand;
import io.github.jiggy4413.prisoncore.mines.MineListener;
import io.github.jiggy4413.prisoncore.mines.MineManager;
import io.github.jiggy4413.prisoncore.mines.PapiHook;
import io.github.jiggy4413.prisoncore.rankup.RankupBridge;
import io.github.jiggy4413.prisoncore.update.HotSwap;
import io.github.jiggy4413.prisoncore.util.Text;
import io.github.jiggy4413.prisoncore.board.Board;
import io.github.jiggy4413.prisoncore.enchants.Enchants;
import io.github.jiggy4413.prisoncore.help.Help;
import io.github.jiggy4413.prisoncore.store.Store;
import io.github.jiggy4413.prisoncore.tokens.PvpPoints;
import io.github.jiggy4413.prisoncore.tokens.Tokens;
import io.github.jiggy4413.prisoncore.warps.Warps;
import io.github.jiggy4413.prisoncore.warps.WarpsListener;
import io.github.jiggy4413.prisoncore.world.VoidGenerator;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.md_5.bungee.api.ChatColor;
import org.bukkit.configuration.InvalidConfigurationException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.generator.ChunkGenerator;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.java.JavaPlugin;

public final class PrisonCore extends JavaPlugin {

    private static final String MENU_FILE = "ranks-menu.yml";

    private FileConfiguration menuConfig;
    /** Null when Rankup isn't installed or failed to hook. */
    private RankupBridge rankup;
    private HotSwap hotSwap;
    private MineManager mines;
    private Warps warps;
    private Help help;
    private Tokens tokens;
    private Board board;
    private PvpPoints pvp;
    private Enchants enchants;
    private io.github.jiggy4413.prisoncore.enchants.EnchantEffects enchantEffects;
    private io.github.jiggy4413.prisoncore.enchants.SpecialItems specialItems;
    private Store store;
    private io.github.jiggy4413.prisoncore.menu.ServerMenu serverMenu;
    private io.github.jiggy4413.prisoncore.debug.TotemDebug totemDebug;
    private io.github.jiggy4413.prisoncore.npc.NpcCommandPass npcCommands;
    private io.github.jiggy4413.prisoncore.auto.AutoMine autoMine;
    private io.github.jiggy4413.prisoncore.enchants.DamageTooltip damageTooltip;
    private io.github.jiggy4413.prisoncore.cosmetics.Cosmetics cosmetics;
    private io.github.jiggy4413.prisoncore.soulbound.Soulbound soulbound;
    private io.github.jiggy4413.prisoncore.enchants.LungeCooldown lungeCooldown;
    private io.github.jiggy4413.prisoncore.chat.ChatGuard chatGuard;
    private io.github.jiggy4413.prisoncore.blackmarket.BlackMarket blackMarket;
    private io.github.jiggy4413.prisoncore.enchants.ItemsMenu itemsMenu;
    private io.github.jiggy4413.prisoncore.crew.Crews crews;
    private io.github.jiggy4413.prisoncore.quest.Quests quests;
    /** The PlaceholderAPI expansion, kept as Object so this class never needs PlaceholderAPI. */
    private Object placeholders;

    @Override
    public void onEnable() {
        // Load classes needed while unloading now, in case the jar is replaced while running.
        preload("io.github.jiggy4413.prisoncore.menu.RanksMenu",
                "io.github.jiggy4413.prisoncore.world.VoidGenerator",
                "io.github.jiggy4413.prisoncore.util.ItemTemplate",
                "io.github.jiggy4413.prisoncore.util.Text",
                "io.github.jiggy4413.prisoncore.mines.MineManager",
                "io.github.jiggy4413.prisoncore.mines.Mine",
                "io.github.jiggy4413.prisoncore.mines.ResetJob",
                "io.github.jiggy4413.prisoncore.mines.Composition",
                "io.github.jiggy4413.prisoncore.mines.MineText",
                "io.github.jiggy4413.prisoncore.util.YamlFile",
                "io.github.jiggy4413.prisoncore.warps.Warps",
                "io.github.jiggy4413.prisoncore.warps.WarpsMenu",
                "io.github.jiggy4413.prisoncore.tokens.Tokens",
                "io.github.jiggy4413.prisoncore.board.Board",
                "io.github.jiggy4413.prisoncore.tokens.PvpPoints",
                "io.github.jiggy4413.prisoncore.enchants.Enchants",
                "io.github.jiggy4413.prisoncore.enchants.EnchantMenu",
                "io.github.jiggy4413.prisoncore.store.Store",
                "io.github.jiggy4413.prisoncore.enchants.EnchantEffects",
                "io.github.jiggy4413.prisoncore.enchants.WeaponEnchants",
                "io.github.jiggy4413.prisoncore.enchants.MythEnchants",
                "io.github.jiggy4413.prisoncore.soulbound.Soulbound",
                "io.github.jiggy4413.prisoncore.chat.ChatGuard",
                "io.github.jiggy4413.prisoncore.blackmarket.BlackMarket",
                "io.github.jiggy4413.prisoncore.enchants.SpecialItems",
                "io.github.jiggy4413.prisoncore.store.Store$Menu");
        hotSwap = new HotSwap(this, getFile());

        loadMenuConfig();
        hookRankup();
        getServer().getPluginManager().registerEvents(new MenuListener(this), this);

        mines = new MineManager(this);
        mines.load();
        getServer().getPluginManager().registerEvents(new MineListener(mines), this);
        MineCommand mineCommand = new MineCommand(mines, getDataFolder().getParentFile());
        getCommand("pmine").setExecutor(mineCommand);
        getCommand("pmine").setTabCompleter(mineCommand);
        mines.start();

        warps = new Warps(this, mines);
        warps.load();
        getServer().getPluginManager().registerEvents(new WarpsListener(warps), this);
        getCommand("prisonwarps").setExecutor(warps);
        warps.start();

        help = new Help(this);
        help.load();
        getServer().getPluginManager().registerEvents(help, this);
        getCommand("prisonhelp").setExecutor(help);

        tokens = new Tokens(this, mines);
        tokens.load();
        tokens.loadBalances();
        getServer().getPluginManager().registerEvents(tokens, this);
        getCommand("tokens").setExecutor(tokens);
        getCommand("tokens").setTabCompleter(tokens);
        tokens.start();

        pvp = new PvpPoints(this, tokens);
        pvp.loadBalances();
        getServer().getPluginManager().registerEvents(pvp, this);
        getCommand("pvppoints").setExecutor(pvp);
        pvp.start();

        enchants = new Enchants(this, mines, tokens, pvp);
        enchants.load();
        getServer().getPluginManager().registerEvents(enchants, this);
        getCommand("prisonenchants").setExecutor(enchants);
        getCommand("prisonenchants").setTabCompleter(enchants);
        enchants.start();
        enchantEffects = new io.github.jiggy4413.prisoncore.enchants.EnchantEffects(enchants, mines, tokens);
        getServer().getPluginManager().registerEvents(enchantEffects, this);
        getServer().getPluginManager().registerEvents(new io.github.jiggy4413.prisoncore.enchants.WeaponEnchants(enchants), this);
        getServer().getPluginManager().registerEvents(new io.github.jiggy4413.prisoncore.enchants.MythEnchants(enchants, mines), this);
        lungeCooldown = new io.github.jiggy4413.prisoncore.enchants.LungeCooldown(this, enchants);
        String lungeNote = lungeCooldown.install();
        if (lungeNote != null) {
            getLogger().warning(lungeNote);
        }
        lungeCooldown.start();
        getServer().getPluginManager().registerEvents(lungeCooldown, this);
        enchantEffects.start();
        cosmetics = new io.github.jiggy4413.prisoncore.cosmetics.Cosmetics(this);
        cosmetics.load();
        getServer().getPluginManager().registerEvents(cosmetics, this);
        getCommand("cosmetics").setExecutor(cosmetics);
        cosmetics.start();
        soulbound = new io.github.jiggy4413.prisoncore.soulbound.Soulbound(this);
        String soulboundProblem = soulbound.load();
        if (soulboundProblem != null) {
            getLogger().warning(soulboundProblem);
        }
        getServer().getPluginManager().registerEvents(soulbound, this);
        chatGuard = new io.github.jiggy4413.prisoncore.chat.ChatGuard(this);
        String chatProblem = chatGuard.load();
        if (chatProblem != null) {
            getLogger().warning(chatProblem);
        }
        getServer().getPluginManager().registerEvents(chatGuard, this);
        getCommand("mutechat").setExecutor(chatGuard);
        getCommand("mutechat").setTabCompleter(chatGuard);
        getCommand("clearchat").setExecutor(chatGuard);
        damageTooltip = new io.github.jiggy4413.prisoncore.enchants.DamageTooltip(this);
        getServer().getPluginManager().registerEvents(damageTooltip, this);
        // after every plugin is up, so OldCombatMechanics' config is readable
        getServer().getScheduler().runTask(this, new Runnable() {
            @Override
            public void run() {
                damageTooltip.load(enchants.flag("damage-tooltip", true));
                damageTooltip.updateAllOnline();
            }
        });
        specialItems = new io.github.jiggy4413.prisoncore.enchants.SpecialItems(this, enchants);
        specialItems.load();
        io.github.jiggy4413.prisoncore.enchants.ItemsMenu itemsMenuTmp =
                new io.github.jiggy4413.prisoncore.enchants.ItemsMenu(specialItems, cosmetics, soulbound);
        getServer().getPluginManager().registerEvents(itemsMenuTmp, this);
        itemsMenu = itemsMenuTmp;
        blackMarket = new io.github.jiggy4413.prisoncore.blackmarket.BlackMarket(this, tokens, specialItems, soulbound);
        String bmProblem = blackMarket.load();
        if (bmProblem != null) {
            getLogger().warning(bmProblem);
        }
        getServer().getPluginManager().registerEvents(blackMarket, this);
        blackMarket.start();
        getCommand("blackmarket").setExecutor(new org.bukkit.command.CommandExecutor() {
            @Override
            public boolean onCommand(CommandSender sender, org.bukkit.command.Command command, String label, String[] args) {
                if (!(sender instanceof org.bukkit.entity.Player)) {
                    sender.sendMessage("Players only. From the console use /prisoncore blackmarket <player>.");
                    return true;
                }
                blackMarket.open((org.bukkit.entity.Player) sender);
                return true;
            }
        });
        totemDebug = new io.github.jiggy4413.prisoncore.debug.TotemDebug(this);
        getServer().getPluginManager().registerEvents(totemDebug, this);
        autoMine = new io.github.jiggy4413.prisoncore.auto.AutoMine(this);
        autoMine.load();
        getServer().getPluginManager().registerEvents(autoMine, this);
        for (String c : new String[] {"autosmelt", "autopickup", "auto"}) {
            getCommand(c).setExecutor(autoMine);
            getCommand(c).setTabCompleter(autoMine);
        }
        final io.github.jiggy4413.prisoncore.auto.AutoMine am = autoMine;
        enchants.setAutoSmelt(new java.util.function.Predicate<Player>() {
            @Override
            public boolean test(Player p) {
                return am.isSmelt(p);
            }
        });
        npcCommands = new io.github.jiggy4413.prisoncore.npc.NpcCommandPass(this);
        npcCommands.load();
        getServer().getPluginManager().registerEvents(npcCommands, this);

        serverMenu = new io.github.jiggy4413.prisoncore.menu.ServerMenu(this);
        String smProblem = serverMenu.load();
        if (smProblem != null) {
            getLogger().warning(smProblem);
        }
        getServer().getPluginManager().registerEvents(serverMenu, this);
        getCommand("servermenu").setExecutor(serverMenu);

        store = new Store(this);
        store.load();
        getServer().getPluginManager().registerEvents(store, this);
        getCommand("prisonstore").setExecutor(store);

        getServer().getPluginManager().registerEvents(new io.github.jiggy4413.prisoncore.world.UnbreakableAnvils(), this);

        quests = new io.github.jiggy4413.prisoncore.quest.Quests(this, mines, tokens);
        String questProblem = quests.load();
        if (questProblem != null) {
            getLogger().warning(questProblem);
        }
        getServer().getPluginManager().registerEvents(quests, this);
        quests.start();

        crews = new io.github.jiggy4413.prisoncore.crew.Crews(this, chatGuard);
        String crewProblem = crews.load();
        if (crewProblem != null) {
            getLogger().warning(crewProblem);
        }
        getServer().getPluginManager().registerEvents(crews, this);
        getCommand("crew").setExecutor(crews);
        getCommand("crew").setTabCompleter(crews);
        crews.start();

        board = new Board(this, tokens);
        board.load();
        getServer().getPluginManager().registerEvents(board, this);
        getCommand("prisonboard").setExecutor(board);
        board.start();

        if (getServer().getPluginManager().isPluginEnabled("PlaceholderAPI")) {
            try {
                io.github.jiggy4413.prisoncore.mines.MinePlaceholders.pvp = pvp;
                placeholders = PapiHook.register(this, mines, tokens);
            } catch (Throwable t) {
                getLogger().warning("Couldn't add PlaceholderAPI placeholders: " + t);
            }
        }
        getLogger().info("PrisonCore " + getDescription().getVersion() + " enabled.");
    }

    /**
     * Lets Multiverse (or bukkit.yml) create empty worlds: /mv create <name> normal -g PrisonCore
     */
    @Override
    public ChunkGenerator getDefaultWorldGenerator(String worldName, String id) {
        return new VoidGenerator();
    }

    /** Loads classes (and their anonymous inner classes) now, so a live jar swap can't break them. */
    private void preload(String... names) {
        ClassLoader cl = getClass().getClassLoader();
        for (String name : names) {
            try {
                Class.forName(name, false, cl);
                for (int i = 1; i <= 9; i++) {
                    try {
                        Class.forName(name + "$" + i, false, cl);
                    } catch (ClassNotFoundException e) {
                        break;
                    }
                }
            } catch (ClassNotFoundException e) {
                getLogger().warning("Couldn't preload " + name);
            }
        }
        // named inner classes
        for (String inner : new String[] {"io.github.jiggy4413.prisoncore.mines.MrlImporter$Result",
                "io.github.jiggy4413.prisoncore.warps.Warps$Entry",
                "io.github.jiggy4413.prisoncore.warps.Warps$Viewer"}) {
            try {
                Class.forName(inner, false, cl);
            } catch (ClassNotFoundException ignored) {
                // not critical
            }
        }
    }

    @Override
    public void onDisable() {
        if (lungeCooldown != null) {
            lungeCooldown.stop();
        }
        if (blackMarket != null) {
            blackMarket.stop();
        }
        if (crews != null) {
            crews.stop(); // take the crew names off everyone's screens
        }
        if (quests != null) {
            quests.stop(); // save quest progress
        }
        if (cosmetics != null) {
            cosmetics.stop(); // remove the back bling displays
        }
        if (totemDebug != null) {
            totemDebug.stop(); // give other plugins their own totem listeners back
        }
        if (placeholders != null) {
            try {
                PapiHook.unregister(placeholders);
            } catch (Throwable ignored) {
                // PlaceholderAPI may already be gone during shutdown
            }
            placeholders = null;
        }
        if (warps != null) {
            warps.stop();
            warps.closeAll();
        }
        if (board != null) {
            board.shutdown();
        }
        if (store != null) {
            store.stop();
            store.closeAll();
        }
        if (enchantEffects != null) {
            enchantEffects.stop();
        }
        if (enchants != null) {
            enchants.stop();
            enchants.closeAll();
        }
        if (pvp != null) {
            pvp.stop();
            pvp.saveNow();
        }
        if (tokens != null) {
            tokens.stop();
            tokens.saveNow();
        }
        if (mines != null) {
            mines.shutdown();   // finishes a half-done reset so no mine is left half full
        }
        // close any open menus so nobody keeps a stale one
        for (Player p : getServer().getOnlinePlayers()) {
            InventoryHolder holder = p.getOpenInventory().getTopInventory().getHolder();
            if (holder instanceof RanksMenu) {
                p.closeInventory();
            }
        }
    }

    // ------------------------------------------------------------------ config

    /**
     * Reads ranks-menu.yml, creating it from the default the first time.
     * If the file has a mistake, the menu keeps its previous settings and this returns a
     * short description of the problem (null when everything loaded fine).
     */
    public String loadMenuConfig() {
        File file = new File(getDataFolder(), MENU_FILE);
        if (!file.exists()) {
            saveResource(MENU_FILE, false);
        }

        YamlConfiguration builtIn = YamlConfiguration.loadConfiguration(
                new InputStreamReader(getResource(MENU_FILE), StandardCharsets.UTF_8));
        String problem = null;
        YamlConfiguration config = new YamlConfiguration();
        try {
            String text = new String(Files.readAllBytes(file.toPath()), StandardCharsets.UTF_8);
            problem = findTab(text);
            if (problem == null) {
                config.loadFromString(text);
            }
        } catch (InvalidConfigurationException e) {
            problem = describeYamlError(e.getMessage());
        } catch (IOException e) {
            problem = "Couldn't read " + MENU_FILE + ": " + e.getMessage();
        }

        if (problem != null) {
            getLogger().severe(MENU_FILE + " has a mistake: " + problem);
            if (menuConfig != null) {
                return problem; // keep the settings that were working
            }
            config = new YamlConfiguration(); // first start: use built-in settings only
        }
        // fall back to built-in defaults for anything missing from the file
        config.setDefaults(builtIn);
        menuConfig = config;
        return problem;
    }

    /** YAML doesn't allow tab characters for indentation, a very common mistake. */
    private static String findTab(String text) {
        String[] lines = text.split("\n", -1);
        for (int i = 0; i < lines.length; i++) {
            String line = lines[i];
            int hash = line.indexOf('#');
            String beforeComment = hash >= 0 ? line.substring(0, hash) : line;
            if (beforeComment.indexOf('\t') >= 0) {
                return "line " + (i + 1) + " has a Tab character. Use spaces to indent instead.";
            }
        }
        return null;
    }

    /** Keeps the useful part of SnakeYAML's long error, e.g. "line 12, column 5". */
    private static String describeYamlError(String message) {
        if (message == null) {
            return "invalid YAML";
        }
        Matcher m = Pattern.compile("line (\\d+), column (\\d+)").matcher(message);
        String where = m.find() ? " near line " + m.group(1) + ", column " + m.group(2) : "";
        String first = message.trim().split("\n")[0].trim();
        return "invalid YAML" + where + " (" + first + "). Check indentation and quotes.";
    }

    public FileConfiguration getMenuConfig() {
        return menuConfig;
    }

    // ------------------------------------------------------------------ rankup

    private void hookRankup() {
        Plugin plugin = getServer().getPluginManager().getPlugin("Rankup");
        if (plugin == null || !plugin.isEnabled()) {
            getLogger().warning("Rankup isn't installed or enabled, so the ranks menu is off.");
            rankup = null;
            return;
        }
        try {
            rankup = RankupBridge.create(plugin);
            getLogger().info("Hooked into Rankup " + plugin.getDescription().getVersion() + ".");
        } catch (Throwable t) {
            // e.g. a Rankup version whose code differs from 3.15.3
            rankup = null;
            getLogger().severe("Couldn't hook into Rankup: " + t);
        }
    }

    public RankupBridge getRankup() {
        return rankup;
    }

    public boolean isRanksMenuAvailable() {
        return rankup != null && rankup.ranksAvailable();
    }

    public void openRanksMenu(Player player, RanksMenu.Tab tab) {
        if (!isRanksMenuAvailable()) {
            player.sendMessage(Text.color(player, menuConfig.getString("messages.unavailable")));
            return;
        }
        try {
            new RanksMenu(this, player, tab).open();
        } catch (Throwable t) {
            player.sendMessage(Text.color(player, menuConfig.getString("messages.unavailable")));
            getLogger().severe("Error opening the ranks menu for " + player.getName() + ": " + t);
            t.printStackTrace();
        }
    }

    // ------------------------------------------------------------------ commands

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (command.getName().equalsIgnoreCase("prisonranks")) {
            if (!(sender instanceof Player)) {
                sender.sendMessage("Only players can open the ranks menu.");
                return true;
            }
            boolean prestiges = args.length > 0 && args[0].toLowerCase().startsWith("p");
            openRanksMenu((Player) sender, prestiges ? RanksMenu.Tab.PRESTIGES : RanksMenu.Tab.RANKS);
            return true;
        }

        // /prisoncore give <player> <item> [amount]
        if (args.length > 0 && args[0].equalsIgnoreCase("give")) {
            specialItems.give(sender, args);
            return true;
        }

        // /prisoncore items: admin menu with every custom item and cosmetic
        if (args.length > 0 && args[0].equalsIgnoreCase("items")) {
            itemsMenu.command(sender);
            return true;
        }

        // /prisoncore cosmetic unlock|lock <player> <id> (crate rewards, run from the console)
        if (args.length > 0 && args[0].equalsIgnoreCase("cosmetic")) {
            cosmetics.adminCommand(sender, args);
            return true;
        }

        // /prisoncore soulbound <player> [amount] (crate rewards / Tebex, run from the console)
        if (args.length > 0 && args[0].equalsIgnoreCase("soulbound")) {
            soulbound.command(sender, args);
            return true;
        }

        // /prisoncore blackmarket <player> | stock | reroll (the Black Market NPC runs it from the console)
        if (args.length > 0 && args[0].equalsIgnoreCase("blackmarket")) {
            blackMarket.command(sender, args);
            return true;
        }

        // /prisoncore sellall <player> (for sell NPCs, run from the console)
        if (args.length > 0 && args[0].equalsIgnoreCase("sellall")) {
            io.github.jiggy4413.prisoncore.sell.SellAllCommand.run(sender, args);
            return true;
        }

        // /prisoncore badges test | setup [priority] | set <group> <badge> [priority]
        if (args.length > 0 && args[0].equalsIgnoreCase("badges")) {
            io.github.jiggy4413.prisoncore.chat.RankBadges.command(sender, args);
            return true;
        }

        // /prisoncore debug totems
        if (args.length > 0 && args[0].equalsIgnoreCase("debug")) {
            totemDebug.command(sender, args);
            return true;
        }

        // /prisoncore
        if (args.length > 0 && args[0].equalsIgnoreCase("reload")) {
            if (!sender.hasPermission("prisoncore.admin")) {
                sender.sendMessage(Text.color("&cYou don't have permission to do that."));
                return true;
            }
            // A newer jar was dropped in. Live swapping is OFF: on Paper 1.21.11 the old copy wasn't fully unloaded,
            // so every swap left another PrisonCore running (6 in /pl) and commands/menus stopped working.
            // Only the configs reload; the new jar needs a restart.
            File update = hotSwap.findUpdate();
            if (update != null) {
                sender.sendMessage(Text.color("&eNew PrisonCore jar found (&f" + update.getName()
                        + "&e). &cRestart the server to load it &7(delete the old PrisonCore jar first). Reloading configs only."));
            }

            // otherwise just reload the config
            try {
                String problem = loadMenuConfig();
                hookRankup();
                String minesProblem = mines.load();
                if (minesProblem != null) {
                    sender.sendMessage(Text.color("&c" + minesProblem));
                }
                String warpsProblem = warps.load();
                warps.start();
                if (warpsProblem != null) {
                    sender.sendMessage(ChatColor.RED + warpsProblem);
                }
                String helpProblem = help.load();
                if (helpProblem != null) {
                    sender.sendMessage(ChatColor.RED + helpProblem);
                }
                String tokensProblem = tokens.load();
                if (tokensProblem != null) {
                    sender.sendMessage(ChatColor.RED + tokensProblem);
                }
                String storeProblem = store.load();
                if (storeProblem != null) {
                    sender.sendMessage(ChatColor.RED + storeProblem);
                }
                String enchantsProblem = enchants.load();
                String lungeNote = lungeCooldown.install();
                if (lungeNote != null) {
                    sender.sendMessage(ChatColor.YELLOW + lungeNote);
                }
                cosmetics.load();
                String soulProblem = soulbound.load();
                if (soulProblem != null) {
                    sender.sendMessage(ChatColor.RED + soulProblem);
                }
                String chatProblem = chatGuard.load();
                if (chatProblem != null) {
                    sender.sendMessage(ChatColor.RED + chatProblem);
                }
                String questProblem = quests.load();
                if (questProblem != null) {
                    sender.sendMessage(ChatColor.RED + questProblem);
                }
                String crewProblem = crews.load();
                if (crewProblem != null) {
                    sender.sendMessage(ChatColor.RED + crewProblem);
                }
                String bmProblem = blackMarket.load();
                if (bmProblem != null) {
                    sender.sendMessage(ChatColor.RED + bmProblem);
                }
                damageTooltip.load(enchants.flag("damage-tooltip", true));
                damageTooltip.updateAllOnline();
                String itemsProblem = specialItems.load();
                if (itemsProblem != null) {
                    sender.sendMessage(ChatColor.RED + itemsProblem);
                }
                if (enchantsProblem != null) {
                    sender.sendMessage(ChatColor.RED + enchantsProblem);
                }
                String smProblem = serverMenu.load();
                if (smProblem != null) {
                    sender.sendMessage(ChatColor.RED + smProblem);
                }
                npcCommands.load();
                autoMine.load();
                String boardProblem = board.load();
                board.start();
                if (boardProblem != null) {
                    sender.sendMessage(ChatColor.RED + boardProblem);
                }
                if (problem != null) {
                    // color codes off on purpose so the message shows exactly what's in the file
                    sender.sendMessage(Text.color("&cranks-menu.yml has a mistake, so nothing changed:"));
                    sender.sendMessage(ChatColor.GRAY + problem);
                } else {
                    sender.sendMessage(Text.color("&aPrisonCore reloaded &7(ranks-menu.yml, mines.yml, warps-menu.yml, help.yml, tokens.yml, scoreboard.yml, enchants.yml, store.yml, items.yml, npc-commands.yml, autominer.yml, soulbound.yml, chat.yml, blackmarket.yml, server-menu.yml, crews.yml, quests.yml). No new jar found."));
                }
            } catch (Exception e) {
                sender.sendMessage(Text.color("&cReload failed: " + e.getMessage() + " &7(check ranks-menu.yml for a YAML mistake)"));
                getLogger().severe("Reload failed: " + e);
            }
            return true;
        }

        sender.sendMessage(Text.color("<gradient:#FFB347:#FFD700>&lPrisonCore</gradient> &7v"
                + getDescription().getVersion()));
        sender.sendMessage(Text.color("&7Ranks menu: " + (isRanksMenuAvailable() ? "&aactive" : "&cinactive (Rankup not found)")));
        if (sender.hasPermission("prisoncore.admin")) {
            sender.sendMessage(Text.color("&e/prisoncore reload &7- reload ranks-menu.yml, or load a newer PrisonCore jar"));
            sender.sendMessage(Text.color("&e/prisoncore items &7- menu with every custom item and cosmetic (click to get)"));
            sender.sendMessage(Text.color("&e/prisoncore sellall <player> &7- sell a player's inventory at shop prices (sell NPCs)"));
            sender.sendMessage(Text.color("&e/prisoncore blackmarket <player|stock|reroll> &7- open the Black Market for a player (NPC), or manage its stock"));
            sender.sendMessage(Text.color("&e/prisoncore cosmetic <unlock|lock> <player> <id|all|tab> &7- give/take cosmetics (crates)"));
            sender.sendMessage(Text.color("&e/prisoncore debug totems &7- find out why totems don't save players"));
        }
        return true;
    }

    @Override
    public List<String> onTabComplete(CommandSender sender, Command command, String alias, String[] args) {
        if (args.length == 2 && args[0].equalsIgnoreCase("debug") && sender.hasPermission("prisoncore.admin")) {
            return "totems".startsWith(args[1].toLowerCase()) ? Collections.singletonList("totems") : Collections.<String>emptyList();
        }
        if (args.length == 2 && args[0].equalsIgnoreCase("badges") && sender.hasPermission("prisoncore.admin")) {
            List<String> subs = new ArrayList<String>();
            for (String s : Arrays.asList("test", "setup", "set")) {
                if (s.startsWith(args[1].toLowerCase())) {
                    subs.add(s);
                }
            }
            return subs;
        }
        if (args.length != 1) {
            return Collections.emptyList();
        }
        List<String> options = command.getName().equalsIgnoreCase("prisonranks")
                ? Arrays.asList("ranks", "prestiges")
                : (sender.hasPermission("prisoncore.admin") ? Arrays.asList("reload", "give", "items", "sellall", "cosmetic", "soulbound", "blackmarket", "badges", "debug") : Collections.<String>emptyList());
        List<String> out = new ArrayList<String>();
        for (String o : options) {
            if (o.startsWith(args[0].toLowerCase())) {
                out.add(o);
            }
        }
        return out;
    }
}
