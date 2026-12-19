package io.github.jiggy4413.prisoncore.util;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Fake (client-side) entities riding on a player: the back bling and the crew name tag. Minecraft's "set
 * passengers" packet always sends the FULL list of riders, so every feature that seats something on a player
 * sends the list from here, or it would knock the other feature's rider off.
 */
public final class ClientPassengers {

    private static final Map<UUID, LinkedHashMap<String, Integer>> RIDERS = new HashMap<UUID, LinkedHashMap<String, Integer>>();

    private ClientPassengers() {
    }

    public static synchronized void put(UUID wearer, String key, int entityId) {
        LinkedHashMap<String, Integer> m = RIDERS.get(wearer);
        if (m == null) {
            m = new LinkedHashMap<String, Integer>();
            RIDERS.put(wearer, m);
        }
        m.put(key, entityId);
    }

    public static synchronized void remove(UUID wearer, String key) {
        LinkedHashMap<String, Integer> m = RIDERS.get(wearer);
        if (m != null) {
            m.remove(key);
            if (m.isEmpty()) {
                RIDERS.remove(wearer);
            }
        }
    }

    public static synchronized void clear(UUID wearer) {
        RIDERS.remove(wearer);
    }

    /** Every fake rider on this player (ids a viewer doesn't know are ignored by the game). */
    public static synchronized int[] ids(UUID wearer) {
        LinkedHashMap<String, Integer> m = RIDERS.get(wearer);
        if (m == null) {
            return new int[0];
        }
        int[] out = new int[m.size()];
        int i = 0;
        for (Integer id : m.values()) {
            out[i++] = id;
        }
        return out;
    }
}
