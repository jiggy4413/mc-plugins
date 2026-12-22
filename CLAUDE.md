# mc-plugins

Custom plugins for **Classic Prison**, a Paper 1.16.5 (Java 8) prison server.
The main plugin is **PrisonCore**: the ranks & prestiges menu, the warps menu, percentage-based
mine resets and void worlds. Every push to `main` is built by GitHub Actions and published as
the "Latest build" release. See README.md for commands and setup.

## Things to keep in mind when changing these plugins
- Branch `paper-1.21` is the Paper 1.21.4 / Java 21 port (PrisonCore 2.x), published as the "latest-1.21"
  pre-release. In Nov 2026 `main` was fast-forwarded to it (the server owner wanted the work on the default
  branch so it shows in his GitHub contributions), so `main` is now 1.21.4 too and its "Latest build" release
  has the 2.x jars. Push new work to `paper-1.21` and to `main` (they stay identical). The last 1.16.5 / Java 8
  commit is e4214a6 (PrisonCore 1.19.x).
- Paper 1.21.11 port (Dec 2026, branch `paper-1.21.11`, CI pre-release `latest-1.21.11`, PrisonCore 2.21.0+): the
  owner is moving the server to 1.21.11 for the real vanilla spear. paper-api 1.21.11 compiles clean (only
  Sound.valueOf/getPluginLoader deprecation warnings). The resource pack's pack.mcmeta spans formats 46-75
  (pack_format 46 + supported_formats [46, 97] + min_format/max_format; widened to 97 = 26.3 because newer clients
  join through ViaVersion) so one pack works on 1.21.4 through 26.3;
  checked against vanilla 1.21.11 assets (misode/mcmeta): our item textures are all under textures/item (the new
  items atlas), equipment/model formats unchanged. The live server runs 1.21.11 (Dec 2026), so new work goes on
  `paper-1.21.11`. On Dec 8 2026 the owner had `main` fast-forwarded to `paper-1.21.11` (GitHub only counts commits on
  the default branch for his contributions graph), so `main` is now 1.21.11 too: push new work to `paper-1.21.11` AND
  `main` (keep them identical). `paper-1.21` stays the frozen 1.21.4 line (last at 2.20.2).
  2.22.0 (1.21.11 only): Enchanter main page is ONE row in the owner's order: Pickaxe 19, Weapons 20, Armor 21,
  Bow 22, Spear 23, Shield 24, Fishing Rod 25. Real vanilla spears (*_SPEAR) use the sword category with their own
  page; SPEAR added to sharpness/fire-aspect/knockback/looting/unbreaking/mending, plus vanilla Lunge I-III
  (only-for [SPEAR], 10/20/40 PvP points). Checked against vanilla 1.21.11 enchantable tags.
  2.22.1 (owner's call): the Spear page sells ONLY Lunge + Unbreaking. Fishing rod enchants cost TOKENS
  (`Enchants.tokenPriced()`: pickaxe or FISHING_ROD), with their own `rod-unbreaking` / `rod-mending` entries at token
  prices (Lure 500/1000/2000, Luck of the Sea 1000/2500/5000); the shared unbreaking/mending no longer include
  FISHING_ROD. redrawLore skips vanilla defs that don't fit the item, so two entries for one vanilla enchant don't
  give two lore lines.
  2.22.2: Lunge cooldown (default 10 s, enchants.yml enchant-settings.lunge.cooldown-seconds / show-cooldown).
  Vanilla runs Lunge, so `LungeCooldown.java` writes a data pack world/datapacks/prisoncore-lunge (format 94):
  minecraft:lunge = vanilla + entity_scores requirement (prisoncore_lunge <= 0) + run_function prisoncore:lunge_used
  (sets the score to the cooldown ticks); a tick function counts scores down. Enchantments only load at startup, so a
  cooldown change needs a restart. The plugin shows an ender-pearl style cooldown on all *_SPEAR items when a score
  jumps up (setCooldown, which also pauses the right-click charge). Resource pack: custom armor glint removed
  (owner wants vanilla glint on 1.21.11).
  2.22.3: jabbing with a Lunge spear during the cooldown sends `cooldown-message` (&c, {time} = seconds left), max 1/s.
  2.22.4: the swing of the jab that started the cooldown (arrives right after the hit) no longer triggers it.
  2.23.0: per-mine token buffs (owner wants only the weak early mines buffed, not tokens as a whole):
  tokens.yml `earning.mines.<mine id>.chance-percent` (replaces the global chance there) and `.multiplier` (on the
  amount, after bonus-percent-per-mine, with random rounding). Empty by default = no change.
  2.23.1: spam-clicking a locked rank/prestige or an enchant you can't afford flooded chat + sounds. `util/Feedback.deny(p)`
  allows the deny message + sound at most once per second per player (ranks menu, Enchanter, Black Market too-poor,
  locked back blings). The click is still refused every time.
  2.23.2 (owner's call, server load): Enchanter purchases are limited to ONE per second per player (`Feedback.enchant`);
  faster clicks are ignored silently. Shift-click still buys up to 10 levels in that one purchase.
  2.23.3: ranks menu page arrows and Ranks/Prestiges tabs (each rebuilds + reopens the menu) at most one per 0.5 s
  per player (`Feedback.page`).
- Rank badges (Dec 2026): donor ranks show as small pictures instead of coloured text. Order low -> high: VIP (&b aqua),
  Elite (&d pink), Ultra (&e yellow), Kingpin (&c red). Owner's pick (final): style "square" (S1: sharp corners, light top edge, dark bottom
  edge, white 3x5 pixel letters, 7 px tall / ascent 7 = a capital letter; 9 px overlapped the row above in Tab, 8 px the row below). Art + concept sheet: `concepts/ranks/badges.py` ->
  `concepts/rank-badges.png`. In the pack they are bitmap glyphs in minecraft:default (fonts merge across packs, so
  only these chars are added): VIP U+E100, Elite U+E101, Ultra U+E102, Kingpin U+E103; staff (2.25.0): Owner U+E104
  (&6 gold), Developer U+E105 (&e yellow), Moderator U+E106 (&9 blue), Helper U+E107 (&a green). `badges set ... prefix`
  sets a PREFIX ("&f<char> ") instead of a suffix; `setup` only does the 4 donor ranks. Used as LuckPerms SUFFIXES
  (the owner's ranks are suffixes): "&f<char>" (no leading space since 2.28.5, owner) (&f so the font doesn't tint the picture). The CloudNord web console and
  copy/paste from chat apps drop these characters, so PrisonCore 2.24.0 has `/prisoncore badges test | setup [priority] |
  set <group> <badge> [priority]` (`chat/RankBadges.java`, chars must match BADGE_CHARS in build_pack.py), which runs
  `lp group <g> meta setsuffix ...` from the console with the right characters.
- Store crate keys (Dec 2026, store.yml only): Crate Keys page = Classic, Mega, Legendary, Winter (slots 19/21/23/25), each
  opens its own page keys-<crate> (back: keys) with 1 / 5 / 10+1 free (amount 11, BEST VALUE) at 20/22/24, each its own
  Tebex package (package: 0 until the owner sends the IDs). Ranks page order fixed to VIP, Elite, Ultra, Kingpin.
- Live jar swap DISABLED (2.28.2): `/prisoncore reload` used to hot-swap a newly dropped jar (update/HotSwap.java). On
  Paper 1.21.11 the old copy wasn't fully unloaded, so after several updates /pl showed PrisonCore 6 times and no
  commands/menus worked until a restart. Reload now only reloads configs and says to restart for a new jar.
- Server menu (PrisonCore 2.26.0, `menu/ServerMenu.java`, `server-menu.yml`): a NETHER_STAR in the last hotbar slot
  (item.slot 8, tagged with PDC key prisoncore:server_menu), given on join/respawn/world change, can't be dropped, moved,
  swapped or lost on death (creative clicks are left alone). Right-click (or click it in your own inventory) opens a
  3-row menu; buttons run a command AS THE PLAYER or `open: kits`. Owner's list: Mines (`prisonwarps mines`), Kits,
  Donate (`prisonstore`), Cosmetics, Vaults (`vault`, AxVaults), plus our picks Ranks and Vote. NO Enchanter button
  (owner's rule). Kits menu: built live from EssentialsX kits.yml; locked = no essentials.kits.<name>; cooldown from
  Essentials' User#getKitTimestamp (reflection, userdata file as fallback); click runs `kit <name>`. `/kits` with no
  args opens it; `/menu` (= /servermenu) opens the main menu and gives the item back.
  2.26.1: cosmetics menu got a back button (bottom left, cosmetics.yml menu.back, runs `menu`).
  2.26.2 (owner): ONE Warps button instead of Mines (the warps menu has the mines); back to 3 rows, slots 10-16:
  Warps (`prisonwarps`), Kits, Donate, Cosmetics, Vaults, Ranks (`prisonranks`), Vote. Buttons run commands with
  player.chat("/cmd"), not performCommand: performCommand skips PlayerCommandPreprocessEvent, so /warps gave
  Essentials' text list instead of our menu.
  2.27.0: "Back" to the server menu on the FIRST page of every PrisonCore menu it links to (`util/MenuBack`, runs
  `menu`): warps main page (buttons.menu, default bottom left), ranks menu (buttons.menu, default slot 48 left of close),
  store main page (buttons.menu, default bottom left; sub pages keep their own back), cosmetics (menu.back), kits (back).
  Without a buttons.menu section a plain arrow is used, so the server's own config files need no change.
  Vaults (AxVaults) and Vote (VotingPlugin) are other plugins' menus: no back button possible there.
  2.27.1: kits menu shows each kit once when kits.yml has case duplicates (the server had old VIP/Elite/Ultra/Kingpin
  next to /createkit's vip/elite/ultra/kingpin; Essentials only uses the lower-case ones). Owner got a cleaned kits.yml.
  2.27.2 (owner's rule): kits menu is an ALLOW LIST, `kits-menu.show: [starter, food, vip, elite, ultra, kingpin]`
  (shown in that order). Crate kits (fighter, legends) and any future kit stay out unless added to the list.
  2.28.0: Vaults button is `open: vaults`: PrisonCore's own vault page (AxVaults' selector can't take a Back button):
  vaults 1..max (14), owned = axvaults.vault.<n>, locked ones after; click runs `axvault {number}` (players need
  axvaults.openremote), Back to the server menu. 2.28.1: vaults-menu.permission-mode: highest (default; the server's
  AxVaults setup: axvaults.vault.10 = vaults 1-10) or exact. REVERTED by the owner (Dec 12): the Vaults button is back to
  `command: "vault"` (AxVaults' own menu, no Back button); the vaults-menu page code/config stays but is unused. Settings: server-menu.yml vaults-menu. server-configs/server-menu.yml
  is the owner's own copy (his slots/icons).
- Barred window froglight (Nov 2026): the owner uses ochre froglights as lit windows. The pack retextures
  minecraft:block/ochre_froglight_side + _top with yellow light behind 3 thin (1px) iron bars and 1 crossbar
  (his pick "B3"), drawn from scratch in `concepts/blocks/froglight_window.py` (not an edit of Mojang's texture).
  SHELVED right after (owner: maybe try again one day): commented out in build_pack.py, the concept stays.
- Mine names on the server: A-K are `amine`, `bmine` ... `kmine`; L-Z are just the letter: `l`, `m` ... `z`.
  Plus `woodmine` and `pvpmine`. Never rename them or assume `lmine`-`zmine`.
- Special item names in the server's items.yml have no dashes (easier to type in game): armor is
  `winterhelmet`, `winterchestplate`, `winterleggings`, `winterboots` (same for goldwinter/aurora/goldaurora/thornheart/goldthornheart/cupid/goldcupid/agamemnon/goldagamemnon/hercules/goldhercules/tidecaller; items.yml `set:` ties them into a set whose
  armor enchants only work as a full set), weapons are
  `frostsword`, `frostaxe`, `frostbow`, `frostscythe`, `frostpickaxe`, `frosttrident` (+ `goldfrost*`).
- `prison-core/src/main/resources/warps-menu.yml` is the server's own warps config, copied exactly
  (CRLF line endings). Keep it as is in future builds unless asked for a change.
- The `title:` and `lines:` in `prison-core/src/main/resources/scoreboard.yml` are the server's own
  scoreboard layout. Keep them exactly as they are unless asked for a change.
- Never put real keys or tokens (Tebex public token, Tebex secret key, or any other credential)
  in the repo or a build. Config files ship with them empty (`public-token: ""`); they're only
  filled in on the server.
- Commits are authored as `jiggy4413 <118291312+jiggy4413@users.noreply.github.com>`
  (set with `git config user.name` / `git config user.email` in a fresh clone), with Claude as co-author.
- The 1.21.4 resource pack is generated: `python3 resource-pack/build_pack.py` -> `resource-pack/dist/ClassicPrison-1.21.4.zip`
  (+ .sha1). Armor set items: `resource-pack/armor-sets-items.yml` (items.yml `item-model` / `equipment` fields,
  PrisonCore 2.3.0+). Follow the server's items.yml layout for new sets: a `# ---- Set Name ---- #` header,
  then helmet/chestplate/leggings/boots, each with material, item-model, equipment, set, show-attributes,
  unbreakable, name, lore (and enchants only for real set bonuses). Two-space indent under `items:`. The old `classic-prison-pack/` folder is the 1.16 pack (still the source of the frost weapon art).
- Custom armor plan for the 1.21.4 resource pack (decided Nov 2026):
  - ALL custom armor sets are NETHERITE items with their own worn texture (1.21.4 equipment assets),
    not dyed leather. Vanilla leather/chainmail must look normal again.
  - Winter Nova stays the Nova design. Valentines and Summer are NOT Nova anymore: brand-new designs:
    **Thornheart** (Valentines, final design) and **Tidecaller** (Summer), in `resource-pack/concepts/new-sets/`.
  - Crate set rotation: Winter Nova until Feb 13 -> Thornheart from Feb 14 -> Agamemnon Mar 1 to May 1
    -> Tidecaller from May 1. Cadence: a new custom set every two months, plus occasional extra-limited
    sets (1-2 weeks, like Thornheart).
  - Concept art rules: chestplate sleeves stop at the shoulder (like vanilla); always fill the bottom faces
    of legs/boots; plates should read as metal armor (no brick seams or knit patterns).
  - The Agamemnon (Warlord) black/gold set with the custom helmet is part of the plan; concepts are in
    `resource-pack/concepts/`.
  - Frost weapons keep their textures/models, converted to the 1.21.4 item model format.
- Valentines collection (decided Nov 2026): two sets, Thornheart (dark) and Cupid (light), each with a gold
  version. Per set: 4 armor + 7 tools (sword, axe, spear (melee, netherite sword), scythe, pickaxe, bow, shield)
  + 3 back blings, so 56 pieces with gold. Items in `resource-pack/valentines-items.yml` (names like `cupidspear`,
  `goldthornheartshield`), tools use `item-model: classicprison:<name>`. Set bonuses on the chestplate:
  Thornheart Thornguard I/II (10%/20% melee damage back), Cupid Absorption I/II (hearts refill 10 s after last hit).
  Gold versions: vanilla gold palette, red roses/hearts stay red, Gold Thornheart plate bright + vines darker
  (`concepts/goldify.py`). Art: `concepts/weapons/` (tools, back blings), `concepts/new-sets/cupid.py` (armor),
  full sheet `concepts/valentines-collection.png`.
  Tuned in PrisonCore 2.12.1 (owner's call): Heartsplitter works above 75% health, Lucky Charm finds 500 tokens or
  $100,000, Creeping Vines 1-3% per block and grows 3 vines x 10 blocks, Impale pins for 2 s. Bleed stays 1 damage
  (half a heart) per second. 2.12.3: Reap 2-6 hearts on a kill + 4 s Regeneration II, Soul Harvest 5-15%, and the
  Valentines scythes got attack-damage 8 / attack-speed 1.2 like the Winter scythes.
- Enchanter weapon page (PrisonCore 2.19.0): swords/axes/scythes plus bows, crossbows, TRIDENT, FISHING_ROD and SHIELD
  all use the sword category (PvP points). Vanilla added: bow Power V, Punch II, Flame, Infinity; trident Impaling V,
  Loyalty III, Riptide III, Channeling; fishing rod Lure III, Luck of the Sea III; Unbreaking/Mending on all of them
  incl. shields. `only-for` matches exactly (BOW isn't CROSSBOW). `conflicts:` blocks vanilla-incompatible combos
  (infinity/mending, riptide/loyalty/channeling). The owner's "spears" are netherite swords, so sword enchants.
  2.19.1: the main page has separate Sword / Bow (+crossbow) / Trident / Fishing Rod / Shield buttons (row 4,
  see Spears for the current slots), each opening only for its own item type (`EnchantMenu.kind()`); the owner wanted own pages.
- Fake spears removed (PrisonCore 2.20.2): 2.20.0-2.20.1 had sword-based craftable spears + a faked Lunge; the owner
  found them not good enough (look, hold, Lunge) and removed them with all their enchants. Plan: update the server to
  1.21.11+ for real vanilla spears/Lunge instead. Tridents are also out of the Enchanter (2.20.1); weapon row is now
  Bow 29, Fishing Rod 31, Shield 33.
- Custom weapon enchants (rule from the server owner): every weapon enchant has 5 levels. Regular crate
  weapons roll level I-IV at random each time they're given (items.yml `enchants: {id: {1: 40, 2: 30, 3: 20,
  4: 10}}`, like the frost weapons); gold versions always get level V.
- Soulbound (PrisonCore 2.9.0, `soulbound.yml`): Soulbound Scrolls (`/prisoncore soulbound <player> [amount]`)
  are clicked onto a weapon/tool/armor piece; that item survives the owner's next death, then loses the
  protection (one save, the server owner's choice). Pack icon `classicprison:soulbound_scroll`.
- Back blings are flat pictures (one thin plane, `flat_backbling()` in build_pack.py), not extruded items.
  New ones: drop a PNG in `resource-pack/backblings/` (file name = id) and add a cosmetics.yml entry; see the
  README there. Wings are drawn on 64x64 (tips need room), the rest on 48x48; cosmetics.yml `size` is the width
  of the whole picture, so the wings use 2.1.
- Winter Crate (expanded Nov 2026): Winter Nova + frost weapons (now also a Frost Pickaxe and Frost Trident),
  and a second set, **Aurora** (night sky: midnight navy, moon silver, northern-lights bands), with sword, axe,
  bow, scythe, pickaxe, trident (melee, netherite sword; "trident" here is only the look) and the Aurora Moon
  back bling, all with gold versions. Gold Aurora is LIGHT gold (goldify lo/hi 0.45/0.97) and keeps the aurora
  glow colours. New Winter items sit in the winter part of items.yml (not at the bottom). Art:
  `concepts/weapons/aurora.py`, `concepts/weapons/frost.py`, `concepts/new-sets/aurora.py`, sheet
  `concepts/winter-collection.png`. Frost Sword: Freeze only (3 s). Frost Scythe Armor Pierce 2/2.75/3.5/4.25/5% with a 20 s cooldown. Frost Trident: Frost Launch
  (1-5% chance, launches the target, landing = 3 hearts, dealt by PrisonCore as its own damage so it also works where fall damage is off, e.g. the PvP area; launcher gets the kill). Frost Pickaxe: Blizzard (0.1-0.3% per block, 5 s of double drops). Aurora (PrisonCore 2.12.0): set bonus Haste I/II (`aurora-haste` on the chestplate, stacks on top of a pickaxe's
  Haste); Starfall sword (2-6%, +3 hearts), Eclipse axe (3-7%, 2 s Blindness), Shooting Star bow (3-7%, 2 hearts to
  players within 3 blocks of the target), Polar Night scythe (3-7%, 3 s Weakness I), Gravity Pull trident (1-5%, pulls
  the target in), Northern Lights pickaxe (0.1-0.3% per block, 8 s where every mined block gives 1-3 tokens).
  Winter crate (SpecialCrate.crate, IN_ORDER_MULTIPAGE, all 10): Winter Nova + 6 frost tools + snowflake, gold of
  those, then Aurora armor + 6 tools + Aurora Moon, then gold Aurora. Reordered by the owner like the Valentines crate:
  tools (frost, aurora, gold frost, gold aurora), then armor, then back blings (Snowflake, Aurora Moon, Frost Wings,
  Aurora Wings, then the gold ones). Frost Wings + Aurora Wings (and gold): `backbling_wings()` in frost.py / aurora.py.
- Mythological Crate (Nov 2026, PrisonCore 2.13.0): **Agamemnon** (navy steel + gold trim, crested helmet) and
  **Hercules** (bronze cuirass, Nemean lion hood, crimson pteruges), each with a gold version. Gold Agamemnon =
  mid gold plates with DARK gold accents (`agamemnon.gold()` / `_Swap`, same brightness as Gold Hercules); Gold
  Hercules = all gold, no red (`goldify ... keep_gems=False`). Per set: 4 armor + sword, axe (double), spear
  (double, NETHERITE_SWORD), scythe (double, NETHERITE_HOE, 8 dmg / 1.2 speed), bow, pickaxe + 2 back blings
  (hopliteshield, crossedspears / nemeanlion, herculesclub, + gold*). Set bonuses on the chestplate: Agamemnon
  Strength I/II (`myth-strength`), Hercules Resistance I/II (`myth-resistance`). Weapon enchants (PrisonCore
  2.14.0, `MythEnchants.java`): Agamemnon Conquest sword (+3-7% per hit in a row, 3 stacks), Cleave axe (3-7% shockwave,
  20-40% of the hit to every player within 10 blocks), Shieldbreaker spear (8-20%, shield off 5 s), Warlord's Mark
  scythe (3-7%, glow + 10-20% more damage from everyone for 5 s), Volley bow (5-15%, 2 extra arrows), War March pickaxe
  (0.2-0.6%/block, 6 s Speed II + Haste II). Hercules Lion's Roar sword (3-7%, Slowness+Weakness to enemies within 4),
  Titan Strike axe (3-7% double damage), Unstoppable spear (20-60% less knockback, always on), Nemean Hide scythe
  (3-7% half damage when hit), Hydra Arrows bow (10-30%, Poison I 3 s), Hesperides pickaxe (0.1-0.3%/block golden
  apple, 10% enchanted). Rejected by the owner: Phalanx, Siege, Plunder, Spoils of Troy. Crate: MythologicalCrate.crate
  (all 10; tools Agamemnon, Hercules, gold Agamemnon, gold Hercules; armor same order; back blings, then gold). Hercules scythe keeps the round crescents (`double_scythe_crescent`); every other scythe uses the
  sharp drooping blade (`parts.sharp_blade`). Art: `concepts/weapons/agamemnon.py`, `hercules.py`,
  `concepts/new-sets/hercules.py`, sheet `concepts/mythological-collection.png` (`myth_all.py`).
- Chat guard (PrisonCore 2.15.0, `chat/ChatGuard.java`, `chat.yml`): replaces ChatControl, which the owner found
  too big. Bad word filter (whole words, repeats/leet/dots/spaced letters caught; replace with **** or block),
  link + server IP blocker with an allow list, /mutechat, /clearchat, light anti-spam, same checks on /msg etc.
  Colors/format stay with EssentialsX Chat; single-player mutes stay with Essentials /mute.
- Black Market (PrisonCore 2.16.0, `blackmarket/BlackMarket.java`, `blackmarket.yml`): `/warp blackmarket` NPC runs
  `prisoncore blackmarket <p>` from the console; players can also use /blackmarket or /bm (2.17.1, permission prisoncore.blackmarket.use, default true). 7 items a day from a weighted pool (same picks all day, even after
  a restart; `reroll` picks again), daily reset 00:00 America/Chicago, price per item in tokens OR money (Vault),
  per-player limit per day. Pool entries: items.yml id, soulbound-scroll, a material, or console commands + display.
  Pool groups (`groups: {scrolls: 2}`): at most 2 of the 3 Soulbound Scroll deals on one day. No crate items in
  the pool (owner's rule). Also Kit Fighter / Kit Legends (`kit <name> {player}`). Black Market sets (look only,
  no set bonus, PrisonCore 2.17.0 build): **Warden** (riot gear, visor down), **Sewer Rat** (wavy shaded fur, full
  rat head with 2x2 Minecraft-style eyes, one tail split across both legs' inner edges), **Hazmat** (full sleeves
  + gloves, panoramic respirator); every piece Protection V, helmet Respiration III + Aqua Affinity, boots Feather
  Falling IV + Depth Strider III. Weapons (netherite swords): Warden Baton, Rat Claw, Radioactive Sword with
  Sharpness V, Fire Aspect II, Looting III, Sweeping Edge III (Knockback II on the baton only). Art:
  `concepts/new-sets/blackmarket.py`, `concepts/weapons/blackmarket_weapons.py`. Prisoner set was dropped.
- The server's own cosmetics.yml (Nov 2026) is saved in `server-configs/cosmetics.yml`. Build every future
  cosmetics.yml from it WITHOUT changing its stats: rider-up -0.7, back-offset 0.32, back-height 1.32,
  sneak-drop 0.18, sizes (wings and winged hearts 2.1, aurora moons 1.3, others 1.2). New back blings get added
  to it; the bundled default cosmetics.yml uses the same values. Keep server-configs/ updated when he sends a newer copy.
  Locked back blings (PrisonCore 2.18.0, cosmetics.yml `menu.locked`): `mystery` (default, a "???" gray dye icon),
  `hide`, or `show` (real look + LOCKED); the owner wanted players curious about what's still out there.
  `server-configs/items.yml` and `server-configs/enchants.yml` are the latest server copies we handed over
  (edit those, not old attachments, when he asks for changes).
- Classic Network plan (decided Dec 17 2026): the server becomes **Classic Network** (classic game modes + a couple of
  modern ones) behind a Velocity proxy with a hub; prison is the first mode. Factions is REMOVED from prison (the owner
  doesn't see it working once players prestige); the old factions world stays as an open survival world for prison
  players (wind charge / totem farms, pearls from endermen with Looting III; no End). No plots. Factions may come back
  later as its own seasonal server; anarchy and an unbordered SMP were ruled out (disk space).
- Unbreakable anvils (PrisonCore 2.28.3, `world/UnbreakableAnvils.java`): cancels Paper's AnvilDamagedEvent, so anvils
  never get chipped/damaged/broken from use. Always on.
- Staff ladder (Dec 2026): Helper -> Moderator -> Admin (LuckPerms groups helper, moderator, admin). Badges (square
  style): Helper green, Moderator &9 blue (#4A55E8), Admin &4 dark red (#A61C1C, U+E108, PrisonCore 2.28.4). Badge
  suffix priorities rise with rank: vip 100, elite 110, ultra 120, kingpin 130, helper 200, moderator 210, admin 220.
- Badge style "hires" (Dec 18 2026, owner's pick, ALL badges): same 7 px box in game, picture drawn at 14 px
  (`badge_hires()` + font F in concepts/ranks/badges.py): half-pixel edges, bold letters with fixed rules (vertical
  strokes 3 px, horizontal 2 px, 10 px tall, 2 px gaps; W = upside-down M). Owner &6 gold, Developer lemon yellow
  #E8D20F (owner: lighter than Ultra's gold is enough). Needs GUI scale 2+ to look exact.
- Crews (PrisonCore 2.29.0, owner's design, `crew/Crews.java` + `crew/CrewTag.java`, crews.yml, data in crews-data.yml):
  /crew (menu) create/invite/accept/deny/leave/kick/disband/transfer/deposit/info/tag; leader-only invite/kick/transfer.
  Crew bank = money (Vault), deposit-only by default (bank.allow-withdraw false). NO levels (2.29.1, owner: levels let
  every crew reach L10 and get rewards): weekly rewards (Sunday 18:00 America/Chicago) go to the TOP 5 crews by bank
  balance (weekly-rewards.places 1-5, scrates givekey ...); offline members get them on join; members with
  < min-days-in-crew (3) skip. Crew menu without a crew lists every open invite (up to 7, newest first). No friendly fire between members. Crew name ABOVE the head (owner: not in TAB): fake
  TextDisplay rider via PacketEvents, not shown to the wearer, hidden when invisible/spectator; per-player /crew tag
  off, config nametag.enabled. Fake riders share `util/ClientPassengers` (back bling + crew tag: set-passengers
  sends the full list). Server menu: Crew button replaced Vote (slot 16, `crew`). Players need "crew" in PlHide.
- Cosmetics Crate (Dec 21 2026, year round, `server-configs/crates/CosmeticsCrate.crate`, all chances 10): 14 back blings,
  ids angelicwings, demonicwings, vinewings, cloudwings, phoenixwings, crystalwings, butterflywings, haloring,
  shadowcape, lightningbolt (flat) + battleaxe, explorerbackpack, treasurechest, jetpack (3D: `extruded_backbling()` in
  build_pack.py cuts the sprite into per-row boxes with a thickness per material, centred on the flat plane, max ~4
  units so they don't sink into the back). Rewards run `prisoncore cosmetic unlock {name} <id>`. Art (owner-approved
  over 3 rounds): concepts/weapons/cosmetics.py / cosmetics2.py / cosmetics3.py, sheet concepts/cosmetics-collection-final.png.
  Owner's notes: angel wings hang tall and spread a little (reference pic), phoenix wide not tall, demonic all black,
  one big lightning bolt with no border, double-sided battle axe. Sizes in cosmetics.yml: angel/phoenix 3.0 ... 3D 1.0-1.6.
- Cosmetics menu tabs (PrisonCore 2.30.0, owner): bottom row = Back, tab buttons, Remove; up to 5 rows of 7 per tab.
  cosmetics.yml `menu.tabs` (order = buttons; default special + cosmetics) and per back bling `tab:` (missing = first
  tab). Special = limited crates (Winter, Valentines, Mythological...), Cosmetics = the year-round Cosmetics Crate.
  2.30.1: `/prisoncore cosmetic unlock|lock <player> all` (every back bling) or `<tab>` (e.g. cosmetics, special).
- Mining quests (PrisonCore 2.31.0, owner, `quest/Quests.java`, quests.yml, progress in quests-data.yml): `/quest` +
  `/quests` (taken over via PlayerCommandPreprocessEvent; the NPC quest plugin's NPCs use no commands). SAME quests for
  everyone: daily.count / weekly.count picked from daily.pool / weekly.pool with a seed from the date (+ `seed:`), so
  picks survive restarts. Daily = quick goals, less money; weekly = long goals, money + tokens + a crate key. Counts
  blocks mined inside mines (BlockBreakEvent + `util/MinedBlocks.extra()` called by Explosive and Creeping Vines,
  which set blocks to air without an event). Menu: daily row 2, weekly row 4, progress bar, click to claim (money via
  Vault, tokens, console commands). Resets 00:00 America/Chicago, weekly on Sunday. Players need "quest" in PlHide.
- Back bling `raise:` (PrisonCore 2.31.1): per back bling in cosmetics.yml, blocks up (+) / down (-) on top of
  back-height / rider-up. Phoenix Wings raise 0.3 (owner: sat too low). Shadow Cape take 3 (owner: mantle was too bulky
  and didn't rest on the shoulders): `cape_drape()` + `cape_backbling()` in build_pack.py, a THIN flat layer lying on
  top of the shoulders (0.5 units thick, reaching 5.2 units forward = toward the body, model +z) and the cape hanging
  flat from its back edge, edge to edge; size 1.1, raise -0.34, back-offset 0.2. 2.31.2: per back bling
  `back-offset:` and `flip: true` (turns the model 180 degrees, in case +z isn't toward the body in game).
- BASELINES (owner, Dec 21 2026): `server-configs/quests.yml` and `server-configs/cosmetics.yml` are his own copies
  (CRLF). Build every future quests.yml / cosmetics.yml from them; the bundled defaults are copies of them. His
  values: angelic 2.6, phoenix 2.6 + raise 0.2, crystal 3.0; quest rewards in the tens of millions. 2.31.3: a quest
  whose block names are ALL invalid is skipped (it used to count every block like [ANY]).
- Shadow Cape take 4 (Dec 21 2026, owner's knight reference; take 3's flat top pointed the right way, +z = toward the
  body is CONFIRMED in game): `concepts/weapons/cape_model.py` builds it in BODY coordinates (size 1.0, back-offset 0,
  raise -0.32 -> model x 8 = body centre, y 16 = shoulder top): small steel pauldrons on each arm (top plate, edge down
  the outside, a lower layered plate, front/back lips, gold rivets), NOTHING over the neck/torso, and a purple cape
  x 3..13 (torso 4..12) with gold side trim, gold top band + embroidered dots, folds and a pointed gold hem, held by
  gold clasps. Preview renderer with a depth buffer: `cape_preview.py` -> concepts/shadowcape-preview.png.
- Shadow Cape REMOVED by the owner (Dec 21 2026): out of the pack, cosmetics.yml and CosmeticsCrate.crate (13 rewards
  now). cape_model.py / cape_preview.py stay as concepts. build_pack.py doesn't clean dist/, so delete removed files
  from dist/ClassicPrison-1.21.4/ by hand or they stay in the zip.
- Own back bling hidden (PrisonCore 2.31.4, owner: on fast turns it swung into his own view; a vanilla client can't
  glue a display to the body, the server only turns it after the turn arrives). cosmetics.yml `show-own-default: false`;
  per player toggle in /cosmetics (bottom right, ENDER_EYE/ENDER_PEARL, PDC prisoncore:backbling_self). Others always
  see it. Packet mode: wearer left out of viewers(); fallback mode: hideEntity.
