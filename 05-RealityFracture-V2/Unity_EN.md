# Reality Fracture V2 | Unity 6 URP

Use a disposable Universal 3D project for the first import. Editor licensing failed and the package registry was unreachable during production. The implementation targets 6000.6.6f1 and URP 17.6.0. [Validation report](Tests/README.md)

1. In Assets → Import Package → Custom Package choose Unity/RealityFracture_V2.unitypackage. Alternatively copy Unity/Assets/RealityFractureV2 and its sibling .meta into Assets. Pick one route. V2 has distinct asset GUIDs, shader paths and a separate C# namespace.
2. Enable Opaque Texture on the active URP asset and check the camera override. No custom Renderer Feature or depth texture is required. The screen sample omits transparent objects. Use zero Distortion Strength to skip the color copy in the shaders.
3. Open Assets/RealityFractureV2/Scenes/RealityFracture_V2_Demo.unity and press Play. Test Replay and Close, then toggle impulses. The controller builds the stage, camera and particles during play. Check Console and verify the imported FBX roots against [the reference list](Tests/References.json).
4. Place Prefabs/RealityFracture_V2.prefab with unit scale. Allow six units of space above and below. Aim local XY toward the camera. Keep Demo off in the game. Clear Play On Start and use Play() and Stop() on Painterly.RealityFractureV2.RealityFractureController to restart or clear. The timing uses unscaled seconds.
5. Insert a dedicated offset transform between the camera rig and camera. Add FractureCameraShake there and assign Camera Offset. To remove impulses, disable Enable Camera Shake or leave the reference empty. Use Camera Shake Intensity for strength.

| Inspector | Default |
| --- | --- |
| Fracture Size / Crack Width / Crack Branch Count | 1 / 1 / 9 |
| Opening / Hold / Closing | 2.5 / 6 / 4 seconds after the 2.5 s introduction |
| Shard Count / Separation / Movement Speed | 11 / 1 / 1 |
| Energy Color / Intensity | muted violet / 1 |
| Distortion Strength / Particle Intensity | 0.039 / 1 |

The Blender film deforms each bank and uses varied polygon outlines. Unity scales one core, reuses a pentagon with varied transforms, and generates smaller strips for branching. EnergyRibbon.fbx carries mist. The Unity refraction path reads the opaque buffer, so it cannot reproduce every layer of the film. Profile transparent overdraw, shard count and screen-copy costs before shipping.

Credit and commercial use follow [the project license](LICENSE.md).
