# Arcane Shield · Unity URP setup

[Blender workshop](Guide_EN.md) · [Game files](Game/) · [한국어](Unity_KO.md)

**Test status:** The FBX files were reimported into Blender. Unity compilation, Play Mode and device performance remain untested. Start in a separate Unity 6 URP scene.

## 1. Import the meshes and masks

Copy [Game](Game/) into your project's Assets folder. Keep both shader files beside `WaterShield.hlsl` so their local includes resolve.

1. Place **Shield.fbx** at the origin. Look for a diameter of 4 units, a height of 2 and a pivot at the center of the base. The mesh has 3,008 triangles.
2. Check that the mesh's **local +Y** points upward. If necessary, try Bake Axis Conversion at import. Rotating a parent alone leaves the local coordinates unchanged. UV0.y should run from 0 at the ground to 1 at the crown. Preserve the UV seam.
3. Turn off sRGB for the data maps. Start with bilinear filtering, mipmaps and no compression. Compare the small runes again after selecting platform compression.

| Map | Wrap | Purpose |
|---|---|---|
| Energy, Noise | Repeat | Painted strokes and variation |
| Seal, Spark | Clamp | Ground channels and particle shapes |
| Crimson | Clamp | Core, spiral and trail on the incoming card |
| Hex, Shock, Fresnel | Clamp | Optional alternatives to procedural calculations |
| Shield_UV | Clamp | UV inspection |

## 2. Assemble the scene

Create an empty parent at the origin. Place the dome and a horizontal **4.744 × 4.744** quad under it. Center the quad at **(0, 0.002, 0)** so the seal sits just above a flat ground surface.

| Renderer | Shader | Inspector assignments |
|---|---|---|
| Dome | Water Shield/Dome | Energy RGB → Energy.png, Noise → Noise.png |
| Ground quad | Water Shield/Seal | Seal RGB → Seal.png |

Disable shadow casting on both renderers. Start with low bloom. The bright ring should meet the dome at its base. For sloped terrain, consider a projected decal.

Attach [WaterShieldDriver](Game/WaterShieldDriver.cs) to the parent. Drag each child Renderer into **Dome** and **Seal**. Clear **Start Active** to watch the rising edge on enable.

## 3. Trigger a test pulse

Save this optional example as `WaterShieldTest.cs`, attach it to the same parent and press Play. Assign the two renderers first.

~~~csharp
using System.Collections;
using UnityEngine;

[RequireComponent(typeof(WaterShieldDriver))]
public class WaterShieldTest : MonoBehaviour
{
    IEnumerator Start()
    {
        var shield = GetComponent<WaterShieldDriver>();
        if (!shield.dome || !shield.seal) yield break;
        shield.RaiseShield();
        yield return new WaitForSeconds(2.5f);
        Vector3 point = shield.dome.transform.TransformPoint(
            new Vector3(1.2f, 1.6f, 0f));
        shield.Pulse(point);
        yield return new WaitForSeconds(2f);
        shield.LowerShield();
    }
}
~~~

The local point is exactly two units from the center. TransformPoint converts it to the world position expected by Pulse. A new pulse replaces the previous wave. The driver ignores points below the base and pulses during shutdown. Allow about 2.12 seconds after LowerShield before returning the object to a pool.

## 4. Add light and fragments

Connect a dedicated teal Point Light to **Impact Light**. Try range 3 with shadows off. For **Burst**, use a Particle System with Play On Awake and continuous Emission disabled. The driver emits 24 particles per pulse.

| Setting | Starting value |
|---|---|
| Simulation Space | World |
| Shape | Cone, 65° |
| Lifetime | 0.34–1.17 seconds |
| Start Speed | 0.8–2.5 |
| Start Size | 0.025–0.08 |
| Fade | Reduce size and alpha to zero over lifetime |

Use the green channel of Spark.png for the bright core. **Crimson.fbx** is a separate two-triangle card. Face it toward the camera and lead with V=0. Tint Crimson.png's R channel white, G orange and B dark red. Add the contributions in a transparent unlit material. Animate the approach separately. At contact, compress the length to 38% and widen it to 158% over 82 ms, then fade it between 0.20 and 0.42 seconds.

## 5. Optional Shader Graph rebuild

Use an Unlit Graph with transparent surface, additive blending, both faces and depth writes off. Set a Custom Function node to File, Float precision, [WaterShield.hlsl](Game/WaterShield.hlsl), name `WaterShield`. Match the port types and order to `WaterShield_float`.

| Input | Supply |
|---|---|
| LocalDir, HitDir | Object-space position and normalized local hit direction |
| Height01 | UV0.y |
| Clock, HitAge | Activation time and seconds since contact. Use 5 for an idle hit age. |
| Noise | Noise.r in the fragment stage. Use 0.5 or explicit LOD sampling in the vertex stage. |
| Facing | Dot product of normalized world normal and view direction |

Multiply the original object-space position by **1 + Displacement**. In the fragment stage, combine Rim with the brush mask, multiply the body by Visibility and add Wave, Cells and Edge. Use `WaterRing` to obtain the three rotated seal UVs. Sample a different RGB channel at each UV.

The presentation grid, orbit camera, inner Echo layer and Blender post-processing stay outside the game assets. Recreate curved fragment paths separately if needed. Compare overdraw in Frame Debugger and GPU cost at different screen sizes before shipping. AI assisted with this guide and sample code.
