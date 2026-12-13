# Reality Fracture V2 | Verification

## Film and Blender

- Blender 5.2.2 LTS. Rendered 720-wide tests, adjusted the banks, moved outer pieces inward, reduced distant points and increased wall contrast. Encoded the complete 360 × 640 preview and reviewed 15 decoded samples before the 4K sequence.
- [Frame test](Frames.json) covers all 900 PNGs at 2160 × 3840. Compared adjacent 90 × 160 RGB thumbnails. The largest change occurred at 151, the intended main impulse. The lowest adjacent difference during 301–540 remained positive.
- [Projection](Projection.json) records min/max X then min/max Y in normalized panel coordinates for evaluated meshes at 12 frames. Bounds include degenerate geometry. At 481 the back surface spans about 67% of one panel horizontally. The main opening stayed within each sampled frame. Some tips of the drifting facets cross the panel edge, particularly on the left around 371.
- Checked 900 samples, 15 seconds, H.264 and no audio track for 2160 × 3840, 1080 × 1920 and 360 × 640. Blender VSE decoded 15 samples of the 4K master. The largest sample mean absolute RGB difference versus matching PNGs after resizing to 160 × 284 was 0.601 or less on a 0–255 scale. Visual review used sampled frames and crops. No physical phone playback test.
- F12 shows staging materials. The GPU script reads the evaluated scene and requires a compatible graphics context. Blender warned about 176-byte push constants exceeding the 128-byte minimum supported by some devices.

## Unity 6

- [Mesh results](FBX.json) are from Blender reimports of five individual files, including pivots, scale, UV layers, material names and triangle counts. Engine imports may vary.
- Three V2 C# sources compiled together outside the Editor with Roslyn against the installed Unity 6000.6.6f1 assemblies. Verified 36 unique asset and folder IDs, 42 GUID references and archive byte equality. Checked the [ten semantic slots](References.json) on both the prefab and demo. Checked all six material-to-shader names. These static checks do not resolve importer-generated local IDs.
- Batch project creation stalled during repeated licensing service connection failures. Package registry access also returned EACCES. Stopped the test process. Package YAML and archive were assembled outside the Editor. Import, shader compilation, Play Mode, URP rendering, on-device performance and coexistence in a running V1 project remain unverified.
- To validate in the Editor, check the Console after import, open the demo, replay and interrupt the effect, test distortion and impulse toggles, then test a build with the target renderer.
