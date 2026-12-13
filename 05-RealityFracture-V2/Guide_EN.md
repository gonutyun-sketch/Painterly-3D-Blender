# Reality Fracture V2 | A cut through the grid

![Opening at frame 185](Screenshots/185.jpg)

## 1. Read the pose

Open RealityFracture_V2.blend in Blender 5.2.2. Compare frames 82, 151, 308, 481 and 803. In the Rupture collection select Rim and open Object Data Properties → Shape Keys. Open pose is the basis. Select a nearby Pose key and move vertices in Edit Mode to change one moment. Keep the vertex order and UVs. The final GPU renderer reads evaluated mesh positions.

The standard materials are for staging. The left panel draws mesh triangles with barycentric coordinates. Its cyan lattice visualizes the displacement. The right panel uses Source/rift.frag. Try lowering Veil's Energy custom property to 0.6 and render frame 481 again.

## 2. Shape a matching cut

Source/fracture.py defines 34 rows in spine. Each row stores height, the closed seam coordinate, and the two open bank coordinates. Both banks originate at the same line. At height zero, adjust the last value from 1.97 to 1.7 for a narrower right bank. Leave the endpoints together. The branches in forks reference row indices, so preserve row order when repositioning anchors.

Chasm sits behind Escarpment, which folds inward from the banks. Rim sits slightly closer to the camera. Forks and Hairline taper at their tips. Set the three positions in xyz to change the camera-facing basis only if the shader coordinates are updated too.

## 3. Break the grid

Find k==0 in rift.frag. The world XY grid receives radial compression and an opposite signed shift on the two sides. A falloff limits the disturbance. The oscillating term keeps the opening unsettled. Compare frame 82 with 308 by following a single horizontal grid line. For a subtler result lower the 0.77 multiplier in the signed shift.

![Open pose](Screenshots/481.jpg)

## 4. Suggest depth without filling the center

The shader samples the noise map in three virtual depth layers. Each layer responds differently to camera X. The actual camera moves across the view and yaws back toward the cut. The wall and the rear surface also sit at distinct mesh depths. The tiny distant points are procedural samples. Thirty-eight nearby cards travel toward the opening. Six translucent strips carry subdued mist near the banks.

The eleven loose faces use irregular five-, six- and seven-sided silhouettes. Each face is triangulated around a common center. UV.x measures distance to the perimeter. UV.y carries face ID and perimeter phase. The shader lights selected edges and samples the color copy at different offsets. It cannot reveal offscreen content. Outer pieces may pass the panel boundary during drift.

## 5. Control the hit

| Frames | Cue |
| --- | --- |
| 1–30 | Empty stage |
| 31–90 | Compress the grid |
| 91–150 | Start the slit and branches |
| 151–180 | Main camera recoil and first opening |
| 181–300 | Reveal the recess |
| 301–540 | Drift, fog and parallax |
| 541–660 | Increase instability |
| 661–780 | Pull in fragments and energy |
| 781–840 | Bring the two cuts together |
| 841–900 | Relax the distortion |

camera.py adds a damped translation, 0.014 rad roll and 4 mm focal pulse at 2.5 seconds. The main impulse lasts 0.32 seconds. A smaller cue lands at 13.89 seconds. Set amount to zero and rebuild to remove impulses. In render.py set off to vec2(0.) to disable the transient channel split. Text and the divider are composited afterward.

## 6. Reproduce a render

Use a working copy and run from its root with Blender on PATH. Skip the first command for the supplied scene or after direct shape key edits. Rebuilding replaces the working scene and FBX files. Keep Source/Type.png and Unity/Assets/RealityFractureV2/Textures in place. To regenerate the maps, run Source/maps.py with desktop Python, NumPy, Pillow and the listed Windows fonts.

```sh
blender -b --factory-startup --python-exit-code 1 -P Source/build.py
blender -b RealityFracture_V2.blend --python-exit-code 1 -P Source/render.py -- 720 100 151 185 481 736
blender -b RealityFracture_V2.blend --python-exit-code 1 -P Source/render.py -- 360 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- proof
blender -b RealityFracture_V2.blend --python-exit-code 1 -P Source/render.py -- 2160 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- all
```

Revision contains the movies. Proof and Frames contain the PNG sequences. The all mode resumes by skipping existing files. Rename Revision before a full revision, or use frame numbers after 2160 to replace individual images. The shader needs a GPU context with 176-byte push constants. Some backends guarantee only 128 bytes.

[Unity setup](Unity_EN.md) · [Validation](Tests/README.md) · [Reusing assets](LICENSE.md). AI assisted code, rendering iteration and writing.
