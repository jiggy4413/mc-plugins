package io.github.jiggy4413.prisoncore.util;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.BiConsumer;
import org.bukkit.Material;
import org.bukkit.entity.Player;

/**
 * Blocks a player breaks WITHOUT a BlockBreakEvent (Explosive, Creeping Vines set them to air directly). Features
 * that count mined blocks (mining quests) listen here as well as to BlockBreakEvent.
 */
public final class MinedBlocks {

    private static final List<BiConsumer<Player, Material>> LISTENERS = new CopyOnWriteArrayList<BiConsumer<Player, Material>>();

    private MinedBlocks() {
    }

    public static void listen(BiConsumer<Player, Material> l) {
        LISTENERS.add(l);
    }

    public static void clear() {
        LISTENERS.clear();
    }

    public static void extra(Player p, Material m) {
        for (BiConsumer<Player, Material> l : LISTENERS) {
            l.accept(p, m);
        }
    }
}
