package io.github.jiggy4413.prisoncore.enchants;

import io.github.jiggy4413.prisoncore.mines.MineManager;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;
import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.Particle;
import org.bukkit.Sound;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.AbstractArrow;
import org.bukkit.entity.Arrow;
import org.bukkit.entity.Entity;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Player;
import org.bukkit.entity.Projectile;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockBreakEvent;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.entity.EntityShootBowEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;
import org.bukkit.util.Vector;

/**
 * The Mythological Crate enchants (5 levels each; strengths per level in enchants.yml).
 * Agamemnon: Conquest (sword), Cleave (axe), Shieldbreaker (spear), Warlord's Mark (scythe), Volley (bow), War March (pickaxe).
 * Hercules: Lion's Roar (sword), Titan Strike (axe), Unstoppable (spear), Nemean Hide (scythe), Hydra Arrows (bow),
 * Hesperides (pickaxe).
 */
public final class MythEnchants implements Listener {

    private final Enchants enchants;
    private final MineManager mines;
    /** Conquest: who each player is hitting, how many hits in a row, and when the last one landed. */
    private final Map<UUID, Streak> streaks = new HashMap<UUID, Streak>();
    /** Warlord's Mark: marked players, until when, and the bonus damage % the mark gives. */
    private final Map<UUID, double[]> marks = new HashMap<UUID, double[]>();

    private static final class Streak {
        UUID target;
        int hits;
        long last;
    }

    public MythEnchants(Enchants enchants, MineManager mines) {
        this.enchants = enchants;
        this.mines = mines;
    }

    // ================================================================== helpers

    private ConfigurationSection settings(String name) {
        ConfigurationSection s = enchants.config().getConfigurationSection("enchant-settings." + name);
        return s != null ? s : new org.bukkit.configuration.MemoryConfiguration();
    }

    private double strength(Enchants.Category c, String id, int level) {
        Enchants.Def d = enchants.def(c, id);
        return d == null ? 0 : d.effect(level);
    }

    private double sword(String id, int level) {
        return strength(Enchants.Category.SWORD, id, level);
    }

    private int held(Player p, String id) {
        return enchants.heldLevel(p, Enchants.Category.SWORD, id);
    }

    /** a per-level number from a settings list (level 1 = first entry), or the fallback */
    private double perLevel(String name, String key, int level, double fallback) {
        List<Double> l = settings(name).getDoubleList(key);
        if (l == null || l.isEmpty() || level <= 0) {
            return fallback;
        }
        return l.get(Math.min(level, l.size()) - 1);
    }

    private static boolean roll(double percent) {
        return percent > 0 && ThreadLocalRandom.current().nextDouble() * 100 < percent;
    }

    private static boolean melee(EntityDamageEvent.DamageCause c) {
        return c == EntityDamageEvent.DamageCause.ENTITY_ATTACK || c == EntityDamageEvent.DamageCause.ENTITY_SWEEP_ATTACK;
    }

    private static void effect(LivingEntity t, PotionEffectType type, double seconds, int amp) {
        t.addPotionEffect(new PotionEffect(type, (int) Math.round(seconds * 20), amp, false, true, true), true);
    }

    private static Player playerAttacker(Entity damager) {
        if (damager instanceof Player) {
            return (Player) damager;
        }
        if (damager instanceof Projectile && ((Projectile) damager).getShooter() instanceof Player) {
            return (Player) ((Projectile) damager).getShooter();
        }
        return null;
    }

    /** the bonus damage % on a marked player, or 0 */
    private double markBonus(Entity e) {
        double[] m = marks.get(e.getUniqueId());
        return m != null && m[0] > System.currentTimeMillis() ? m[1] : 0;
    }

    private org.bukkit.NamespacedKey arrowKey(String name) {
        return new org.bukkit.NamespacedKey(enchants.plugin(), "arrow_" + name.replace('-', '_'));
    }

    // ================================================================== damage changes (before the hit lands)

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onDamage(EntityDamageByEntityEvent event) {
        if (!(event.getEntity() instanceof LivingEntity)) {
            return;
        }
        LivingEntity target = (LivingEntity) event.getEntity();
        Player attacker = playerAttacker(event.getDamager());

        // Warlord's Mark: marked players take more damage from every player
        double bonus = markBonus(target);
        if (attacker != null && !attacker.equals(target) && bonus > 0) {
            event.setDamage(event.getDamage() * (1 + bonus / 100.0));
        }

        // Nemean Hide: a chance to take only half the damage while holding the Hercules scythe
        if (target instanceof Player && attacker != null && !attacker.equals(target)) {
            int hide = held((Player) target, "nemean-hide");
            if (hide > 0 && roll(sword("nemean-hide", hide))) {
                event.setDamage(event.getDamage() * (1 - settings("nemean-hide").getDouble("reduce-percent", 50) / 100.0));
                target.getWorld().playSound(target.getLocation(), Sound.ENTITY_IRON_GOLEM_DAMAGE, 0.7f, 0.8f);
                target.getWorld().spawnParticle(Particle.BLOCK, target.getLocation().add(0, 1, 0), 12, 0.3, 0.4, 0.3,
                        Material.GOLD_BLOCK.createBlockData());
                enchants.actionBar((Player) target, "&6Nemean Hide!");
            }
        }

        if (!(event.getDamager() instanceof Player) || !melee(event.getCause())) {
            return;
        }
        Player p = (Player) event.getDamager();

        // Conquest: hits on the same target in a row stack up bonus damage
        int conq = held(p, "conquest");
        if (conq > 0) {
            long now = System.currentTimeMillis();
            Streak st = streaks.get(p.getUniqueId());
            long reset = (long) (settings("conquest").getDouble("reset-seconds", 3) * 1000);
            if (st == null || !target.getUniqueId().equals(st.target) || now - st.last > reset) {
                st = new Streak();
                st.target = target.getUniqueId();
                streaks.put(p.getUniqueId(), st);
            }
            int stacks = Math.min(st.hits, Math.max(1, settings("conquest").getInt("max-stacks", 3)));
            if (stacks > 0) {
                event.setDamage(event.getDamage() * (1 + sword("conquest", conq) * stacks / 100.0));
            }
            st.hits++;
            st.last = now;
        }

        // Titan Strike: a chance for double damage
        int titan = held(p, "titan-strike");
        if (titan > 0 && roll(sword("titan-strike", titan))) {
            event.setDamage(event.getDamage() * settings("titan-strike").getDouble("multiplier", 2));
            target.getWorld().playSound(target.getLocation(), Sound.ENTITY_ZOMBIE_ATTACK_IRON_DOOR, 0.8f, 0.7f);
            target.getWorld().spawnParticle(Particle.CRIT, target.getLocation().add(0, 1, 0), 25, 0.4, 0.5, 0.4, 0.3);
            enchants.actionBar(p, "&6&lTITAN STRIKE!");
        }
    }

    // ================================================================== after the hit

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onHit(EntityDamageByEntityEvent event) {
        if (!(event.getDamager() instanceof Player) || !(event.getEntity() instanceof LivingEntity) || !melee(event.getCause())) {
            return;
        }
        Player p = (Player) event.getDamager();
        LivingEntity target = (LivingEntity) event.getEntity();

        // Cleave: a chance for a shockwave that hurts every other player within 10 blocks
        int cleave = held(p, "cleave");
        if (cleave > 0 && roll(sword("cleave", cleave))) {
            double radius = settings("cleave").getDouble("radius", 10);
            double dmg = event.getFinalDamage() * perLevel("cleave", "damage-percent", cleave, 30) / 100.0;
            shockwave(target.getLocation(), radius);
            for (Entity e : target.getNearbyEntities(radius, radius, radius)) {
                if (!(e instanceof Player) || e.equals(p) || e.equals(target) || ((Player) e).isDead()
                        || e.getLocation().distanceSquared(target.getLocation()) > radius * radius) {
                    continue;
                }
                ((Player) e).damage(dmg, org.bukkit.damage.DamageSource.builder(org.bukkit.damage.DamageType.MAGIC)
                        .withCausingEntity(p).withDirectEntity(p).build());
            }
            enchants.actionBar(p, "&6&lCLEAVE!");
        }

        // Shieldbreaker: a chance to knock the target's shield out of use
        int sb = held(p, "shieldbreaker");
        if (sb > 0 && target instanceof Player && roll(sword("shieldbreaker", sb))) {
            Player t = (Player) target;
            int ticks = (int) Math.round(settings("shieldbreaker").getDouble("seconds", 5) * 20);
            t.setCooldown(Material.SHIELD, ticks);
            if (t.isBlocking()) {
                t.clearActiveItem();
            }
            t.getWorld().playSound(t.getLocation(), Sound.ITEM_SHIELD_BREAK, 1f, 0.8f);
            enchants.actionBar(t, "&cYour shield was broken!");
        }

        // Warlord's Mark: a chance to mark the target (glowing, takes more damage from everyone)
        int mark = held(p, "warlords-mark");
        if (mark > 0 && roll(sword("warlords-mark", mark))) {
            double secs = settings("warlords-mark").getDouble("seconds", 5);
            marks.put(target.getUniqueId(), new double[] {System.currentTimeMillis() + secs * 1000,
                    perLevel("warlords-mark", "bonus-damage-percent", mark, 15)});
            effect(target, PotionEffectType.GLOWING, secs, 0);
            target.getWorld().playSound(target.getLocation(), Sound.ITEM_GOAT_HORN_SOUND_0, 0.6f, 1.0f);
            if (target instanceof Player) {
                enchants.actionBar((Player) target, "&4You've been marked!");
            }
        }

        // Lion's Roar: a chance to slow and weaken every enemy close by
        int roar = held(p, "lions-roar");
        if (roar > 0 && roll(sword("lions-roar", roar))) {
            double r = settings("lions-roar").getDouble("radius", 4);
            double secs = settings("lions-roar").getDouble("seconds", 2);
            target.getWorld().playSound(p.getLocation(), Sound.ENTITY_RAVAGER_ROAR, 1f, 1.1f);
            p.getWorld().spawnParticle(Particle.SONIC_BOOM, p.getLocation().add(0, 1, 0), 1);
            effect(target, PotionEffectType.SLOWNESS, secs, 0);
            effect(target, PotionEffectType.WEAKNESS, secs, 0);
            for (Entity e : p.getNearbyEntities(r, r, r)) {
                if (e instanceof Player && !e.equals(p) && !e.equals(target)) {
                    effect((Player) e, PotionEffectType.SLOWNESS, secs, 0);
                    effect((Player) e, PotionEffectType.WEAKNESS, secs, 0);
                }
            }
        }
    }

    /** a ring of dust spreading out along the ground (Cleave) */
    private void shockwave(final Location at, final double radius) {
        at.getWorld().playSound(at, Sound.ENTITY_GENERIC_EXPLODE, 0.6f, 1.4f);
        new org.bukkit.scheduler.BukkitRunnable() {
            double r = 1;
            @Override
            public void run() {
                if (r > radius) {
                    cancel();
                    return;
                }
                int n = (int) (r * 6);
                for (int i = 0; i < n; i++) {
                    double a = 2 * Math.PI * i / n;
                    at.getWorld().spawnParticle(Particle.BLOCK, at.clone().add(Math.cos(a) * r, 0.1, Math.sin(a) * r), 1,
                            0, 0, 0, Material.DIRT.createBlockData());
                }
                r += 2;
            }
        }.runTaskTimer(enchants.plugin(), 0L, 1L);
    }

    // ================================================================== Unstoppable: less knockback while holding the spear

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onKnockback(EntityDamageByEntityEvent event) {
        if (!(event.getEntity() instanceof Player)) {
            return;
        }
        final Player p = (Player) event.getEntity();
        int un = held(p, "unstoppable");
        if (un <= 0) {
            return;
        }
        final double keep = Math.max(0, 1 - sword("unstoppable", un) / 100.0);
        // the knockback is applied with the hit; scale the sideways push down on the next tick
        Bukkit.getScheduler().runTask(enchants.plugin(), new Runnable() {
            @Override
            public void run() {
                if (p.isOnline() && !p.isDead()) {
                    Vector v = p.getVelocity();
                    p.setVelocity(new Vector(v.getX() * keep, v.getY() > 0 ? v.getY() * (0.5 + keep / 2) : v.getY(), v.getZ() * keep));
                }
            }
        });
    }

    // ================================================================== bows: Volley, Hydra Arrows

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onShoot(EntityShootBowEvent event) {
        if (!(event.getEntity() instanceof Player) || !(event.getProjectile() instanceof Projectile) || event.getBow() == null) {
            return;
        }
        Player p = (Player) event.getEntity();
        ItemStack bow = event.getBow();
        Enchants.Def hydra = enchants.def(Enchants.Category.SWORD, "hydra-arrows");
        int hl = hydra == null ? 0 : enchants.level(bow, hydra);
        if (hl > 0) {
            event.getProjectile().getPersistentDataContainer().set(arrowKey("hydra-arrows"), PersistentDataType.INTEGER, hl);
        }
        Enchants.Def volley = enchants.def(Enchants.Category.SWORD, "volley");
        int vl = volley == null ? 0 : enchants.level(bow, volley);
        if (vl > 0 && event.getProjectile() instanceof Arrow
                && !event.getProjectile().getPersistentDataContainer().has(arrowKey("volley"), PersistentDataType.BYTE)
                && roll(sword("volley", vl))) {
            Arrow main = (Arrow) event.getProjectile();
            double spread = Math.toRadians(settings("volley").getDouble("spread-degrees", 8));
            for (double a : new double[] {-spread, spread}) {
                Vector v = main.getVelocity().clone().rotateAroundY(a);
                Arrow extra = p.getWorld().spawnArrow(main.getLocation(), v, (float) v.length(), 0f);
                extra.setShooter(p);
                extra.setVelocity(v);
                extra.setCritical(main.isCritical());
                extra.setDamage(main.getDamage());
                extra.setPickupStatus(AbstractArrow.PickupStatus.DISALLOWED);
                extra.getPersistentDataContainer().set(arrowKey("volley"), PersistentDataType.BYTE, (byte) 1);
                if (hl > 0) {
                    extra.getPersistentDataContainer().set(arrowKey("hydra-arrows"), PersistentDataType.INTEGER, hl);
                }
            }
            p.getWorld().playSound(p.getLocation(), Sound.ENTITY_ARROW_SHOOT, 1f, 0.7f);
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onArrowHit(EntityDamageByEntityEvent event) {
        if (!(event.getDamager() instanceof Projectile) || !(event.getEntity() instanceof LivingEntity)) {
            return;
        }
        Integer hl = event.getDamager().getPersistentDataContainer().get(arrowKey("hydra-arrows"), PersistentDataType.INTEGER);
        if (hl != null && roll(sword("hydra-arrows", hl))) {
            LivingEntity t = (LivingEntity) event.getEntity();
            effect(t, PotionEffectType.POISON, settings("hydra-arrows").getDouble("seconds", 3), 0);
            t.getWorld().spawnParticle(Particle.ITEM_SLIME, t.getLocation().add(0, 1, 0), 12, 0.3, 0.4, 0.3);
            if (t instanceof Player) {
                enchants.actionBar((Player) t, "&2Hydra venom!");
            }
        }
    }

    // ================================================================== pickaxes: War March, Hesperides

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onMine(BlockBreakEvent event) {
        Player p = event.getPlayer();
        if (p.getGameMode() == GameMode.CREATIVE || mines.mineAt(event.getBlock()) == null) {
            return;   // only in mines, like the other pickaxe enchants
        }
        int march = enchants.heldLevel(p, Enchants.Category.PICKAXE, "war-march");
        if (march > 0 && roll(strength(Enchants.Category.PICKAXE, "war-march", march))) {
            double secs = settings("war-march").getDouble("seconds", 6);
            int amp = Math.max(1, settings("war-march").getInt("level", 2)) - 1;
            p.addPotionEffect(new PotionEffect(PotionEffectType.SPEED, (int) (secs * 20), amp, false, true, true), true);
            p.addPotionEffect(new PotionEffect(PotionEffectType.HASTE, (int) (secs * 20), amp, false, true, true), true);
            p.playSound(p.getLocation(), Sound.EVENT_RAID_HORN, 0.5f, 1.4f);
            enchants.priorityActionBar(p, "&6&lWar March! &fSpeed and Haste for " + (int) secs + "s");
        }
        int hesp = enchants.heldLevel(p, Enchants.Category.PICKAXE, "hesperides");
        if (hesp > 0 && roll(strength(Enchants.Category.PICKAXE, "hesperides", hesp))) {
            boolean ench = roll(settings("hesperides").getDouble("enchanted-chance", 10));
            ItemStack apple = new ItemStack(ench ? Material.ENCHANTED_GOLDEN_APPLE : Material.GOLDEN_APPLE);
            Map<Integer, ItemStack> left = p.getInventory().addItem(apple);
            for (ItemStack it : left.values()) {
                p.getWorld().dropItemNaturally(p.getLocation(), it);
            }
            p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_LEVELUP, 0.6f, 1.6f);
            enchants.priorityActionBar(p, ench ? "&6&lHesperides! &dAn enchanted golden apple!" : "&6&lHesperides! &eA golden apple!");
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        streaks.remove(event.getPlayer().getUniqueId());
        marks.remove(event.getPlayer().getUniqueId());
    }
}
