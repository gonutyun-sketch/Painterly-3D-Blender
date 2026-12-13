# REALITY FRACTURE · Stylized Game VFX 002

A fine fault tears open in empty space. The grid bends, violet energy leaks through the edges, and fragments of the view drift apart. Both panels share geometry and camera motion.

![Left, mesh construction. Right, the open fracture. Frame 481.](Screenshots/481.jpg)

| Resource | Start here |
| --- | --- |
| Blender 5.2.2 | [Editable scene](RealityFracture.blend) · [GPU rendering scripts](Source/) · [Portrait still](Preview.jpg) |
| Workshop | [English](Guide_EN.md) · [한국어](Guide_KO.md) · [Illustrated PDF](RealityFracture_Guide.pdf) |
| Unity 6 URP | [Package](Unity/RealityFracture.unitypackage) · [Assets](Unity/Assets/RealityFracture/) · [Setup](Unity_EN.md) · [설치](Unity_KO.md) |
| Validation | [Checks and limits](Tests/README.md) · [Mesh statistics](Tests/FBX.json) |
| Reuse | [Asset license v1.0](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md) |

Download the directory for the complete workflow. The Blender scene stores editable shape keys and camera curves. F12 shows the staging scene. Use Source/render.py for the split-screen artwork. Movies are distributed separately.

**Unity validation** — The C# sources passed a standalone compile against the installed Unity assemblies. Editor licensing blocked import, shader and Play Mode checks. Test in a disposable project before integration.

AI assisted scripting, shader iteration and documentation. The listed assets are free for credited commercial game use. Paid standalone resale is prohibited.
