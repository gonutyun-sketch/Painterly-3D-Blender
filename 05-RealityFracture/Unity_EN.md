# Unity 6 URP setup

The Editor stopped at licensing on 6000.6.6f1. This is an independently authored URP 17.6 implementation. Validate the import in a test project first. See [checks](Tests/README.md).

1. Create a Universal 3D project. Import Unity/RealityFracture.unitypackage using Assets → Import Package → Custom Package. Alternatively copy Unity/Assets/RealityFracture plus its sibling .meta into your Assets directory. Preserve all metadata. Use one installation method.
2. Enable Opaque Texture on the active URP asset and check the camera override. SpatialDistortion and FractureShard sample the opaque image. Transparent layers are absent from that copy. No custom Renderer Feature, volume, depth texture or Cinemachine is needed. Set Distortion Strength to zero to skip refraction.
3. Open Assets/RealityFracture/Scenes/RealityFracture_Demo.unity. Press Play. The controller builds the grid, camera, branches, strands and particle system at runtime. Try Replay and Close. Toggle the camera impulse and move the refraction slider. Check Console for missing resources. If imported model root IDs differ, drag the matching FBX files from Meshes into the model fields.
4. Place Prefabs/RealityFracture.prefab at the center of a clear space, scale one. Allow roughly six units above and below it. Face its XY plane toward the camera. The scene-only Demo option supplies the floor and camera. Keep it off in your game.
5. To add an impulse, insert a dedicated empty transform between the camera rig and camera. Attach FractureCameraShake to that transform. Assign it to Camera Offset. Disable Enable Camera Shake or leave the reference empty for a steady view. Other systems should move the parent rig.
6. Turn off Play On Start to trigger manually. With a reference of type Painterly.RealityFracture.RealityFractureController call Play() to restart or Stop() to clear immediately. Playing and Seconds expose progress. Animation uses unscaled delta time.

| Setting | Default | Effect |
| --- | --- | --- |
| Fracture Size / Crack Width | 1 / 1 | Overall scale and slit width |
| Crack Branch Count | 10 | Procedural strips, maximum 18 |
| Opening / Hold / Closing Duration | 3 / 5 / 3 s | Follows the fixed 4 s introduction |
| Shard Count / Separation / Movement Speed | 26 / 1 / 1 | Pooled on demand, maximum 40 |
| Energy Color / Intensity | Violet / 1.3 | Tint and radiance |
| Distortion Strength / Particle Intensity | 0.019 / 1 | Opaque UV shift and emission |
| Camera Shake Intensity | 1 | Master multiplier for the assigned offset |

The core mesh changes width and exposes its UV length. The Blender version independently deforms both banks. Unity reuses one shard and ribbon mesh with varied transforms. ParticleQuad is an optional replacement for the built-in billboard. Profile screen-copy cost and transparent overdraw. Reduce shard count and emission first. Test multiple concurrent instances before shipping.

[License](LICENSE.md) requires credit for covered commercial and personal projects.
