package io.github.jiggy4413.prisoncore.enchants;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;
import org.bukkit.scoreboard.Objective;

/**
 * A cooldown on vanilla Lunge (1.21.11 spears), like an ender pearl's.
 *
 * Lunge is handled by vanilla itself, so a plugin can't stop the dash directly. Instead PrisonCore writes a tiny data
 * pack (world/datapacks/prisoncore-lunge) that replaces minecraft:lunge with the vanilla one plus:
 *  - a requirement: the player's "prisoncore_lunge" score must be 0 (no cooldown running),
 *  - an extra effect: start the cooldown (set the score to the cooldown in ticks),
 *  - a tick function counting every player's score back down to 0.
 * This class keeps that pack's cooldown in step with enchants.yml (enchant-settings.lunge.cooldown-seconds) and shows
 * the cooldown on the player's spears like an ender pearl's.
 */
public final class LungeCooldown implements org.bukkit.event.Listener {

    static final String OBJECTIVE = "prisoncore_lunge";
    private static final String PACK = "prisoncore-lunge";
    private static final String[] SPEARS = {"WOODEN_SPEAR", "STONE_SPEAR", "COPPER_SPEAR", "IRON_SPEAR",
            "GOLDEN_SPEAR", "DIAMOND_SPEAR", "NETHERITE_SPEAR"};

    private final JavaPlugin plugin;
    private final Enchants enchants;
    private final Map<UUID, Integer> last = new HashMap<UUID, Integer>();
    private final Map<UUID, Long> lastMessage = new HashMap<UUID, Long>();
    private BukkitTask task;

    public LungeCooldown(JavaPlugin plugin, Enchants enchants) {
        this.plugin = plugin;
        this.enchants = enchants;
    }

    private int ticks() {
        return (int) Math.max(0, Math.round(enchants.config().getDouble("enchant-settings.lunge.cooldown-seconds", 10) * 20));
    }

    /** Writes/updates the data pack. Returns a note for staff when a restart is needed, or null. */
    public String install() {
        if (Material.matchMaterial("IRON_SPEAR") == null) {
            return null; // no vanilla spears on this server version
        }
        World main = Bukkit.getWorlds().isEmpty() ? null : Bukkit.getWorlds().get(0);
        if (main == null) {
            return null;
        }
        File root = new File(new File(main.getWorldFolder(), "datapacks"), PACK);
        int t = ticks();
        Map<String, String> files = new HashMap<String, String>();
        files.put("pack.mcmeta", "{\n  \"pack\": {\n    \"description\": \"PrisonCore: Lunge cooldown (made by PrisonCore, edited from enchants.yml)\",\n"
                + "    \"min_format\": 94,\n    \"max_format\": 94\n  }\n}\n");
        files.put("data/minecraft/tags/function/load.json", "{\n  \"values\": [\"prisoncore:lunge_load\"]\n}\n");
        files.put("data/minecraft/tags/function/tick.json", "{\n  \"values\": [\"prisoncore:lunge_tick\"]\n}\n");
        files.put("data/prisoncore/function/lunge_load.mcfunction", "scoreboard objectives add " + OBJECTIVE + " dummy\n");
        files.put("data/prisoncore/function/lunge_tick.mcfunction",
                "scoreboard players add @a " + OBJECTIVE + " 0\n"
                        + "scoreboard players remove @a[scores={" + OBJECTIVE + "=1..}] " + OBJECTIVE + " 1\n");
        files.put("data/prisoncore/function/lunge_used.mcfunction",
                "scoreboard players set @s " + OBJECTIVE + " " + t + "\n");
        files.put("data/minecraft/enchantment/lunge.json", lungeJson(t > 0));
        boolean changed = false;
        try {
            for (Map.Entry<String, String> e : files.entrySet()) {
                File f = new File(root, e.getKey());
                String now = f.isFile() ? new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8) : null;
                if (!e.getValue().equals(now)) {
                    f.getParentFile().mkdirs();
                    Files.write(f.toPath(), e.getValue().getBytes(StandardCharsets.UTF_8));
                    changed = true;
                }
            }
        } catch (IOException ex) {
            return "Couldn't write the Lunge cooldown data pack: " + ex.getMessage();
        }
        if (changed) {
            return "Lunge cooldown set to " + (t / 20.0) + "s in world/datapacks/" + PACK
                    + ". Restart the server for it to take effect (enchantments only load at startup).";
        }
        return null;
    }

    /** Vanilla 1.21.11 Lunge, plus the cooldown requirement and the "start cooldown" effect. */
    private static String lungeJson(boolean cooldown) {
        String scoreTerm = cooldown ? ",\n            {\n              \"condition\": \"minecraft:entity_scores\",\n"
                + "              \"entity\": \"this\",\n              \"scores\": { \"" + OBJECTIVE + "\": { \"max\": 0 } }\n            }" : "";
        String runFn = cooldown ? ",\n            {\n              \"type\": \"minecraft:run_function\",\n"
                + "              \"function\": \"prisoncore:lunge_used\"\n            }" : "";
        return "{\n"
                + "  \"anvil_cost\": 2,\n"
                + "  \"description\": { \"translate\": \"enchantment.minecraft.lunge\" },\n"
                + "  \"effects\": {\n"
                + "    \"minecraft:post_piercing_attack\": [\n"
                + "      {\n"
                + "        \"effect\": {\n"
                + "          \"type\": \"minecraft:all_of\",\n"
                + "          \"effects\": [\n"
                + "            { \"type\": \"minecraft:change_item_damage\", \"amount\": 1.0 },\n"
                + "            { \"type\": \"minecraft:apply_exhaustion\", \"amount\": { \"type\": \"minecraft:linear\", \"base\": 4.0, \"per_level_above_first\": 4.0 } },\n"
                + "            {\n"
                + "              \"type\": \"minecraft:apply_impulse\",\n"
                + "              \"coordinate_scale\": [1.0, 0.0, 1.0],\n"
                + "              \"direction\": [0.0, 0.0, 1.0],\n"
                + "              \"magnitude\": { \"type\": \"minecraft:linear\", \"base\": 0.458, \"per_level_above_first\": 0.458 }\n"
                + "            },\n"
                + "            {\n"
                + "              \"type\": \"minecraft:play_sound\",\n"
                + "              \"pitch\": 1.0,\n"
                + "              \"sound\": [\"minecraft:item.spear.lunge_1\", \"minecraft:item.spear.lunge_2\", \"minecraft:item.spear.lunge_3\"],\n"
                + "              \"volume\": 1.0\n"
                + "            }" + runFn + "\n"
                + "          ]\n"
                + "        },\n"
                + "        \"requirements\": {\n"
                + "          \"condition\": \"minecraft:all_of\",\n"
                + "          \"terms\": [\n"
                + "            { \"condition\": \"minecraft:inverted\", \"term\": { \"condition\": \"minecraft:entity_properties\", \"entity\": \"this\", \"predicate\": { \"vehicle\": {} } } },\n"
                + "            { \"condition\": \"minecraft:entity_properties\", \"entity\": \"this\", \"predicate\": { \"flags\": { \"is_fall_flying\": false } } },\n"
                + "            { \"condition\": \"minecraft:entity_properties\", \"entity\": \"this\", \"predicate\": { \"flags\": { \"is_in_water\": false } } }"
                + scoreTerm + "\n"
                + "          ]\n"
                + "        }\n"
                + "      }\n"
                + "    ]\n"
                + "  },\n"
                + "  \"max_cost\": { \"base\": 25, \"per_level_above_first\": 8 },\n"
                + "  \"max_level\": 3,\n"
                + "  \"min_cost\": { \"base\": 5, \"per_level_above_first\": 8 },\n"
                + "  \"slots\": [\"hand\"],\n"
                + "  \"supported_items\": \"#minecraft:enchantable/lunge\",\n"
                + "  \"weight\": 5\n"
                + "}\n";
    }

    /** Shows the cooldown on the player's spears (like an ender pearl) the moment a Lunge starts it. */
    public void start() {
        stop();
        final List<Material> spears = new ArrayList<Material>();
        for (String s : SPEARS) {
            Material m = Material.matchMaterial(s);
            if (m != null) {
                spears.add(m);
            }
        }
        if (spears.isEmpty()) {
            return;
        }
        task = Bukkit.getScheduler().runTaskTimer(plugin, new Runnable() {
            @Override
            public void run() {
                if (!enchants.config().getBoolean("enchant-settings.lunge.show-cooldown", true)) {
                    return;
                }
                Objective o = Bukkit.getScoreboardManager().getMainScoreboard().getObjective(OBJECTIVE);
                if (o == null) {
                    return;
                }
                for (Player p : Bukkit.getOnlinePlayers()) {
                    int now = o.getScore(p.getName()).isScoreSet() ? o.getScore(p.getName()).getScore() : 0;
                    Integer before = last.put(p.getUniqueId(), now);
                    if (now > 0 && (before == null || now > before)) {     // a Lunge just started the cooldown
                        for (Material m : spears) {
                            p.setCooldown(m, now);
                        }
                    }
                }
            }
        }, 1L, 1L);
    }

    /** A jab while Lunge is cooling down: tell the player how long is left (like an ender pearl message). */
    @org.bukkit.event.EventHandler(ignoreCancelled = true)
    public void onSwing(org.bukkit.event.player.PlayerAnimationEvent event) {
        if (event.getAnimationType() != org.bukkit.event.player.PlayerAnimationType.ARM_SWING) {
            return;
        }
        Player p = event.getPlayer();
        org.bukkit.inventory.ItemStack hand = p.getInventory().getItemInMainHand();
        if (!hand.getType().name().endsWith("_SPEAR")) {
            return;
        }
        org.bukkit.enchantments.Enchantment lunge =
                org.bukkit.Registry.ENCHANTMENT.get(org.bukkit.NamespacedKey.minecraft("lunge"));
        if (lunge == null || hand.getEnchantmentLevel(lunge) <= 0) {
            return;
        }
        Objective o = Bukkit.getScoreboardManager().getMainScoreboard().getObjective(OBJECTIVE);
        if (o == null || !o.getScore(p.getName()).isScoreSet()) {
            return;
        }
        int left = o.getScore(p.getName()).getScore();
        if (left <= 0 || left > ticks() - 5) {
            return;   // no cooldown, or this is the swing of the jab that just lunged (it arrives right after the hit)
        }
        String msg = enchants.config().getString("enchant-settings.lunge.cooldown-message",
                "&cYou must wait {time} seconds before using Lunge again.");
        if (msg == null || msg.isEmpty() || msg.equalsIgnoreCase("none")) {
            return;
        }
        long now = System.currentTimeMillis();
        Long before = lastMessage.get(p.getUniqueId());
        if (before != null && now - before < 1000) {
            return;                                       // at most one message a second while spam-clicking
        }
        lastMessage.put(p.getUniqueId(), now);
        String time = String.valueOf((left + 19) / 20);  // whole seconds, rounded up
        p.sendMessage(io.github.jiggy4413.prisoncore.util.Text.color(p, msg.replace("{time}", time)));
    }

    public void stop() {
        if (task != null) {
            task.cancel();
            task = null;
        }
        last.clear();
        lastMessage.clear();
    }
}
