# Mystic Potions — Production Guide

**Painterly Fantasy Collection · Blender 5.2 LTS · EEVEE**
Painterly 3D / gonutyun-sketch

This guide explains how the scene in `MysticPotions.blend` was built: five potion bottles with real glass thickness, cut liquid volumes, damped-spring slosh, painterly Shader Nodes and small per-potion magic effects. The scene is a script-generated Blender cinematic artwork. **It is not a game asset.** It has no LODs, no baked textures and no engine export, and it has not been tested in Unity or any other game engine.

Every image here comes from the real scene. Renders are frames from the delivered video. Viewport and wireframe images are real Blender OpenGL viewport captures. Node images are screenshots of the actual Blender editors.

---

## 1. Introduction and art direction

The goal is a still-life of five potions that reads as a digital painting but is still a real 3D scene. The light, the glass and the liquid motion are all physically placed and animated.

- **Look.** Every surface is "painted" by its shader. Lighting is measured as a value, then quantised into four hand-picked colours with soft steps. The steps are broken up by anisotropic brush-stroke noise that is fixed to the surface. Highlights come from tall rectangular area lights, so they read as long brush dabs rather than dots.
- **Palette.** Warm, low-contrast backdrop (umber cyclorama). Each potion has its own five-colour palette (deep / main / light / metal / highlight).
- **Motion.** Small idle sway, a "tap" moment where each bottle is nudged in turn, liquid that lags and settles, and slow magic effects. All periods divide 20 s, so the clip loops.

![Final collection, frame 1150](Screenshots/stage_1150_final_collection.png)

| Potion | Deep | Main | Light | Metal | Highlight |
| --- | --- | --- | --- | --- | --- |
| Vitality | #651D32 | #BC3549 | #EF786A | #C7A16A | #FFE0B0 |
| Mana | #183255 | #356FBB | #79C6EC | #B5C9D1 | #E5F7FF |
| Venom | #173C36 | #33866D | #9DCB79 | #374841 | #D7EDAD |
| Frost | #244563 | #79B9D6 | #C7E8EF | #B3C9D6 | #F4FBFF |
| Arcane | #31244E | #7655A4 | #B27EC8 | #C8AC79 | #FFF0DA |

## 2. The five forms

Each bottle is built from a lathe profile (radius, height). Some bottles also use a per-vertex function that bends the round section into another shape.

| Potion | Form | Glass wall / bottom | Lathe segments | Accessories |
| --- | --- | --- | --- | --- |
| Vitality | Round, heavy flask | 3.5 mm / 10 mm | 48 | Gold neck collar, cork, sprout medallion |
| Mana | Tall teardrop | 3.0 mm / 9 mm | 48 | Silver spiral wire, beads, glass finial |
| Venom | Squat, asymmetric 7-sided body | 4.5 mm / 20 mm | 42 | Dark-metal heptagon clamp, straps, rivets, cork |
| Frost | Faceted crystal (8-sided antiprism) | 3.5 mm / 12 mm | 8 | Silver octagonal band, prongs, crystal stopper |
| Arcane | Sphere on a gold pedestal | 3.0 mm / 8 mm | 56 | Tilted orbit ring, studs, crystal stopper |

![Vitality: front, side, clay](Screenshots/potion_01_Vitality_front_side_clay.png)
![Mana: front, side, clay](Screenshots/potion_02_Mana_front_side_clay.png)
![Venom: front, side, clay](Screenshots/potion_03_Venom_front_side_clay.png)
![Frost: front, side, clay](Screenshots/potion_04_Frost_front_side_clay.png)
![Arcane: front, side, clay](Screenshots/potion_05_Arcane_front_side_clay.png)

The full comparison sheet (front, side, 3/4, clay and silhouette rows) is `Screenshots/design_comparison_front_side_34_clay_silhouette.png`.

## 3. Procedural modeling

All geometry is made by `Source/build_potions.py` using helpers in `Source/dm_mesh.py`. Nothing is sculpted or imported.

1. **Profile.** A list of `(r, z)` points from the axis at the bottom to the lip. It is smoothed with Catmull-Rom (`catmull`).
2. **Lathe.** `lathe(name, profile, segs, vfun, ang_off, tri, smooth, sharp_angle, mat)` revolves the profile. Points on the axis (r = 0) become single pole vertices, so the mesh closes without overlapping vertices. UVs are laid out by arc length (U around the bottle, V along the profile), which the brush strokes use later.
3. **Shape functions.** `vfun(theta, r, z)` changes the radius by angle:
   - Venom's `venom_vfun` turns the circle into a 7-corner polygon and tilts the shoulder.
   - Frost uses 8 segments, flat shading and an alternating `ang_off` per profile tag to get crystal facets.
4. **Accessories.** Metal parts use `sweep` (a section along a path), `band_section`, `wrap_on_lathe` (a band that hugs the bottle surface at a given height) and `extrude_polygon`. For example, the Vitality collar is `hug_band(outer, 0.1245, 0.1318, 0.0022)`.
5. **Cleanup.** `build_mesh` merges duplicate vertices, dissolves degenerate faces, recalculates normals and marks sharp edges above an angle.

![Real viewport wireframe of the five bottles](Screenshots/viewport_wireframe_topology.png)

## 4. Real glass thickness

The glass is a closed solid, not a single surface. `glass_profile(outer, t, tb)` offsets the outer profile inward by the wall thickness `t`, with a thicker bottom `tb`. It returns:

- the **full profile**: outer wall up, around the lip, inner wall down; and
- the **inner profile**: the cavity wall from bottom to top.

Revolving the full profile gives a watertight glass shell (validated: zero non-manifold edges on every glass mesh). Because the wall has real thickness, the rim, the base and the silhouette edge show a thicker band of glass colour. The shader adds to this with a facing-ratio edge tint.

## 5. Geometry Nodes boolean liquid

The liquid starts as a closed volume that fills the cavity:

1. `cavity_profile(inner_up, 0.0007, z_top)` shrinks the inner wall by 0.7 mm so the liquid never touches the glass (no z-fighting), and closes it at the top.
2. A hidden box object, `<Name>_LiquidSurface`, is the **cutter**. Its top face is the liquid surface. The box spans ±0.25 m in x/y and −0.5 to 0 m in z, so moving and rotating it moves and tilts the surface.
3. The Geometry Nodes group **DM_LiquidCut** intersects the cavity volume with the cutter. It uses Object Info set to Relative, then Mesh Boolean set to Intersect with the Manifold solver, then Set Material.

![DM_LiquidCut in the Geometry Node editor](Screenshots/geonodes_liquidcut.png)

The result is a closed liquid volume with a flat, tilting surface cap. The cap is lit by the same painterly material.

## 6. Damped-spring slosh

The liquid surface does not follow the bottle rigidly. For each potion, `simulate_slosh` in `build_potions.py` bakes a damped spring per tilt axis:

```
a_bottle = (θ[f+1] − 2θ[f] + θ[f−1]) / dt²          # bottle angular acceleration
acc      = −ω0²·w − 2ζω0·v − gain·a_bottle
v += acc·dt ;  w += v·dt                             # semi-implicit Euler, dt = 1/60 s
ω0 = 2π·1.7 Hz,  ζ = 0.12,  gain = 1.4
```

- The bottle motion θ is read with `fcurve.evaluate`. It combines an additive sine F-curve modifier for the idle sway (whole cycles per 1200 frames) with keyed "tap" nudges at frames 732, 770, 808, 846 and 884, one bottle at a time.
- The simulation runs the 1200-frame loop three times, and only the last pass is kept. The spring has settled by then, so frame 1199 flows into frame 0.
- Every frame is keyed on the cutter:
  - location = bottle root + R(θ)·(0, 0, fill height), so the liquid stays inside a tilting bottle;
  - rotation = the spring angle w.
- Surface tilt peaks are about 5–7°. Vitality's peak is ±6.3°.

![Bottle tilt and baked liquid-surface tilt (Vitality)](Screenshots/slosh_curve_vitality.svg)

![Frames 732–776: the tap and the liquid settling](Screenshots/slosh_strip_vitality_f732-776.png)

## 7. Painterly Shader Nodes

Every painted material follows the same chain:

1. **Light value.** Diffuse BSDF (plus Glossy for shiny parts), then Shader to RGB, then RGB to BW. The result is a scalar for how lit the point is.
2. **Perturb.** Add the stroke field from DM_Strokes, scaled by a stroke amount.
3. **Paint bands.** DM_PaintBands maps the value onto four colours (dark, mid, light, top). It uses three step positions and a softness, with smooth-step Map Range nodes and colour Mix nodes.
4. **Output.** Emission with the painted colour. Glass and liquid then mix Emission with Transparent BSDF using a computed alpha.

![DM_PaintBands node group](Screenshots/nodes_group_paintbands.png)
![Vitality_Liquid material](Screenshots/nodes_vitality_liquid.png)
![Mana_Glass material](Screenshots/nodes_mana_glass.png)

The glass material adds four things:

- a facing-ratio edge colour;
- a specular band from a Glossy BSDF (roughness 0.07), thresholded at 0.50–0.54 so highlights read as hard-edged dabs;
- a low base alpha (about 0.05) that rises toward silhouette edges;
- for Frost only, a frost layer: Voronoi distance-to-edge with a slowly "breathing" threshold on a 10 s period.

The liquid material lightens toward the top and toward grazing angles. It adds a glossy glint and a lighter top-cap sheen.

**Scene drivers.** Scene custom properties are read through Attribute nodes of type View Layer:

- `dm_paint` blends from the plain material (0) to the painted material (1) through an irregular noise reveal front. The video uses this for the painterly transition.
- `dm_time` is seconds, keyed linearly. It drives every time-based effect.

## 8. UV- and object-space strokes

DM_Strokes builds an anisotropic stroke field:

- A Mapping node with a non-uniform scale (for example (70, 70, 240)) and a rotation stretches 4D Noise into streaks.
- A second, finer noise is mixed in by `Fine`. `Distortion` breaks up straight edges.
- The fourth noise dimension is a per-material **seed**. It is constant over time, so strokes never boil or flicker, and no two materials share the same pattern.

![DM_Strokes node group](Screenshots/nodes_group_strokes.png)

The input coordinate is chosen per material (`stroke_field`):

- **UV.** Strokes follow the lathe UVs around and along the bottle. Used for metals and bands.
- **Object.** Strokes are fixed to the object, so they move with it. Used for glass, liquids and cork.
- **Polar.** Angle and height around the bottle axis. Used for swirling liquid.

Because strokes live in surface or object space, not screen space, they stay attached to the geometry when the camera moves. This is the main difference from a screen-space painterly filter.

## 9. Per-potion magic animation

The magic effects are the Geometry Nodes group **DM_Motes**:

- A point cloud with per-point attributes: phase, rise, swirl and size.
- Scene Time drives the motion: each point rises, spirals and fades in a loop.
- Instance on Points places a small prototype mesh (bubble, mote, ice bit or star) at each point. The prototypes sit at z = −5 m and are hidden in renders.

| Potion | Effect | Driver |
| --- | --- | --- |
| Vitality | Warm motes rising from the liquid; liquid "pulse" | DM_Motes, `fx='pulse'` |
| Mana | Two current ribbons (helical strips with a scrolling dash material, one turn per 20 s), sparks; "flow" liquid | Cycles F-curve modifier on rotation, `dm_time` |
| Venom | Bubbles rising in the green liquid; liquid "swirl" | DM_Motes |
| Frost | Ice bits; breathing frost on the glass; liquid "shimmer" | DM_Motes, frost layer |
| Arcane | Spiral of stars with different swirl speeds (3/2/1 turns per loop); "nebula" liquid | DM_Motes |

![DM_Motes Geometry Nodes](Screenshots/geonodes_motes.png)
![Modifier panel of Venom_Bubbles](Screenshots/props_modifiers_bubbles.png)

The five effects start at different frames (720, 738, 756, 774, 792) and have different periods, so they are never synchronised.

## 10. Changing colours and bottle shape

**Colours.**
1. Edit the `PAL` table at the top of `Source/build_potions.py` (deep / main / light / metal / hi).
2. Run the build script again:

```
blender -b --factory-startup --python Source/build_potions.py -- <absolute path>/MysticPotions.blend
```

To change only one material in the `.blend`, open the material, select its DM_PaintBands group node, and change Color 0–3 and Step 1–3.

**Shape.** Each potion has a function in `build_potions.py` with an `outer` profile list:
- Moving a point changes the silhouette. The glass wall, cavity and liquid follow automatically.
- `z_cav_top` and `z_fill` set the cavity top and the liquid level.
- Changing a shape function such as `venom_vfun` changes the cross-section.

Rebuild afterwards: the slosh is re-baked from the new bottle motion.

**Brush strokes.** Edit the `stroke=dict(space, scale, seed, rot, fine, dist)` entries of a material.
- Larger scale values give finer strokes.
- A lower `stroke_amt` gives smoother bands.

## 11. Lighting and camera

There are four RECTANGLE area lights. Each is a soft box of size·0.35 × size·1.6, which produces long highlights.

| Light | Colour | Power | Location (m) | Size |
| --- | --- | --- | --- | --- |
| Key | #FFE3C4 | 20 W | (−0.60, −0.65, 0.80) | 0.70 |
| Side | #FFF3E2 | 8 W | (0.75, −0.15, 0.35) | 0.35 |
| Fill | #B9CCF5 | 5 W | (0.45, −0.85, 0.25) | 1.20 |
| Rim | #FFE6CC | 12 W | (0.15, 0.75, 0.55) | 0.35 |

- World colour is #6A5A4E at strength 0.22. View transform is Standard.
- The camera is 35 mm with a vertical sensor fit, tracking an empty. A 45 mm lens is used for the detail shot.
- Camera keys cut at each stage boundary. The last key returns to the frame-0 pose, so the loop closes.

![Key light properties](Screenshots/props_key_light.png)

## 12. The real Blender viewport process

The video's process stages are real Blender, not mock-ups.

- **Frames 108–389** were captured from the Blender 3D viewport with `bpy.ops.render.opengl(view_context=True)` from the scene camera (`Source/capture_viewport.py`).
- The viewport uses Solid shading, the Studio light, a uniform grey, the floor grid and the X/Y axes. Wireframe overlay is turned on from frame 252.

![Real Blender viewport: grey base geometry, grid and axes (frame 180)](Screenshots/stage_0180_base_geometry.png)
![Real Blender viewport: wireframe topology (frame 300)](Screenshots/stage_0300_topology.png)

| Time | Frames | Stage | Source |
| --- | --- | --- | --- |
| 0–1.8 s | 0–107 | Hook: finished painted collection | EEVEE |
| 1.8–4.2 s | 108–251 | Grey base geometry, grid, axes | Blender viewport |
| 4.2–6.5 s | 252–389 | Wireframe topology | Blender viewport |
| 6.5–9 s | 390–539 | Base (unpainted) materials | EEVEE, `dm_paint = 0` |
| 9–12 s | 540–719 | Painterly transformation | EEVEE, `dm_paint` 0 → 1 |
| 12–15.5 s | 720–929 | Living potions: tap, slosh, FX | EEVEE |
| 15.5–18.2 s | 930–1091 | Detail shot, Arcane emphasis | EEVEE, 45 mm |
| 18.2–20 s | 1092–1199 | Final collection, loops to frame 0 | EEVEE |

![Base materials (frame 450)](Screenshots/stage_0450_base_materials.png)
![Painterly transition in progress (frame 640)](Screenshots/stage_0640_painterly_transition.png)
![Detail shot (frame 1000)](Screenshots/stage_1000_cinematic_detail.png)

## 13. EEVEE render and video output

![Render properties](Screenshots/props_render.png)

| Setting | Value |
| --- | --- |
| Engine | EEVEE (Blender 5.2.2 LTS) |
| GPU | NVIDIA GTX 1660 SUPER 6 GB |
| Delivered resolution | **540 × 960 (9:16), rendered natively.** Not upscaled. |
| Samples used for the frames | 64 (the `.blend` stores 48 as its default) |
| Frame rate / length | 60 fps, 1200 frames, 20.0 s |
| Render time | about 6–10 s per frame at 540 × 960 |
| Transparency | Dithered (stochastic) on glass and liquid |
| Encoding | Blender's built-in FFmpeg: H.264 High profile, yuv420p, constant rate factor "High", GOP 60, no audio track |
| Fast start | `moov` moved before `mdat` with `Source/mp4_tool.py faststart` |

How to reproduce:

```
blender -b MysticPotions.blend --python Source/render_frames.py -- <frames_dir> 540 960 64 0:107 390:1199
blender MysticPotions.blend --python Source/capture_viewport.py -- <frames_dir> <out_dir> 540 960
blender -b --factory-startup --python Source/assemble_video.py -- <frames_dir> <out.mp4> 540 960 60
python Source/mp4_tool.py faststart <out.mp4> <out_faststart.mp4>
```

`capture_viewport.py` needs the Blender window (not `-b`), because it uses the real viewport.

The published video is the actual rendered resolution, 540 × 960. A native 2160 × 3840 render was tested (about 30 s per frame at 32 samples, about 10 hours for 1200 frames) but not produced for this release. No upscaled video is presented as high resolution.

## 14. Known issues and fixes

| Issue | Cause | Status / fix |
| --- | --- | --- |
| Fine grain on glass, visible frame to frame | Dithered transparency is stochastic. At 64 samples, the overlapping glass layers do not fully converge. | **Open** in the delivered video. Fix: raise EEVEE samples, or switch glass materials to `surface_render_method = 'BLENDED'`. That was tested and removes the grain, but it was not rendered for this release. |
| Mana and Frost are partly covered by front bottles in some shots | Composition and camera keys | **Open** in the delivered video. Moving Arcane and Frost onto higher plinths and lifting the cameras was tested but not rendered. |
| Venom liquid strokes look rough | High stroke scale and distortion on a small, dark liquid | **Open**. Lower `stroke_amt` and larger stroke shapes were tested but not rendered. |
| Liquid surface poking through the glass | Liquid touching the wall | **Fixed**: the cavity is shrunk by 0.7 mm. |
| Round, blotchy highlights | Disk area lights | **Fixed**: tall rectangular soft boxes, with thresholded glossy. |
| GN modifier inputs not settable in Blender 5.x | API change | **Fixed**: `getattr(mod.properties.inputs, ident).value = v` (`Source/dm_nodes_geo.py`). |
| Local folder path stored in the `.blend` | Window-manager and file-browser UI data saved with the file | **Fixed**: the published file was written with `Source/export_clean_blend.py`, which writes data-blocks only. Rescan found no paths, and a re-render matches the original frames exactly. |
| Arcane_Liquid has one degenerate face on some frames | Boolean intersection at a grazing angle | Cosmetic, not visible. |

## 15. License and reuse scope

- `MysticPotions.blend` and the Python scripts in `Source/` are covered by the **Mystic Potions Asset License v1.0** (`LICENSE.md`): personal and commercial use, modification and free redistribution with attribution. Standalone paid resale is not allowed.
- This guide, the PDF, preview images and the video are not covered by that license (see `LICENSE.md` §1).
- Third-party software used as tools is listed in `THIRD_PARTY_NOTICES.md`. The rights check is in `LICENSE_AUDIT_REPORT.md`.
- The project was made with AI assistance (scripting, shader building and documentation) under the creator's art direction and review.

Credit line:

Mystic Potions — Painterly 3D / gonutyun-sketch
https://github.com/gonutyun-sketch/Painterly-3D-Blender/tree/main/04-MysticPotions
