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
 * /prisoncore badges set <group> <badge> [prio]  - one group, for group names that differ from the badge names
 */
public final class RankBadges {

    /** Badge name -> character. Must match BADGE_CHARS in resource-pack/build_pack.py. */
    public static final Map<String, String> BADGES = new LinkedHashMap<String, String>();

    static {
        BADGES.put("vip", "");
        BADGES.put("elite", "");
        BADGES.put("ultra", "");
        BADGES.put("kingpin", "");
    }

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
            for (String badge : BADGES.keySet()) {
                set(sender, badge, badge, priority);
            }
            return;
        }
        if (sub.equals("set") && args.length > 3) {
            String badge = args[3].toLowerCase(Locale.ROOT);
            if (!BADGES.containsKey(badge)) {
                sender.sendMessage(Text.color("&cUnknown badge &f" + args[3] + "&c. Badges: " + String.join(", ", BADGES.keySet())));
                return;
            }
            set(sender, args[2], badge, args.length > 4 ? parse(args[4], 100) : 100);
            return;
        }
        sender.sendMessage(Text.color("&e/prisoncore badges test &7- show the badges in your chat"));
        sender.sendMessage(Text.color("&e/prisoncore badges setup [priority] &7- badge suffix for vip, elite, ultra, kingpin"));
        sender.sendMessage(Text.color("&e/prisoncore badges set <group> <badge> [priority] &7- one group"));
    }

    /** Runs LuckPerms' own command from the console: suffix = space, white, badge character. */
    private static void set(CommandSender sender, String group, String badge, int priority) {
        String cmd = "lp group " + group + " meta setsuffix " + priority + " \" &f" + BADGES.get(badge) + "\"";
        boolean ok = Bukkit.dispatchCommand(Bukkit.getConsoleSender(), cmd);
        sender.sendMessage(Text.color((ok ? "&aSet the &f" : "&cCouldn't run LuckPerms for &f") + badge
                + (ok ? " &abadge as the suffix of group &f" : " &c(group &f") + group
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
