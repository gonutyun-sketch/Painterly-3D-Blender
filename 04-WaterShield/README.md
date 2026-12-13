# Arcane Shield

**Naming note:** This project is now titled Arcane Shield to match the showcase video. Existing `WaterShield` file names, shader identifiers, and folder paths are retained for compatibility with the original assets and guides.

**Stylized Game VFX 001** · Blender 5.2.2 · GPU shaders · Unity URP study

<img src="Preview.jpg" width="540" alt="Crimson energy spreading over the hexagonal surface of a blue barrier">

[Blender workshop](Guide_EN.md) · [Unity URP guide](Unity_EN.md) · [Illustrated guide (English PDF)](WaterShield_Guide.pdf) · [한국어 제작 가이드](Guide_KO.md) · [Unity 연결 가이드](Unity_KO.md)

The shield holds its footprint while the upper surface dents, scatters red energy and rebounds. The final image combines a Blender mesh, a custom GPU renderer and camera-facing particles. AI assisted with scripting, iteration and documentation.

## Free game assets & license

The game meshes, textures, shaders and listed source files are free for personal and commercial game use, modification and free redistribution with attribution. Standalone paid resale of the assets is prohibited. See [Arcane Shield Asset License v1.0](LICENSE.md) for the exact covered files and conditions. The Blender scene, font-derived presentation atlas, previews and PDF guides remain available to download but are excluded from the reuse grant pending separate review.

## Start here

Download the repository with **Code → Download ZIP**, extract it, and keep this folder together. Open [WaterShield.blend](WaterShield.blend) to edit the mesh and camera. EEVEE shows a lightweight preview. For the finished effect, open PowerShell in this folder and render a few stills first.

~~~powershell
$b = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
& $b -b WaterShield.blend --python-exit-code 1 -P Source/render.py -- 1080 757 772 781 798 815 877
~~~

Look in `Output` for p757.png through p877.png at the selected frames. Set the executable path to your own Blender installation. The renderer needs a working GPU context. The production scene was tested on Windows with a GTX 1660 SUPER. Some GPUs may require a uniform buffer for the 144-byte shader parameters.

| File | Use |
|---|---|
| [Source](Source/) | Blender builder, map generators, GLSL, renderer and local encoder |
| [Game/Shield.fbx](Game/Shield.fbx) | Dome with UV0, 3,008 triangles |
| [Game/Crimson.fbx](Game/Crimson.fbx) | Two-triangle card for the incoming energy |
| [Game](Game/) | Nine PNG maps, two URP shaders, HLSL functions and C# driver |
| [Unity setup](Unity_EN.md) · [한국어](Unity_KO.md) | Scene setup and porting limits |

## Render locally

~~~powershell
& $b -b WaterShield.blend --python-exit-code 1 -P Source/render.py -- 360 all
& $b -b --factory-startup --python-exit-code 1 -P Source/encode.py -- proof
& $b -b WaterShield.blend --python-exit-code 1 -P Source/render.py -- 2160 all
& $b -b --factory-startup --python-exit-code 1 -P Source/encode.py -- all
~~~

The first pair creates a 360 × 640 proof. The second creates 900 native 4K frames and silent exports. Allow several GB of free space. Rename Output/Frames before changing the look because existing 4K frames are reused. Running Source/build.py regenerates the blend and FBX files, so use a separate working copy.

Unity runtime behavior and performance remain untested. The game folder omits the presentation floor and camera. It contains starting materials and code for porting the effect, with no ready-made prefab. Videos and audio are excluded. See the [Arcane Shield Asset License](LICENSE.md) before reuse.
