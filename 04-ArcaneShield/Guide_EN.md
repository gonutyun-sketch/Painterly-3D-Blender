# Arcane Shield · Blender workshop

[Illustrated PDF](WaterShield_Guide.pdf) · [Unity URP guide](Unity_EN.md) · [한국어](Guide_KO.md)

<img src="Preview.jpg" width="520" alt="Red energy breaking into streams as hexagonal cells light up across the blue dome">

In this exercise you will render six moments of a collision, slow the painted current and change the depth of the dent. Watch the bottom ring as you work. It should stay on the floor even when the top of the dome bends.

## 1. Open the scene

Download the repository with **Code → Download ZIP**. Extract it and keep the `04-ArcaneShield` folder together. Open [WaterShield.blend](WaterShield.blend) in Blender 5.2.2. Press **Numpad 0** for the camera view, or choose **View → Cameras → Active Camera**.

| Object | What to inspect |
|---|---|
| Shield and Echo | The outer dome has a radius of 2. The inner layer has a radius of 1.83. |
| Ground and Seal preview | The floor is 240 units across. The smaller plane previews the glowing ground pattern. |
| Orbit | Both comparison panels use this camera. |
| Shield_Game and Crimson_VFX_Card | Hidden export meshes for the real-time version. |

**F12 shows the simplified EEVEE scene.** The full impact, animated cells, particles and split screen run through the custom Blender GPU renderer in the next step.

## 2. Render six stills

On Windows, open the extracted `04-ArcaneShield` folder in File Explorer. Type `powershell` in the address bar and press Enter. Adjust the first line if Blender is installed elsewhere.

~~~powershell
$b = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
& $b -b WaterShield.blend --python-exit-code 1 -P Source/render.py -- 1080 757 772 781 798 815 877
~~~

The first number after `--` sets the width. The remaining numbers select frames. Open the new `Output` folder and compare the PNGs in order.

| File | What to look for |
|---|---|
| p757.png | The white core leads the red trailing brushwork. |
| p772.png | The first flash touches the upper edge of the dome. |
| p781.png | The core flattens and the surface dips underneath it. |
| p798.png | The red energy separates into streams. |
| p815.png | The wave travels around the dome as the cells fade. |
| p877.png | The silhouette recovers and the floor light settles. |

## 3. Follow the paint

Select **Shield** and open the Shader Editor. In the preview material, UV coordinates pass through a Vector Math node set to Add, then into the Energy image. The material combines its brightness with a Fresnel node at IOR 1.21 and adds Emission to a Transparent BSDF.

The final renderer reads the same paint in [shield.frag](Source/shield.frag). It weights the red, green and blue channels of [Energy.png](Game/Energy.png) by 0.50, 0.30 and 0.20. Three bands sit 120° apart. The red channel of [Seal.png](Game/Seal.png) carries the outer runes, green carries the paths and blue carries the central star. Each channel rotates independently.

**Try a slower current.** Back up the external shader file. Find `float phase=a-.58*t+2.0944*k+.18*sin(t*1.3+k);` and change `.58` to `.35`. Save the file and render frames 757 and 877 again. The paint should travel less between those two frames. Restore the original value before the next exercise.

## 4. Tune the impact

Copy `Output/p781.png` to a reference folder. In [shield.vert](Source/shield.vert), change `-.22*strain` to `-.11*strain`. Run the command again with just `1080 781` after `--`.

The dent should be shallower. The shader measures angular distance from the contact using the dot product of two normalized directions and an inverse cosine. The compression falls off with distance, and a separate height factor pins the rim to the floor. The incoming core and fragment paths are controlled in [render.py](Source/render.py).

## 5. Render the sequence

Restore your preferred settings and follow [Render locally](README.md#render-locally). Start with the 360 × 640 proof. The full render writes 900 frames at 60 fps and needs several GB of free storage.

- **Old images keep appearing** — Rename `Output/Frames` before another 4K run. The renderer resumes from existing PNGs.
- **Shader edits have no effect** — Edit the files under `Source`. The text blocks inside Blender are snapshots.
- **A replacement PNG looks unchanged** — Reload and repack the image in Blender. The scene contains packed copies.
- **Mesh edits look different** — The renderer reads local vertex positions and UVs. Apply transforms and modifiers on a working copy first.

Running `Source/build.py` regenerates the blend and FBX files. Keep a separate copy of any hand edits. AI assisted with scripting, iteration and documentation.
