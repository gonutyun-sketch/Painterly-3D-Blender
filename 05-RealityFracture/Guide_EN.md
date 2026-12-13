# Reality Fracture • Artist notes
A six-second spatial tear built with AI assistance.

## Edit and render
1. Extract the entire archive. Open RealityFracture.blend at frame 69. Inspect Plate_00 through Plate_17 in Rupture. Unhide Chasm to see the original footprint. Preserve the names, pivots and UVs.
2. Edit location and quaternion keys in the Dope Sheet. For a new silhouette, edit upper, lower and spine in Source/fracture.py. The banks share 121 stations along the cut. The pose function separates the plates in depth before spreading them apart. Rebuild in a copy to regenerate the geometry and Unity motion. This overwrites the blend, FBXs and Partition.json, including manual edits.
3. Scrub frames 31–33 for the hold, 34 for the initial cut, 58 for rupture, 109 for recoil, 169 for retrieval and 184 for closure. Tune camera.py for camera motion and rift.frag for shading and refraction. The upper panel projects the same animated mesh at a smaller scale.
4. F12 and the viewport show working materials. Use the custom Blender GPU pass for the finished look. Keep Source and the Unity texture folders together. Run from the extracted directory. Rename an existing Revision folder before rerendering because all skips existing PNGs.

~~~powershell
$b = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
# Optional rebuild in a working copy only
# & $b -b --factory-startup -P Source/build.py
& $b -b RealityFracture.blend -P Source/render.py -- 360 all
& $b -b --factory-startup -P Source/encode.py -- proof
& $b -b RealityFracture.blend -P Source/render.py -- 2160 all
& $b -b RealityFracture.blend -P Source/render.py -- 2160 solo
& $b -b --factory-startup -P Source/encode.py -- all
& $b -b --factory-startup -P Source/encode.py -- FINAL_ONLY
python Source/finish.py PREVIEW FINAL_1080x1920 FINAL_4K FINAL_ONLY
~~~

Use Blender 5.2.2 with GPU support and Python 3. For new masks and title art, run Source/maps.py with NumPy, Pillow and the listed Windows fonts. Tests/pixels.py also uses NumPy and Pillow. Rebuild the Unity archive with Source/package.py after changing assets.

## Unity 6 URP target
1. Import Unity/RealityFracture.unitypackage into a test project. Use a URP camera with Opaque Texture enabled so the refraction pass can sample the background.
2. Play Assets/RealityFracture/Scenes/RealityFracture_Demo.unity. The demo creates a camera and ground at runtime. For game use, place Prefabs/RealityFracture.prefab with local −Z facing the viewer.
3. Set Fracture Size, Direction Degrees, Opening Speed, Hold Duration and Recovery Speed. Tune Energy Color, Energy Intensity and Distortion Strength. Start with 18 shards. Lower Shard Count leaves some plates at rest. Assign a dedicated camera child with FractureCameraShake to Camera Offset. Disable Enable Camera Shake for a stable view.
4. Runtime geometry and motion come from Partition.json. Only opaque backgrounds refract. No free particles spawn by default. Particle Intensity controls inner streaks. The optional atlas has 2×2 cells. The film's title, panel layout and bloom passes are exclusive to the Blender renderer. Unity playback and shader compilation remain unverified.
