package io.github.jiggy4413.prisoncore.chat;

import io.github.jiggy4413.prisoncore.util.Text;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import org.bukkit.Bukkit;
import org.bukkit.command.CommandSender;

/**
 * Rank badges from the resource pack (a coloured box with the rank name): each one is a private-use character that
 * the pack's font draws as a picture. Copying those characters through a web console or chat app often loses them,
 * so this command puts them into LuckPerms itself.
 *
 * /prisoncore badges test                        - shows the four badges in your chat (checks the pack is loaded)
 * /prisoncore badges setup [priority]            - suffix for vip, elite, ultra and kingpin (default priority 100)
 * /prisoncore badges set <group> <badge> [prio] [suffix|prefix]
 *                                               - one group (any badge, e.g. staff ranks as a prefix)
 */
public final class RankBadges {

    /** Badge name -> character. Must match BADGE_CHARS in resource-pack/build_pack.py. */
    public static final Map<String, String> BADGES = new LinkedHashMap<String, String>();

    static {
        BADGES.put("vip", "\ue100");
        BADGES.put("elite", "\ue101");
        BADGES.put("ultra", "\ue102");
        BADGES.put("kingpin", "\ue103");
        BADGES.put("owner", "\ue104");
        BADGES.put("developer", "\ue105");
        BADGES.put("moderator", "\ue106");
        BADGES.put("helper", "\ue107");
        BADGES.put("admin", "\ue108");
    }

    /** The donor ranks that "setup" gives a suffix. Staff badges are set one by one with "set". */
    private static final String[] DONOR = {"vip", "elite", "ultra", "kingpin"};

    private RankBadges() {
    }

    public static void command(CommandSender sender, String[] args) {
        if (!sender.hasPermission("prisoncore.admin")) {
            sender.sendMessage(Text.color("&cYou don't have permission to do that."));
            return;
        }
        String sub = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : "";
        if (sub.equals("test")) {
            StringBuilder line = new StringBuilder("§7Badges: ");
            for (Map.Entry<String, String> e : BADGES.entrySet()) {
                line.append("§f").append(e.getValue()).append(' ');
            }
            sender.sendMessage(line.toString());
            sender.sendMessage(Text.color("&7If you see empty boxes, the new resource pack isn't loaded."));
            return;
        }
        if (sub.equals("setup")) {
            int priority = args.length > 2 ? parse(args[2], 100) : 100;
            for (String badge : DONOR) {
                set(sender, badge, badge, priority, false);
            }
            return;
        }
        if (sub.equals("set") && args.length > 3) {
            String badge = args[3].toLowerCase(Locale.ROOT);
            if (!BADGES.containsKey(badge)) {
                sender.sendMessage(Text.color("&cUnknown badge &f" + args[3] + "&c. Badges: " + String.join(", ", BADGES.keySet())));
                return;
            }
            boolean prefix = args.length > 5 && args[5].equalsIgnoreCase("prefix");
            set(sender, args[2], badge, args.length > 4 ? parse(args[4], 100) : 100, prefix);
            return;
        }
        sender.sendMessage(Text.color("&e/prisoncore badges test &7- show the badges in your chat"));
        sender.sendMessage(Text.color("&e/prisoncore badges setup [priority] &7- badge suffix for vip, elite, ultra, kingpin"));
        sender.sendMessage(Text.color("&e/prisoncore badges set <group> <badge> [priority] [suffix|prefix] &7- one group"));
        sender.sendMessage(Text.color("&7Badges: " + String.join(", ", BADGES.keySet())));
    }

    /**
     * Runs LuckPerms' own command from the console. Suffix = space, white, badge; prefix = white, badge, space.
     * (Chat formats may still need their own spaces: some setups drop the leading space.)
     */
    private static void set(CommandSender sender, String group, String badge, int priority, boolean prefix) {
        String value = prefix ? "&f" + BADGES.get(badge) + " " : "&f" + BADGES.get(badge);   // no space before a suffix (owner)
        String cmd = "lp group " + group + " meta set" + (prefix ? "prefix " : "suffix ") + priority + " \"" + value + "\"";
        boolean ok = Bukkit.dispatchCommand(Bukkit.getConsoleSender(), cmd);
        sender.sendMessage(Text.color((ok ? "&aSet the &f" : "&cCouldn't run LuckPerms for &f") + badge
                + (ok ? " &abadge as the " + (prefix ? "prefix" : "suffix") + " of group &f" : " &c(group &f") + group
                + (ok ? " &a(priority " + priority + ")." : "&c). Is LuckPerms installed?")));
    }

    private static int parse(String s, int fallback) {
        try {
            return Integer.parseInt(s);
        } catch (NumberFormatException e) {
            return fallback;
        }
    }
}
