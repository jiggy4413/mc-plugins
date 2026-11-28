# Drop-in back blings

Put a PNG here and rebuild the pack (`python3 resource-pack/build_pack.py`): it becomes a flat back bling.

- File name = id: `heartballoon.png` -> item model `classicprison:heartballoon_backbling`.
- Square images work best (32x32, 48x48 or 64x64). Leave a few transparent pixels around the edges so
  nothing gets cut off. The picture is shown as seen from behind the player.
- Then add it to `plugins/PrisonCore/cosmetics.yml` under `back-blings:`:

```yaml
  heartballoon:
    name: "&d&lHeart Balloon"
    item-model: "classicprison:heartballoon_backbling"
    lore: ["&7A heart-shaped balloon.", "", "&7A Valentines Crate exclusive."]
    size: 1.2        # width of the whole picture, in blocks
```
