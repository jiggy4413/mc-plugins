package io.github.jiggy4413.prisoncore.world;

import com.destroystokyo.paper.event.block.AnvilDamagedEvent;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;

/** Anvils never get damaged from use (owner's request, Dec 2026): no chipped / damaged / broken steps. */
public final class UnbreakableAnvils implements Listener {

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onDamage(AnvilDamagedEvent e) {
        e.setCancelled(true);
    }
}
