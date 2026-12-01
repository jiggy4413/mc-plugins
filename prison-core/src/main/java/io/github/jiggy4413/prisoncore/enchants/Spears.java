package io.github.jiggy4413.prisoncore.enchants;

import io.github.jiggy4413.prisoncore.util.Text;
import io.github.jiggy4413.prisoncore.util.YamlFile;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import org.bukkit.Bukkit;
import org.bukkit.Difficulty;
import org.bukkit.GameMode;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Sound;
import org.bukkit.Tag;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeModifier;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.inventory.PrepareSmithingEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.inventory.EquipmentSlotGroup;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.RecipeChoice;
import org.bukkit.inventory.ShapedRecipe;
import org.bukkit.inventory.meta.Damageable;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;

/**
 * Spears (spears.yml) for 1.21.4, which has no vanilla spear: swords underneath (real tier damage) with a spear
 * look from the resource pack, a little extra reach and the vanilla 1.21.11 recipe (material top-right, a stick in
 * the middle, a stick bottom-left). Netherite comes from upgrading a diamond spear at a smithing table.
 * Also the Lunge enchant (enchants.yml, sword section, only-for: [SPEAR]): hitting with the spear dashes you
 * forward and costs hunger, like vanilla's.
 */
public final class Spears implements Listener {

    public static final String FILE = "spears.yml";
    /** Marks an item as a spear; the value is its tier (wooden, stone, ... netherite). */
    public static final NamespacedKey SPEAR_KEY = new NamespacedKey("prisoncore", "spear");

    private final JavaPlugin plugin;
    private final Enchants enchants;
    private FileConfiguration config;
    private final Map<String, ConfigurationSection> tiers = new LinkedHashMap<String, ConfigurationSection>();
    private final List<NamespacedKey> recipes = new ArrayList<NamespacedKey>();
    private final Map<UUID, Long> lastLunge = new HashMap<UUID, Long>();

    public Spears(JavaPlugin plugin, Enchants enchants) {
        this.plugin = plugin;
        this.enchants = enchants;
    }

    /** True for a spear made by this module (any tier). */
    public static boolean isSpear(ItemStack item) {
        return tier(item) != null;
    }

    /** The spear's tier, or null if the item isn't a spear. */
    public static String tier(ItemStack item) {
        if (item == null || item.getType() == Material.AIR || !item.hasItemMeta()) {
            return null;
        }
        return item.getItemMeta().getPersistentDataContainer().get(SPEAR_KEY, PersistentDataType.STRING);
    }

    /** Reads spears.yml and (re)registers the crafting recipes. Returns a problem message, or null. */
    public String load() {
        YamlFile f = YamlFile.load(plugin, FILE);
        if (f.problem != null) {
            plugin.getLogger().severe(FILE + " has a mistake: " + f.problem);
            if (config == null) {
                config = YamlFile.builtIn(plugin, FILE);
                readTiers();
                registerRecipes();
            }
            return FILE + " has a mistake, so spears didn't change: " + f.problem;
        }
        config = f.config;
        readTiers();
        registerRecipes();
        return null;
    }

    private void readTiers() {
        tiers.clear();
        ConfigurationSection s = config.getConfigurationSection("tiers");
        if (s == null) {
            return;
        }
        for (String id : s.getKeys(false)) {
            ConfigurationSection t = s.getConfigurationSection(id);
            if (t != null && t.getBoolean("enabled", true)) {
                tiers.put(id.toLowerCase(Locale.ROOT), t);
            }
        }
    }

    private void registerRecipes() {
        for (NamespacedKey k : recipes) {
            Bukkit.removeRecipe(k);
        }
        recipes.clear();
        if (!config.getBoolean("enabled", true)) {
            return;
        }
        for (Map.Entry<String, ConfigurationSection> e : tiers.entrySet()) {
            ConfigurationSection t = e.getValue();
            String ing = t.getString("ingredient", "");
            if (ing == null || ing.isEmpty()) {
                continue; // netherite: smithing upgrade only
            }
            RecipeChoice choice = choice(ing);
            if (choice == null) {
                plugin.getLogger().warning(FILE + ": unknown ingredient '" + ing + "' for the " + e.getKey() + " spear");
                continue;
            }
            ItemStack result = create(e.getKey());
            if (result == null) {
                continue;
            }
            NamespacedKey key = new NamespacedKey(plugin, "spear_" + e.getKey());
            ShapedRecipe r = new ShapedRecipe(key, result);
            r.shape("  M", " S ", "S  ");
            r.setIngredient('M', choice);
            r.setIngredient('S', Material.STICK);
            r.setGroup("prisoncore_spears");
            try {
                Bukkit.addRecipe(r);
                recipes.add(key);
            } catch (IllegalStateException ex) {
                plugin.getLogger().warning(FILE + ": couldn't add the " + e.getKey() + " spear recipe: " + ex.getMessage());
            }
        }
        for (Player p : Bukkit.getOnlinePlayers()) {
            p.discoverRecipes(recipes);
        }
    }

    /** "#planks" / "#stone_tool_materials" = an item tag, otherwise a material name. */
    private static RecipeChoice choice(String ing) {
        String s = ing.trim();
        if (s.startsWith("#")) {
            String name = s.substring(1).toLowerCase(Locale.ROOT);
            NamespacedKey k = name.contains(":") ? NamespacedKey.fromString(name) : NamespacedKey.minecraft(name);
            Tag<Material> tag = k == null ? null : Bukkit.getTag(Tag.REGISTRY_ITEMS, k, Material.class);
            return tag == null ? null : new RecipeChoice.MaterialChoice(tag);
        }
        Material m = Material.matchMaterial(s);
        return m == null || !m.isItem() ? null : new RecipeChoice.MaterialChoice(m);
    }

    /** A new spear of a tier, or null if there's no such tier. */
    public ItemStack create(String tierId) {
        ConfigurationSection t = tiers.get(tierId.toLowerCase(Locale.ROOT));
        if (t == null) {
            return null;
        }
        Material base = Material.matchMaterial(t.getString("base", "IRON_SWORD"));
        if (base == null || !base.isItem()) {
            plugin.getLogger().warning(FILE + ": unknown base '" + t.getString("base") + "' for the " + tierId + " spear");
            return null;
        }
        ItemStack it = new ItemStack(base);
        ItemMeta meta = it.getItemMeta();
        apply(meta, tierId.toLowerCase(Locale.ROOT), t, true);
        it.setItemMeta(meta);
        return it;
    }

    /** Puts a tier's look and stats on an item (also used to turn an upgraded diamond spear into netherite). */
    private void apply(ItemMeta meta, String tierId, ConfigurationSection t, boolean fresh) {
        meta.getPersistentDataContainer().set(SPEAR_KEY, PersistentDataType.STRING, tierId);
        meta.setItemName(Text.color(t.getString("name", "Spear")));
        NamespacedKey model = NamespacedKey.fromString(t.getString("item-model", "minecraft:trident").toLowerCase(Locale.ROOT));
        if (model != null) {
            meta.setItemModel(model);
        }
        // giving an item any attribute replaces all of its normal ones, so damage and speed are set too
        meta.removeAttributeModifier(Attribute.ATTACK_DAMAGE);
        meta.removeAttributeModifier(Attribute.ATTACK_SPEED);
        meta.removeAttributeModifier(Attribute.ENTITY_INTERACTION_RANGE);
        meta.addAttributeModifier(Attribute.ATTACK_DAMAGE, new AttributeModifier(new NamespacedKey("prisoncore", "damage"),
                t.getDouble("damage", 6) - 1, AttributeModifier.Operation.ADD_NUMBER, EquipmentSlotGroup.MAINHAND));
        meta.addAttributeModifier(Attribute.ATTACK_SPEED, new AttributeModifier(new NamespacedKey("prisoncore", "speed"),
                t.getDouble("speed", 1.4) - 4, AttributeModifier.Operation.ADD_NUMBER, EquipmentSlotGroup.MAINHAND));
        double reach = config.getDouble("reach-bonus", 0.5);
        if (reach != 0) {
            meta.addAttributeModifier(Attribute.ENTITY_INTERACTION_RANGE, new AttributeModifier(new NamespacedKey("prisoncore", "reach"),
                    reach, AttributeModifier.Operation.ADD_NUMBER, EquipmentSlotGroup.MAINHAND));
        }
        if (meta instanceof Damageable) {
            Damageable d = (Damageable) meta;
            int dur = t.getInt("durability", 0);
            if (dur > 0) {
                d.setMaxDamage(dur);
                if (d.hasDamage() && d.getDamage() >= dur) {
                    d.setDamage(dur - 1);
                }
            } else if (!fresh && d.hasMaxDamage()) {
                d.setMaxDamage(null);
            }
        }
    }

    public java.util.Set<String> tierIds() {
        return tiers.keySet();
    }

    // ------------------------------------------------------------------ crafting

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        if (!recipes.isEmpty()) {
            event.getPlayer().discoverRecipes(recipes);
        }
    }

    /** Diamond spear + netherite ingot = netherite spear (keeps enchants, name and damage). */
    @EventHandler(priority = EventPriority.HIGH)
    public void onSmith(PrepareSmithingEvent event) {
        ItemStack base = event.getInventory().getInputEquipment();
        String from = tier(base);
        if (from == null) {
            return;
        }
        ItemStack result = event.getResult();
        String to = config.getString("tiers." + from + ".upgrades-to", "");
        ConfigurationSection t = to == null || to.isEmpty() ? null : tiers.get(to.toLowerCase(Locale.ROOT));
        if (result == null || result.getType() == Material.AIR || t == null) {
            event.setResult(null); // spears only upgrade to their own next tier
            return;
        }
        ItemStack out = result.clone();
        ItemMeta meta = out.getItemMeta();
        apply(meta, to.toLowerCase(Locale.ROOT), t, false);
        out.setItemMeta(meta);
        event.setResult(out);
    }

    // ------------------------------------------------------------------ Lunge

    /** Lunge: a hit with the spear dashes you forward in the direction you're looking, for some hunger. */
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onHit(EntityDamageByEntityEvent event) {
        if (!(event.getDamager() instanceof Player) || event.getCause() != EntityDamageEvent.DamageCause.ENTITY_ATTACK) {
            return;
        }
        Player p = (Player) event.getDamager();
        ItemStack hand = p.getInventory().getItemInMainHand();
        if (!isSpear(hand)) {
            return;
        }
        int lvl = enchants.heldLevel(p, Enchants.Category.SWORD, "lunge");
        if (lvl <= 0) {
            return;
        }
        if (p.isInsideVehicle() || p.isGliding() || p.isInWater() || p.isSwimming()) {
            return;
        }
        FileConfiguration c = enchants.config();
        boolean hungry = (p.getGameMode() == GameMode.SURVIVAL || p.getGameMode() == GameMode.ADVENTURE)
                && p.getWorld().getDifficulty() != Difficulty.PEACEFUL;
        if (hungry && p.getFoodLevel() < c.getInt("enchant-settings.lunge.min-food", 6)) {
            return;
        }
        long now = System.currentTimeMillis();
        Long last = lastLunge.get(p.getUniqueId());
        if (last != null && now - last < (long) (c.getDouble("enchant-settings.lunge.cooldown-seconds", 0.5) * 1000)) {
            return;
        }
        Enchants.Def d = enchants.def(Enchants.Category.SWORD, "lunge");
        double speed = d == null ? 0.458 * lvl : d.effect(lvl);
        Vector dir = p.getLocation().getDirection().setY(0);
        if (dir.lengthSquared() < 1.0E-6 || speed <= 0) {
            return;
        }
        lastLunge.put(p.getUniqueId(), now);
        dir.normalize().multiply(speed);
        final Vector push = dir;
        final Player who = p;
        // next tick, so the hit's own knockback/velocity handling doesn't overwrite the dash
        Bukkit.getScheduler().runTask(plugin, new Runnable() {
            @Override
            public void run() {
                if (!who.isOnline()) {
                    return;
                }
                Vector v = who.getVelocity();
                who.setVelocity(new Vector(v.getX() + push.getX(), v.getY(), v.getZ() + push.getZ()));
            }
        });
        p.getWorld().playSound(p.getLocation(), Sound.ITEM_TRIDENT_RIPTIDE_1, 0.5f, 1.4f);
        if (hungry) {
            int cost = (int) Math.round(c.getDouble("enchant-settings.lunge.hunger-per-level", 1) * lvl);
            float sat = p.getSaturation();
            if (sat >= cost) {
                p.setSaturation(sat - cost);
            } else {
                p.setSaturation(0);
                p.setFoodLevel(Math.max(0, p.getFoodLevel() - (int) Math.ceil(cost - sat)));
            }
        }
    }
}
