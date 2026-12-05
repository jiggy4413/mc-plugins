package io.github.jiggy4413.prisoncore.util;

import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.bukkit.entity.Player;

/**
 * Rate limit for "you can't do that" feedback in menus (deny message + sound).
 * Spam clicking a locked rank or an enchant you can't afford used to send a message and a
 * sound on every click; now a player gets that feedback at most once per {@link #DENY_MS}.
 * The click itself is still refused every time; only the message/sound is skipped.
 */
public final class Feedback {

    /** At most one deny message + sound per player per second. */
    public static final long DENY_MS = 1000L;

    private static final Map<UUID, Long> LAST_DENY = new ConcurrentHashMap<UUID, Long>();

    private Feedback() {
    }

    /** True if this player may get deny feedback now (and starts the wait), false while it's waiting. */
    public static boolean deny(Player player) {
        long now = System.currentTimeMillis();
        Long last = LAST_DENY.get(player.getUniqueId());
        if (last != null && now - last < DENY_MS) {
            return false;
        }
        LAST_DENY.put(player.getUniqueId(), now);
        if (LAST_DENY.size() > 500) {
            prune(now);
        }
        return true;
    }

    private static void prune(long now) {
        Iterator<Map.Entry<UUID, Long>> it = LAST_DENY.entrySet().iterator();
        while (it.hasNext()) {
            if (now - it.next().getValue() >= DENY_MS) {
                it.remove();
            }
        }
    }
}
