# Stamp

Watermark and dietary badges for new sweet photos, ready to upload to Shopify. No more Canva step for every new sweet.

Drop in photos, tick each sweet's badges (Gluten free, Vegan, Vegetarian, Dairy free, Halal) and press **Export**. Every photo comes out the same size, with your logo and badges in the same place, saved to one folder.

Runs on your own computer at http://127.0.0.1:8768. It needs only Python 3, nothing to install.

## Run it

- **Mac:** double-click `start-mac.command` (first time: right-click → Open).
- **Windows:** double-click `start-windows.bat`.
- **Or:** `python3 app.py`

## First time (2 minutes)

1. **Watermark → Upload logo.** A transparent PNG looks best. Stamp keeps it for next time.
2. The SMM look is set by default: V, crossed-out wheat, Vegan leaf and crossed-out milk along the bottom, Halal at the top, logo top-left. Adjust the positions or sizes if you like. Bold, Solid and Outline looks are there too, and "Reset to the SMM look" puts everything back.
3. Already have badge icons you like? Open **Colours and your own icons** and upload a PNG for each badge. Stamp uses yours instead of its own.

All settings are saved automatically.

## Every new sweet

1. Drop the photos in.
2. Tick the badges on each photo, or name the files with tags so they're ticked for you:
   `cola-bottles_vg_gf.png`, `jelly-babies-halal-df.jpg`
   Tags: `gf`, `vg`/`vegan`, `v`/`veggie`, `df`, `halal`. They're removed from the exported file name.
3. Fix the file names if needed. They become the image file names, which helps your Shopify SEO.
4. Press **Export all**, then **Open folder**. Drag the images into Shopify.

Stamp remembers the badges for every sweet you export, so a re-shoot of Cola Bottles gets its badges ticked automatically.

## Settings worth knowing

- **2048 square** is Shopify's recommended product image size. **Original** keeps the photo's own size.
- **Space around the sweet** and **Background** fill out photos that aren't square, so the whole range looks consistent in collections.
- **Tiled across** repeats a faint watermark over the whole photo, which makes the image harder to lift.
- JPG at 85–90% quality keeps the files small with no visible loss.

Finished images are saved in `workspace/exports/<date-time>/`.

Always double-check the badges against the supplier's spec sheet. Stamp only shows what you tick.

## How it works

- Images are composited in the browser with the Canvas API: fit and pad to a square canvas, logo or text watermark (single or tiled and rotated), and dietary badges drawn as vector shapes at full resolution.
- Batch export through `canvas.toBlob` (JPG, PNG or WebP with a fallback), with a small Python standard-library server saving files straight into a dated folder.
- Settings, logo, custom badge icons and per-sweet badge memory are kept on disk between sessions.
- Filename tag parsing (`_vg_gf`) for zero-click tagging. Vanilla HTML, CSS and JS, responsive, no dependencies.
