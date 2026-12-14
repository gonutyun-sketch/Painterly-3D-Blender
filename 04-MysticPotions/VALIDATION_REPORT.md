# Validation Report — Mystic Potions

Date: 2026-12-14
Environment: Windows 10, NVIDIA GTX 1660 SUPER 6 GB, Blender 5.2.2 LTS (EEVEE)

## 1. Video — process video (not published in this folder)

The 20 s process video was rendered and checked as described below. It is kept locally by the creator and is not part of this GitHub folder.

Checked with `Source/mp4_tool.py inspect` and `Source/frame_metrics.py` on the source frames.

| Check | Result |
| --- | --- |
| Container / codec | MP4, H.264 High profile (avc1), 4:2:0 (yuv420p) |
| Resolution | **540 × 960 (9:16)**. This is the native EEVEE render size; the video is not upscaled. |
| Frame rate / frames / duration | 60.0 fps, 1200 samples, 20.0 s |
| Fast start | Yes: `moov` comes before `mdat` |
| Audio | None. No audio track. |
| Source frames | 1200 PNGs, f_0000 to f_1199. No gaps. All 540 × 960. |
| Frame-to-frame change (mean absolute RGB difference) | Mean 0.0120, median 0.0076, 95th percentile 0.0440 |
| Largest jumps | Only at the 5 planned stage cuts: frames 108, 252, 390, 930, 1092. The largest change outside a cut is 0.045, during the viewport camera move. |
| Loop seam (f1199 → f0) | 0.0163, within the normal frame-to-frame range. The loop is continuous. |
| Decode check | Reopened as a movie clip in Blender: 1200 frames decoded, 540 × 960, 60 fps |

**Known visual limitations (not fixed in this release):**
- **Dither grain.** Glass shows a fine, frame-varying dither grain. EEVEE dithered transparency at 64 samples does not fully converge.
- **Overlap.** Mana and Frost are partly covered by the front bottles in some shots.
- **Venom strokes.** The Venom liquid strokes are rough.

These are documented in the guide, §14.

**Not produced.** A native 2160 × 3840 master was not produced. A test render took about 30 s per frame at 32 samples. Only the native 540 × 960 render is published.

## 2. Blender file — `MysticPotions.blend`

| Check | Result |
| --- | --- |
| Opens in Blender 5.2.2, background mode | OK: scene `MysticPotions`, camera `Camera`, 74 objects, frames 0–1199, 60 fps, EEVEE |
| Re-render compared with the published frames | Frames 0 and 1150 rendered from the published file are **pixel-identical** to the video's source frames (mean difference 0.00000) |
| External dependencies | 0 images, 0 packed files, 0 linked libraries, 0 fonts, 0 texts |
| Glass meshes | Closed manifold, with no non-manifold edges |
| Triangles per potion (static parts) | Vitality 17,124 · Mana 21,534 · Venom 11,690 · Frost 1,826 · Arcane 25,444 |
| Open meshes by design | Backdrop, Mana current ribbons |

## 3. Privacy

| Item | Finding | Action | Re-check |
| --- | --- | --- | --- |
| `.blend` | Working file stored a local user-folder path (file-browser UI data) | Published file written with `Source/export_clean_blend.py`, which saves data-blocks only and no window-manager or UI data | 0 path strings; reopens and renders identically |
| PNG frames | Blender wrote the `.blend` file path into PNG `tEXt` metadata | Published images copied with `Source/strip_metadata.py`, which keeps pixel data and drops all text and EXIF chunks | 0 text chunks |
| `Preview.jpg` | JPEG written by Blender | Stripped with `Source/strip_metadata.py`: APPn and COM segments removed | Clean |
| MP4 | Metadata holds an encoder tag and creation date only | None needed | No paths or names |
| PDF | The printer wrote creator, producer and dates | Metadata reset: title, public author handle only; XMP removed | Clean |
| Scripts and docs | Checked for user names, absolute paths, e-mail, tokens and keys | Unverified brand wording removed from two docstrings | 0 hits |

Every file in the folder (53 files, PDF streams included) was scanned for these patterns:
- local user name;
- absolute Windows paths, `Users\`, `AppData`, `OneDrive`;
- private e-mail;
- GitHub, Anthropic and API token formats.

**Result: 0 hits.** The only identity in the files is the public handle `Painterly 3D / gonutyun-sketch`.

Logs, caches, intermediate frames and old versions are not published.

## 4. PDF guide

- 22 pages, A4. All 23 figures are present (22 raster images and 1 SVG).
- Every page was rendered and checked visually. Text stays inside the margins and no image is broken. The page breaks were adjusted to remove an orphan line.
