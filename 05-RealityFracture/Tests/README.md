# Verification log

## Blender and film

- Blender 5.2.2 LTS. Generated animated mesh groups with shape keys. Tested representative frames at 540 and 720 pixels wide. Adjusted tip convergence, the prominence of the inside edge, shard spacing and the strength of the violet filaments. Rendered the 360 × 640 full preview before the 2160 × 3840 sequence.
- [Image checks](Frames.json) cover all 900 native PNG files, including header, end marker and decoding. Absolute RGB differences were measured on 90 × 160 thumbnails. The main change peaked at frame 241. During frames 421–600 the lowest adjacent-frame difference was positive. First and last thumbnails matched. The title is composited at fixed UVs. Background values can change under it.
- [FBX measurements](FBX.json) come from reimporting all five meshes into clean Blender scenes. Each has a UV layer. Imported vertex counts in a game engine may differ.
- The GPU shader uses 176 bytes of push constants. Blender warned that some backends guarantee only 128. Test locally before a long render. F12 uses simpler staging materials. The GPU pass produces the final art.
- Verified H.264, 900 samples, 15 seconds and no audio track in the 2160 x 3840, 1080 x 1920 and 360 x 640 encodes. Decoded 14 master frames through Blender VSE. The largest mean absolute RGB difference against the source PNGs after resizing to 144 x 256 was 0.683 or less on a 0-255 scale.
- Visual review used selected frames and crops. No physical mobile device testing.

## Unity

- Target installation was Unity 6000.6.6f1, Universal RP 17.6.0. Compiled three scripts together with the installed Roslyn compiler, UnityEngine and framework references outside the Editor.
- Built the package from 36 asset and folder records. Verified unique GUIDs, 42 serialized GUID references and byte equality of archived assets. Those checks do not resolve importer-generated local file IDs.
- Editor creation stopped with exit 198, no valid license. Package import, ShaderLab/HLSL compilation, Play Mode, rendering order on hardware, standalone builds and performance remain unverified.
- Suggested acceptance test in a scratch URP project: check Console, open the demo, replay twice, interrupt with Close, toggle shake, disable distortion, vary shard and branch counts and check the effect clears after 15 s. Inspect transparent overlaps and profile fill rate on target hardware.
