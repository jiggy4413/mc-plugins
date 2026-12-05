package io.github.jiggy4413.prisoncore.util;

import java.util.Iterator;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.bukkit.entity.Player;

/**
 * Per-player rate limits for menu clicks.
 * <ul>
 * <li>{@link #deny(Player)}: "you can't do that" feedback (message + sound) at most once per second, so spam
 * clicking a locked rank or an enchant you can't afford doesn't flood chat and sounds. The click itself is
 * still refused every time.</li>
 * <li>{@link #enchant(Player)}: at most one Enchanter purchase per second, so players can't level items by
 * spam clicking.</li>
 * <li>{@link #page(Player)}: menu page / tab changes at most twice a second, because each one rebuilds the menu.</li>
 * </ul>
 */
public final class Feedback {

    /** At most one deny message + sound per player per second. */
    public static final long DENY_MS = 1000L;
    /** At most one Enchanter purchase per player per second. */
    public static final long ENCHANT_MS = 1000L;
    /** Menu page / tab changes (each one rebuilds the whole menu): at most one per half second. */
    public static final long PAGE_MS = 500L;

    private static final Map<String, Long> LAST = new ConcurrentHashMap<String, Long>();

    private Feedback() {
    }

    /** True if this player may get deny feedback now (and starts the wait), false while it's waiting. */
    public static boolean deny(Player player) {
        return ready(player, "deny", DENY_MS);
    }

    /** True if this player may buy an enchant now (and starts the wait), false while it's waiting. */
    public static boolean enchant(Player player) {
        return ready(player, "enchant", ENCHANT_MS);
    }

    /** True if this player may change page or tab in a menu now (and starts the wait). */
    public static boolean page(Player player) {
        return ready(player, "page", PAGE_MS);
    }

    private static boolean ready(Player player, String what, long wait) {
        long now = System.currentTimeMillis();
        String key = player.getUniqueId() + ":" + what;
        Long last = LAST.get(key);
        if (last != null && now - last < wait) {
            return false;
        }
        LAST.put(key, now);
        if (LAST.size() > 1000) {
            prune(now);
        }
        return true;
    }

    private static void prune(long now) {
        long longest = Math.max(DENY_MS, ENCHANT_MS);
        Iterator<Map.Entry<String, Long>> it = LAST.entrySet().iterator();
        while (it.hasNext()) {
            if (now - it.next().getValue() >= longest) {
                it.remove();
            }
        }
    }
}
