package io.github.jiggy4413.prisoncore.util;

import org.bukkit.Bukkit;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.MemoryConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.plugin.Plugin;

/**
 * The "Back" button on the first page of each menu (warps, ranks, store, cosmetics) that returns to the
 * server menu (/menu). Each menu can set it under "buttons.menu" (slot, material, name, lore, enabled);
 * without that section a plain arrow is used at the menu's default slot.
 */
public final class MenuBack {

    private MenuBack() {
    }

    /** The button's look, or null when it is turned off (buttons.menu.enabled: false). */
    public static ConfigurationSection section(ConfigurationSection configured, int defaultSlot) {
        if (configured != null) {
            return configured.getBoolean("enabled", true) ? configured : null;
        }
        MemoryConfiguration d = new MemoryConfiguration();
        d.set("slot", defaultSlot);
        d.set("material", "ARROW");
        d.set("name", "&7Back");
        d.set("lore", java.util.Collections.singletonList("&8Back to the server menu"));
        return d;
    }

    /** Closes the current menu and opens the server menu. */
    public static void open(Plugin plugin, final Player player) {
        player.closeInventory();
        Bukkit.getScheduler().runTask(plugin, new Runnable() {
            @Override
            public void run() {
                if (player.isOnline()) {
                    player.performCommand("menu");
                }
            }
        });
    }
}
