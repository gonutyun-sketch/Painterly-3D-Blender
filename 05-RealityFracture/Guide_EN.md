# Reality Fracture | Blender workshop

![Rupture at frame 241](Screenshots/241.jpg)

Follow the floor lines near the center. They start to bend a second before the first cut. That early motion tells the viewer where to look.

## 1. Inspect the animated scene

Open RealityFracture.blend with Blender 5.2.2. Select Rupture → Rim and open Object Data Properties → Shape Keys. Scrub frames 160, 241, 304, 481 and 806. Each pose is a sample of Source/fracture.py. The Open pose is the reference shape. The animated keys interpolate linearly. To edit one moment, select a nearby Pose key and change its vertices in Edit Mode. Keep the topology and UVs intact.

The camera sits under Base Transform, Cinematic Motion, Impact Translation, Impact Rotation and Lens Adjustment. Select the camera data to edit focal length curves. Preview materials show the geometry. Use the GPU script in step 6 for the actual screen layout, glow and refraction.

## 2. Draw the tear

In fracture.py each spine row defines height, lateral offset and two independent widths. Try increasing the west width at height 0.14. The next rebuild changes the contour while retaining the eastern bank. Keep heights ordered and leave both end widths at zero. Each forks entry identifies an anchor index, side and list of turning points. Move one point and inspect frame 221.

The same samples generate several strips. Chasm sits behind the cut, Escarpment folds inward and Rim catches light. Forks and Hairline taper with distance. xyz maps horizontal, vertical and depth coordinates to world space around a center six units above the ground. Depth testing hides surface detail behind nearer pieces.

## 3. Build depth with light

In Source/rift.frag find k==1. Two moving samples of VoidNoise displace the internal contour. A narrow bright band moves beside a broader violet shoulder. Preserve the low center value when raising energy. k==2 shades the interior wall. The next block isolates the lips and offshoots. Each object has an Energy custom property read by the final shader. For example, lower Threads to 0.75 and render frame 481.

The floor grid is calculated from world XY. An attenuated displacement changes the grid coordinates near the tear. The left panel displays a cyan sample grid for that displacement. A color copy made before the facets supplies shifted image samples. Each facet has a different offset direction. Off-screen detail is unavailable, so the shader clamps reads to the right panel.

![Facets and threads, frame 481](Screenshots/481.jpg)

## 4. Let fragments drift

The generator uses a fixed seed of 802. Five large, nine medium and twelve small triangles separate from the banks with different depths and phases. Eight strips of 42 samples form flowing tendrils. Their apparent current comes from the animated phase along UV.y. Fifty-five small cards travel inward or outward. A sine envelope hides each particle at its trajectory ends. The sign of travel changes during recovery.

## 5. Time the impact

| Frames | Action |
| --- | --- |
| 1–60 | Establish the empty grid |
| 61–120 | Distort the center |
| 121–180 | Reveal the hairline and first short impact |
| 181–240 | Extend the branches |
| 241–300 | Open the banks with a 0.35 s camera impulse |
| 301–420 | Separate facets and release tendrils |
| 421–600 | Keep energy moving |
| 601–720 | Increase instability and reclaim the flow |
| 721–840 | Rejoin fragments and close the gap |
| 841–900 | Fade out distortion |

In camera.py the main kick combines 0.075 and 0.064 units of translation, 0.014 radians of roll and a 4 mm lens pulse. Damped cosines settle independently. Change the amount parameter to zero and rebuild for a reduced-motion camera. Set off to vec2(0.) in the post shader to remove channel separation. The title and divider are added after the effect.

## 6. Render from the project directory

Work in a copy with Blender on PATH. The first command replaces the scene and FBX exports. Skip it for the supplied scene or if you edited the shape keys directly. Keep Source/Type.png and Unity/Assets/RealityFracture/Textures alongside the scene in their original directories. Maps are supplied. Optionally recreate them with desktop Python, NumPy, Pillow and licensed Windows fonts using Source/maps.py.

```sh
blender -b --factory-startup --python-exit-code 1 -P Source/build.py
blender -b RealityFracture.blend --python-exit-code 1 -P Source/render.py -- 720 121 221 241 481 736
blender -b RealityFracture.blend --python-exit-code 1 -P Source/render.py -- 360 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- proof
blender -b RealityFracture.blend --python-exit-code 1 -P Source/render.py -- 2160 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- all
```

Revision contains the movies. Proof and Frames contain low and full resolution PNGs. The all mode skips existing PNGs. Rename the old output directory before a timing revision. For specific replacements pass frame numbers after 2160. Use Blender with GPU access. This shader layout exceeds the minimum push constant capacity of some drivers.

[Unity setup](Unity_EN.md) · [Tests](Tests/README.md) · [License and credit](LICENSE.md). AI assisted the production and writing.
