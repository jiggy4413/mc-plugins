package io.github.jiggy4413.prisoncore.chat;

import io.github.jiggy4413.prisoncore.util.Text;
import java.io.File;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.bukkit.Bukkit;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.command.TabExecutor;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.AsyncPlayerChatEvent;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;

/**
 * A small chat guard (chat.yml), replacing ChatControl for Classic Prison:
 * - bad word filter (catches f.u.c.k, fuuuck, sh1t; whole words only, so "class" and "grass" are fine),
 * - server IP / link blocker with an allow list (the store, the Discord, ...),
 * - /mutechat and /clearchat,
 * - a light anti-spam (delay between messages, no repeating the same message).
 * Chat formatting and colors stay with EssentialsX Chat; muting single players stays with Essentials /mute.
 */
@SuppressWarnings("deprecation")   // AsyncPlayerChatEvent: still fired by Paper and used by EssentialsX Chat
public final class ChatGuard implements Listener, TabExecutor {

    private static final String FILE = "chat.yml";
    private static final Pattern IP = Pattern.compile("(?<![\\d.])\\d{1,3}(?:[.,]\\d{1,3}){3}(?::\\d{1,5})?(?![\\d])");
    private static final String TLDS = "com|net|org|gg|io|me|us|co|xyz|club|eu|uk|tk|ml|ga|cf|gq|info|biz|online|site|fun|pw|cc|tv|ca|de|nl|ru|in|mc|pro|games|host|network|world|live|top|one|store|shop|link|ly";
    private static final Pattern DOMAIN = Pattern.compile("(?<![a-z0-9-])(?:[a-z0-9-]+\\.)+(?:" + TLDS + ")(?![a-z0-9])(?:[:/][^\\s]*)?");
    private static final Pattern COLOR = Pattern.compile("(?i)[&§][0-9a-fk-orx]|[&§]#[0-9a-f]{6}");

    private final JavaPlugin plugin;
    private YamlConfiguration config = new YamlConfiguration();
    private final List<Pattern> badWords = new ArrayList<Pattern>();
    private final Set<String> allowedWords = new HashSet<String>();
    private final List<String> allowedLinks = new ArrayList<String>();
    private final Set<String> filteredCommands = new HashSet<String>();
    private volatile boolean muted;
    private final Map<UUID, Long> lastAt = new ConcurrentHashMap<UUID, Long>();
    private final Map<UUID, String> lastText = new ConcurrentHashMap<UUID, String>();

    public ChatGuard(JavaPlugin plugin) {
        this.plugin = plugin;
    }

    /** Reads chat.yml. Returns a problem message, or null. */
    public String load() {
        File file = new File(plugin.getDataFolder(), FILE);
        if (!file.exists()) {
            plugin.saveResource(FILE, false);
        }
        YamlConfiguration c = new YamlConfiguration();
        try {
            c.load(file);
        } catch (Exception e) {
            return "chat.yml has a mistake: " + e.getMessage();
        }
        config = c;
        badWords.clear();
        for (String w : c.getStringList("filter.words")) {
            Pattern p = wordPattern(w);
            if (p != null) {
                badWords.add(p);
            }
        }
        allowedWords.clear();
        for (String w : c.getStringList("filter.allowed-words")) {
            allowedWords.add(w.toLowerCase(Locale.ROOT).trim());
        }
        allowedLinks.clear();
        for (String l : c.getStringList("links.allowed")) {
            allowedLinks.add(l.toLowerCase(Locale.ROOT).trim());
        }
        filteredCommands.clear();
        for (String cmd : c.getStringList("filter-commands")) {
            filteredCommands.add(cmd.toLowerCase(Locale.ROOT).replace("/", "").trim());
        }
        return null;
    }

    private String msg(String key, String def) {
        return Text.color(config.getString("messages." + key, def));
    }

    // ================================================================== bad words

    /** "fuck" -> f+u+c+k+ (repeats allowed) plus common endings, matched against a whole cleaned-up word. */
    private static Pattern wordPattern(String word) {
        String w = word.toLowerCase(Locale.ROOT).replaceAll("[^a-z]", "");
        if (w.isEmpty()) {
            return null;
        }
        StringBuilder sb = new StringBuilder("^");
        for (char ch : w.toCharArray()) {
            sb.append(ch).append('+');
        }
        sb.append("(?:s|es|ed|er|ers|ing|in|y|ies)?$");
        return Pattern.compile(sb.toString());
    }

    /** lower case, number/symbol look-alikes turned into letters, everything else that isn't a letter removed */
    private static String clean(String token) {
        String t = COLOR.matcher(token).replaceAll("").toLowerCase(Locale.ROOT);
        // punctuation around the word ("fuck!", "(shit)") is not part of it; symbols inside it ("sh!t") are
        int a = 0, b = t.length();
        while (a < b && !keep(t.charAt(a))) {
            a++;
        }
        while (b > a && !keep(t.charAt(b - 1))) {
            b--;
        }
        StringBuilder sb = new StringBuilder();
        for (char ch : t.substring(a, b).toCharArray()) {
            switch (ch) {
                case '0': sb.append('o'); break;
                case '1': case '!': case '|': sb.append('i'); break;
                case '3': sb.append('e'); break;
                case '4': case '@': sb.append('a'); break;
                case '5': case '$': sb.append('s'); break;
                case '7': case '+': sb.append('t'); break;
                case '8': sb.append('b'); break;
                default:
                    if (ch >= 'a' && ch <= 'z') {
                        sb.append(ch);
                    }
            }
        }
        return sb.toString();
    }

    private static boolean keep(char ch) {
        return (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9') || ch == '@' || ch == '$';
    }

    private boolean bad(String cleaned) {
        if (cleaned.length() < 2 || allowedWords.contains(cleaned)) {
            return false;
        }
        for (Pattern p : badWords) {
            if (p.matcher(cleaned).matches()) {
                return true;
            }
        }
        return false;
    }

    /**
     * The message with bad words starred out, or null if it's clean. Catches whole words, words split up by dots or
     * dashes ("f.u.c.k", "sh-it") and words spelled out letter by letter with spaces ("f u c k").
     */
    /** True when the text has no bad words (used for crew names). */
    public boolean isClean(String text) {
        return starBadWords(text) == null;
    }

    String starBadWords(String message) {
        if (badWords.isEmpty()) {
            return null;
        }
        String[] tokens = message.split(" ", -1);
        boolean[] hide = new boolean[tokens.length];
        boolean any = false;
        for (int i = 0; i < tokens.length; i++) {
            if (bad(clean(tokens[i]))) {
                hide[i] = true;
                any = true;
            }
        }
        // letters typed with spaces between them: join runs of 1-character words and check them together
        int i = 0;
        while (i < tokens.length) {
            if (clean(tokens[i]).length() != 1) {
                i++;
                continue;
            }
            int j = i;
            StringBuilder run = new StringBuilder();
            while (j < tokens.length && clean(tokens[j]).length() == 1) {
                run.append(clean(tokens[j]));
                j++;
            }
            if (j - i >= 3) {
                String r = run.toString();
                // look for a bad word anywhere in the run (e.g. "i f u c k" -> "fuck")
                for (int a = 0; a < r.length(); a++) {
                    for (int b = r.length(); b >= a + 3; b--) {
                        if (bad(r.substring(a, b))) {
                            for (int k = i + a; k < i + b; k++) {
                                hide[k] = true;
                            }
                            any = true;
                        }
                    }
                }
            }
            i = j;
        }
        if (!any) {
            return null;
        }
        char star = config.getString("filter.replacement", "*").isEmpty() ? '*' : config.getString("filter.replacement", "*").charAt(0);
        StringBuilder out = new StringBuilder();
        for (int t = 0; t < tokens.length; t++) {
            if (t > 0) {
                out.append(' ');
            }
            if (hide[t]) {
                String plain = COLOR.matcher(tokens[t]).replaceAll("");
                for (int k = 0; k < plain.length(); k++) {
                    out.append(star);
                }
            } else {
                out.append(tokens[t]);
            }
        }
        return out.toString();
    }

    // ================================================================== links and server IPs

    /** the first IP or link in the message that isn't on the allow list, or null */
    String findLink(String message) {
        String m = COLOR.matcher(message).replaceAll("").toLowerCase(Locale.ROOT);
        // undo the usual tricks: "play . server . net", "server(dot)net", "server [dot] net", "server dot net"
        // (a dot with a space only after it is a normal sentence: "ok. me too" is not a link)
        m = m.replaceAll("\\s*[\\(\\[\\{]\\s*(?:dot|\\.)\\s*[\\)\\]\\}]\\s*", ".")
             .replaceAll("\\s+dot\\s+", ".")
             .replaceAll("\\s+\\.\\s*", ".");
        Matcher ip = IP.matcher(m);
        while (ip.find()) {
            if (!allowed(ip.group())) {
                return ip.group();
            }
        }
        Matcher d = DOMAIN.matcher(m);
        while (d.find()) {
            if (!allowed(d.group())) {
                return d.group();
            }
        }
        return null;
    }

    private boolean allowed(String found) {
        for (String a : allowedLinks) {
            if (!a.isEmpty() && found.contains(a)) {
                return true;
            }
        }
        return false;
    }

    // ================================================================== chat

    @EventHandler(priority = EventPriority.LOWEST)
    public void onChat(AsyncPlayerChatEvent event) {
        if (event.isCancelled() || !config.getBoolean("enabled", true)) {
            return;
        }
        Player p = event.getPlayer();
        String message = event.getMessage();

        if (muted && !p.hasPermission("prisoncore.chat.bypass.mute")) {
            event.setCancelled(true);
            p.sendMessage(msg("chat-muted", "&cChat is muted right now."));
            return;
        }
        if (!p.hasPermission("prisoncore.chat.bypass.spam")) {
            long now = System.currentTimeMillis();
            long delay = (long) (config.getDouble("anti-spam.delay-seconds", 1.5) * 1000);
            Long last = lastAt.get(p.getUniqueId());
            if (delay > 0 && last != null && now - last < delay) {
                event.setCancelled(true);
                p.sendMessage(msg("too-fast", "&cSlow down! Wait a moment before chatting again."));
                return;
            }
            String norm = clean(message.replace(" ", ""));
            if (config.getBoolean("anti-spam.block-repeats", true) && norm.length() > 0 && norm.equals(lastText.get(p.getUniqueId()))) {
                event.setCancelled(true);
                p.sendMessage(msg("repeat", "&cDon't repeat the same message."));
                return;
            }
            lastAt.put(p.getUniqueId(), now);
            lastText.put(p.getUniqueId(), norm);
        }
        String cleaned = check(p, message);
        if (cleaned == null) {
            event.setCancelled(true);
        } else if (!cleaned.equals(message)) {
            event.setMessage(cleaned);
        }
    }

    /** Runs the link and word checks. Returns the message to send (maybe starred), or null if it was blocked. */
    private String check(final Player p, String message) {
        if (config.getBoolean("links.enabled", true) && !p.hasPermission("prisoncore.chat.bypass.links")) {
            String link = findLink(message);
            if (link != null) {
                p.sendMessage(msg("link-blocked", "&cAdvertising and links aren't allowed in chat."));
                notifyStaff(msg("staff-link", "&8[&cChat&8] &7{player} tried to post &f{link}")
                        .replace("{player}", p.getName()).replace("{link}", link));
                return null;
            }
        }
        if (config.getBoolean("filter.enabled", true) && !p.hasPermission("prisoncore.chat.bypass.filter")) {
            String starred = starBadWords(message);
            if (starred != null) {
                if (config.getString("filter.mode", "replace").equalsIgnoreCase("block")) {
                    p.sendMessage(msg("word-blocked", "&cPlease keep the chat clean."));
                    return null;
                }
                p.sendMessage(msg("word-replaced", "&cPlease keep the chat clean."));
                return starred;
            }
        }
        return message;
    }

    private void notifyStaff(final String text) {
        Bukkit.getScheduler().runTask(plugin, new Runnable() {
            @Override
            public void run() {
                for (Player o : Bukkit.getOnlinePlayers()) {
                    if (o.hasPermission("prisoncore.chat.notify")) {
                        o.sendMessage(text);
                    }
                }
                plugin.getLogger().info(org.bukkit.ChatColor.stripColor(text));
            }
        });
    }

    /** private messages and other commands from chat.yml go through the same checks */
    @EventHandler(priority = EventPriority.LOWEST, ignoreCancelled = true)
    public void onCommand(PlayerCommandPreprocessEvent event) {
        if (!config.getBoolean("enabled", true)) {
            return;
        }
        String raw = event.getMessage();
        int sp = raw.indexOf(' ');
        if (sp < 0) {
            return;
        }
        String label = raw.substring(1, sp).toLowerCase(Locale.ROOT);
        if (label.contains(":")) {
            label = label.substring(label.indexOf(':') + 1);
        }
        if (!filteredCommands.contains(label)) {
            return;
        }
        Player p = event.getPlayer();
        if (muted && config.getBoolean("mute-blocks-commands", false) && !p.hasPermission("prisoncore.chat.bypass.mute")) {
            event.setCancelled(true);
            p.sendMessage(msg("chat-muted", "&cChat is muted right now."));
            return;
        }
        String args = raw.substring(sp + 1);
        String cleaned = check(p, args);
        if (cleaned == null) {
            event.setCancelled(true);
        } else if (!cleaned.equals(args)) {
            event.setMessage(raw.substring(0, sp + 1) + cleaned);
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        lastAt.remove(event.getPlayer().getUniqueId());
        lastText.remove(event.getPlayer().getUniqueId());
    }

    // ================================================================== /mutechat and /clearchat

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        String name = sender instanceof Player ? sender.getName() : "Console";
        if (command.getName().equalsIgnoreCase("mutechat")) {
            boolean to = args.length > 0 ? args[0].equalsIgnoreCase("on") : !muted;
            muted = to;
            Bukkit.broadcastMessage(to ? msg("muted-broadcast", "&c&lChat has been muted by {player}.").replace("{player}", name)
                    : msg("unmuted-broadcast", "&a&lChat has been unmuted by {player}.").replace("{player}", name));
            return true;
        }
        if (command.getName().equalsIgnoreCase("clearchat")) {
            int lines = Math.max(1, config.getInt("clear-lines", 150));
            StringBuilder blank = new StringBuilder();
            for (int i = 0; i < lines; i++) {
                blank.append(" \n");
            }
            String b = blank.toString();
            for (Player o : Bukkit.getOnlinePlayers()) {
                if (!o.hasPermission("prisoncore.chat.bypass.clear")) {
                    o.sendMessage(b);
                }
            }
            Bukkit.broadcastMessage(msg("cleared-broadcast", "&7Chat was cleared by &f{player}&7.").replace("{player}", name));
            return true;
        }
        return false;
    }

    @Override
    public List<String> onTabComplete(CommandSender sender, Command command, String alias, String[] args) {
        List<String> out = new ArrayList<String>();
        if (command.getName().equalsIgnoreCase("mutechat") && args.length == 1) {
            for (String s : new String[] {"on", "off"}) {
                if (s.startsWith(args[0].toLowerCase(Locale.ROOT))) {
                    out.add(s);
                }
            }
        }
        return out;
    }
}
