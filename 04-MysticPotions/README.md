# Mystic Potions · Painterly Fantasy Collection

<img src="Preview.jpg" width="320" alt="Five painterly potion bottles: red, blue, green, pale blue and purple">

**Free Blender asset · Personal and commercial use with attribution.** [Editable Blender scene](MysticPotions.blend) · [License and scope](LICENSE.md)

Five potions — Vitality, Mana, Venom, Frost and Arcane — built entirely with Blender Python:

- glass with real wall thickness;
- liquids cut by Geometry Nodes booleans;
- damped-spring slosh;
- painterly Shader Nodes with stable, object-space brush strokes;
- a small magic effect for each potion.

**Blender cinematic artwork — not a game asset.** There are no LODs, baked textures or engine exports. It has not been tested in Unity or any other game engine.

## Files

| File | Description |
| --- | --- |
| [MysticPotions.blend](MysticPotions.blend) | Editable scene, Blender 5.2 LTS, EEVEE. No external files needed. |
| [MysticPotions.mp4](MysticPotions.mp4) | 20 s process video: 540 × 960, 60 fps, H.264, silent, loops. Native render resolution (not upscaled). |
| [MysticPotions_Guide.pdf](MysticPotions_Guide.pdf) | English production guide (PDF) |
| [Guide_EN.md](Guide_EN.md) · [Guide_KO.md](Guide_KO.md) | Production guide in English and Korean |
| [Source/](Source/) | Python scripts that build, render and check the scene (GPL-3.0-or-later) |
| [Screenshots/](Screenshots/) | Renders, real viewport and wireframe captures, node-editor screenshots |
| [LICENSE.md](LICENSE.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) · [LICENSE_AUDIT_REPORT.md](LICENSE_AUDIT_REPORT.md) | License and rights audit |
| [VALIDATION_REPORT.md](VALIDATION_REPORT.md) | File, video and privacy checks |

## Quick start

1. Open `MysticPotions.blend` in Blender 5.2 or later.
2. Press Space to play the timeline. Use Render › Render Animation (EEVEE) to render.

To rebuild the scene from code:

```
blender -b --factory-startup --python Source/build_potions.py -- <absolute path>/MysticPotions.blend
```

## Known limitations

- **Glass grain.** Glass shows fine dither grain in the video. EEVEE's dithered transparency does not fully converge at 64 samples.
- **Overlap.** Mana and Frost are partly covered by the front bottles in some shots.
- **Venom strokes.** Venom's liquid strokes look rough.

Fixes were tested but not re-rendered. See the guide, §14.

AI-assisted: scripting, shader construction and documentation were done with an AI assistant, under the creator's art direction and review.

Mystic Potions — Painterly 3D / gonutyun-sketch
