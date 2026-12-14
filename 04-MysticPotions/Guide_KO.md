# Mystic Potions — 제작 가이드

**Painterly Fantasy Collection · Blender 5.2 LTS · EEVEE**
Painterly 3D / gonutyun-sketch

이 가이드는 `MysticPotions.blend` 장면의 제작 과정을 설명합니다. 다섯 개의 물약 병에 실제 두께를 가진 유리, 잘라 낸 액체 볼륨, 감쇠 스프링 출렁임, 페인터리 Shader Nodes, 물약별 마법 효과를 적용했습니다. 이 장면은 스크립트로 생성한 Blender 시네마틱 아트워크이며, **게임용 에셋이 아닙니다.** LOD, 텍스처 베이크, 엔진 익스포트가 없고, Unity를 비롯한 어떤 게임 엔진에서도 검증하지 않았습니다.

이 문서의 이미지는 모두 실제 장면에서 가져왔습니다.
- 렌더 이미지: 배포 영상의 프레임
- 뷰포트·와이어프레임 이미지: Blender OpenGL 뷰포트 실제 캡처
- 노드 이미지: Blender 에디터를 직접 찍은 스크린샷

---

## 1. 소개와 아트 디렉션

목표는 디지털 페인팅처럼 보이는 물약 정물화입니다. 그러면서도 빛, 유리, 액체 움직임이 모두 실제로 배치되고 애니메이션되는 3D 장면이어야 합니다.

- **룩.** 모든 표면은 셰이더가 "칠합니다".
  - 조명을 명도로 측정한 뒤, 직접 고른 4가지 색과 부드러운 단계로 양자화합니다.
  - 단계 경계는 표면에 고정된 비등방성 붓 터치 노이즈로 흐트러뜨립니다.
  - 하이라이트는 세로로 긴 사각 에어리어 라이트에서 나오므로 점이 아니라 긴 붓 자국처럼 보입니다.
- **팔레트.** 배경은 따뜻하고 대비가 낮은 엄버 사이클로라마입니다. 물약마다 5색 팔레트(deep / main / light / metal / highlight)를 씁니다.
- **움직임.** 잔잔한 흔들림, 병을 차례로 톡 치는 순간, 늦게 따라오며 가라앉는 액체, 느린 마법 효과로 구성됩니다. 모든 주기가 20초를 나누어떨어지게 하므로 영상이 루프됩니다.

![최종 컬렉션, 1150 프레임](Screenshots/stage_1150_final_collection.png)

| 물약 | Deep | Main | Light | Metal | Highlight |
| --- | --- | --- | --- | --- | --- |
| Vitality | #651D32 | #BC3549 | #EF786A | #C7A16A | #FFE0B0 |
| Mana | #183255 | #356FBB | #79C6EC | #B5C9D1 | #E5F7FF |
| Venom | #173C36 | #33866D | #9DCB79 | #374841 | #D7EDAD |
| Frost | #244563 | #79B9D6 | #C7E8EF | #B3C9D6 | #F4FBFF |
| Arcane | #31244E | #7655A4 | #B27EC8 | #C8AC79 | #FFF0DA |

## 2. 다섯 가지 형태

모든 병은 선반(lathe) 프로파일(반지름, 높이)로 만듭니다. 일부 병은 정점별 함수로 원형 단면을 다른 모양으로 바꿉니다.

| 물약 | 형태 | 유리 벽 / 바닥 두께 | 회전 분할 | 부속물 |
| --- | --- | --- | --- | --- |
| Vitality | 둥글고 묵직한 플라스크 | 3.5 mm / 10 mm | 48 | 금색 목 장식, 코르크, 새싹 메달 |
| Mana | 길쭉한 물방울 | 3.0 mm / 9 mm | 48 | 은색 나선 와이어, 구슬, 유리 장식 |
| Venom | 낮고 비대칭인 7각 몸체 | 4.5 mm / 20 mm | 42 | 어두운 금속 7각 클램프, 스트랩, 리벳, 코르크 |
| Frost | 각진 크리스털 (8각 반각기둥) | 3.5 mm / 12 mm | 8 | 은색 8각 밴드, 프롱, 크리스털 마개 |
| Arcane | 금색 받침 위의 구 | 3.0 mm / 8 mm | 56 | 기울어진 궤도 링, 스터드, 크리스털 마개 |

![Vitality: 정면, 측면, 클레이](Screenshots/potion_01_Vitality_front_side_clay.png)
![Mana: 정면, 측면, 클레이](Screenshots/potion_02_Mana_front_side_clay.png)
![Venom: 정면, 측면, 클레이](Screenshots/potion_03_Venom_front_side_clay.png)
![Frost: 정면, 측면, 클레이](Screenshots/potion_04_Frost_front_side_clay.png)
![Arcane: 정면, 측면, 클레이](Screenshots/potion_05_Arcane_front_side_clay.png)

전체 비교 시트(정면, 측면, 3/4, 클레이, 실루엣)는 `Screenshots/design_comparison_front_side_34_clay_silhouette.png`에 있습니다.

## 3. 절차적 모델링

모든 지오메트리는 `Source/build_potions.py`가 `Source/dm_mesh.py`의 헬퍼로 생성합니다. 스컬프트하거나 외부에서 가져온 모델은 없습니다.

1. **프로파일.** 바닥 중심축에서 입구까지의 `(r, z)` 점 목록입니다. Catmull-Rom(`catmull`)으로 부드럽게 만듭니다.
2. **선반 회전.** `lathe(name, profile, segs, vfun, ang_off, tri, smooth, sharp_angle, mat)`가 프로파일을 회전시킵니다.
   - 축 위의 점(r = 0)은 극 정점 하나가 되므로 겹치는 정점 없이 메시가 닫힙니다.
   - UV는 호 길이로 배치합니다(U는 둘레, V는 프로파일 방향). 이 UV를 나중에 붓 터치가 사용합니다.
3. **형태 함수.** `vfun(theta, r, z)`는 각도에 따라 반지름을 바꿉니다.
   - Venom의 `venom_vfun`: 원을 7각형으로 바꾸고 어깨를 기울입니다.
   - Frost: 8분할, 플랫 셰이딩, 프로파일 태그별로 번갈아 바뀌는 `ang_off`로 크리스털 면을 만듭니다.
4. **부속물.** 금속 부품은 다음 함수로 만듭니다.
   - `sweep`: 경로를 따라 단면을 밀어 냄
   - `band_section`
   - `wrap_on_lathe`: 지정한 높이에서 병 표면을 감싸는 밴드
   - `extrude_polygon`

   예를 들어 Vitality 목 장식은 `hug_band(outer, 0.1245, 0.1318, 0.0022)`입니다.
5. **정리.** `build_mesh`가 다음을 처리합니다.
   - 중복 정점 병합
   - 퇴화 면 제거
   - 노멀 재계산
   - 지정 각도 이상의 엣지를 샤프로 표시

![다섯 병의 실제 뷰포트 와이어프레임](Screenshots/viewport_wireframe_topology.png)

## 4. 실제 유리 두께

유리는 한 겹의 면이 아니라 닫힌 솔리드입니다. `glass_profile(outer, t, tb)`는 바깥 프로파일을 벽 두께 `t`만큼 안쪽으로 오프셋하고, 바닥은 더 두꺼운 `tb`를 씁니다. 반환값은 두 가지입니다.

- **전체 프로파일**: 바깥 벽을 따라 올라가 입구를 돌아 안쪽 벽으로 내려옵니다.
- **안쪽 프로파일**: 바닥에서 위까지의 내부 공간 벽입니다.

전체 프로파일을 회전시키면 물샐 틈 없는 유리 껍질이 됩니다. 모든 유리 메시에서 non-manifold 엣지가 0개임을 확인했습니다.

벽이 실제 두께를 가지므로 입구, 바닥, 실루엣 가장자리에 더 두꺼운 유리색 띠가 보입니다. 셰이더는 여기에 시야각 기반 가장자리 색조를 더합니다.

## 5. Geometry Nodes 불리언 액체

액체는 내부 공간을 채우는 닫힌 볼륨에서 시작합니다.

1. **내부 볼륨.** `cavity_profile(inner_up, 0.0007, z_top)`이 안쪽 벽을 0.7 mm 줄여 액체가 유리에 닿지 않게 하고(z-fighting 방지), 위를 닫습니다.
2. **커터.** 숨겨진 박스 오브젝트 `<Name>_LiquidSurface`의 윗면이 액체 표면입니다.
   - 박스 범위: x/y ±0.25 m, z −0.5~0 m
   - 박스를 움직이거나 회전하면 수면이 움직이고 기울어집니다.
3. **교차.** Geometry Nodes 그룹 **DM_LiquidCut**이 내부 볼륨과 커터를 교차합니다.
   - Object Info: Relative
   - Mesh Boolean: Intersect, Manifold 솔버
   - Set Material

![Geometry Node 에디터의 DM_LiquidCut](Screenshots/geonodes_liquidcut.png)

결과는 평평하고 기울어지는 윗면을 가진 닫힌 액체 볼륨입니다. 윗면도 같은 페인터리 재질로 칠해집니다.

## 6. 감쇠 스프링 출렁임

수면은 병에 딱 붙어 움직이지 않습니다. `build_potions.py`의 `simulate_slosh`가 물약마다, 기울기 축마다 감쇠 스프링을 베이크합니다.

```
a_bottle = (θ[f+1] − 2θ[f] + θ[f−1]) / dt²          # 병의 각가속도
acc      = −ω0²·w − 2ζω0·v − gain·a_bottle
v += acc·dt ;  w += v·dt                             # 반암시적 오일러, dt = 1/60 s
ω0 = 2π·1.7 Hz,  ζ = 0.12,  gain = 1.4
```

- **병 움직임.** θ는 `fcurve.evaluate`로 읽습니다. 두 가지가 합쳐진 값입니다.
  - 잔잔한 흔들림: 가산 사인 F-커브 모디파이어(1200 프레임당 정수 주기)
  - "톡" 치기: 732, 770, 808, 846, 884 프레임에 한 병씩 넣은 키
- **루프.** 1200 프레임 루프를 3번 시뮬레이션하고 마지막 회차만 씁니다. 그때는 스프링이 안정되어 있으므로 1199 프레임이 0 프레임으로 자연스럽게 이어집니다.
- **키프레임.** 커터에 매 프레임 키를 넣습니다.
  - 위치 = 병 루트 + R(θ)·(0, 0, 채움 높이): 기울어진 병 안에 액체가 머뭅니다.
  - 회전 = 스프링 각도 w
- **크기.** 수면 기울기 최대값은 약 5~7°이고, Vitality는 ±6.3°입니다.

![병 기울기와 베이크된 수면 기울기 (Vitality)](Screenshots/slosh_curve_vitality.svg)

![732~776 프레임: 톡 친 뒤 액체가 가라앉는 모습](Screenshots/slosh_strip_vitality_f732-776.png)

## 7. 페인터리 Shader Nodes

칠해지는 모든 재질은 같은 흐름을 따릅니다.

1. **명도.** Diffuse BSDF(광택 부분은 Glossy 추가) → Shader to RGB → RGB to BW. 그 점이 얼마나 밝게 비춰지는지를 나타내는 스칼라입니다.
2. **흐트러뜨리기.** DM_Strokes의 붓 터치 값을 stroke amount만큼 더합니다.
3. **색 단계.** DM_PaintBands가 값을 4색(dark, mid, light, top)에 매핑합니다. 단계 위치 3개와 softness를 쓰며, smooth-step Map Range와 색 Mix 노드로 구성됩니다.
4. **출력.** 칠한 색의 Emission입니다. 유리와 액체는 계산한 알파로 Emission과 Transparent BSDF를 섞습니다.

![DM_PaintBands 노드 그룹](Screenshots/nodes_group_paintbands.png)
![Vitality_Liquid 재질](Screenshots/nodes_vitality_liquid.png)
![Mana_Glass 재질](Screenshots/nodes_mana_glass.png)

**유리 재질**에는 다음이 추가됩니다.
- 시야각 기반 가장자리 색
- Glossy BSDF(roughness 0.07)의 스펙큘러를 0.50~0.54로 임계 처리한 띠. 하이라이트가 경계가 또렷한 붓 자국처럼 보입니다.
- 낮은 기본 알파(약 0.05). 실루엣 가장자리로 갈수록 높아집니다.
- Frost 전용 서리 층: Voronoi distance-to-edge와 10초 주기로 "숨 쉬는" 임계값

**액체 재질**은 위쪽과 비스듬한 각도에서 밝아지고, 광택 반짝임과 더 밝은 윗면 광택이 있습니다.

**장면 드라이버.** 장면 커스텀 프로퍼티를 View Layer 타입 Attribute 노드로 읽습니다.
- `dm_paint`: 불규칙한 노이즈 경계를 따라 기본 재질(0)에서 칠한 재질(1)로 바뀝니다. 영상의 페인터리 전환 구간에 쓰입니다.
- `dm_time`: 선형으로 키를 넣은 초 단위 시간입니다. 시간 기반 효과를 모두 구동합니다.

## 8. UV·오브젝트 공간 붓 터치

DM_Strokes는 비등방성 붓 터치 값을 만듭니다.

- 비균일 스케일(예: (70, 70, 240))과 회전을 준 Mapping 노드가 4D Noise를 결 방향으로 늘립니다.
- 더 고운 두 번째 노이즈를 `Fine`으로 섞고, `Distortion`으로 곧은 경계를 깨뜨립니다.
- 노이즈의 4번째 차원은 재질별 **시드**입니다. 시간에 따라 변하지 않으므로 붓 터치가 끓거나 깜빡이지 않습니다. 같은 패턴을 쓰는 재질도 없습니다.

![DM_Strokes 노드 그룹](Screenshots/nodes_group_strokes.png)

입력 좌표는 재질마다 고릅니다(`stroke_field`).

- **UV**: 병 둘레와 길이 방향을 따릅니다. 금속, 밴드에 씁니다.
- **Object**: 오브젝트에 고정되어 함께 움직입니다. 유리, 액체, 코르크에 씁니다.
- **Polar**: 병 축 둘레의 각도와 높이입니다. 소용돌이 액체에 씁니다.

붓 터치가 화면 공간이 아니라 표면·오브젝트 공간에 있으므로 카메라가 움직여도 지오메트리에 붙어 있습니다. 화면 공간 페인터리 필터와 가장 크게 다른 점입니다.

## 9. 물약별 마법 애니메이션

마법 효과는 Geometry Nodes 그룹 **DM_Motes**입니다.

- 점마다 phase, rise, swirl, size 속성을 가진 포인트 클라우드입니다.
- Scene Time이 움직임을 구동합니다. 각 점이 루프 안에서 올라가고, 나선을 그리고, 사라집니다.
- Instance on Points가 각 점에 작은 원형 메시(거품, 빛 입자, 얼음 조각, 별)를 배치합니다. 원형 메시는 z = −5 m에 두고 렌더에서 숨깁니다.

| 물약 | 효과 | 구동 |
| --- | --- | --- |
| Vitality | 액체에서 올라오는 따뜻한 빛 입자, 액체 "pulse" | DM_Motes, `fx='pulse'` |
| Mana | 해류 리본 2개(스크롤되는 점선 재질의 나선 스트립, 20초에 1바퀴), 불꽃, "flow" 액체 | 회전 Cycles F-커브 모디파이어, `dm_time` |
| Venom | 초록 액체 속에서 올라오는 거품, 액체 "swirl" | DM_Motes |
| Frost | 얼음 조각, 유리의 숨 쉬는 서리, 액체 "shimmer" | DM_Motes, 서리 층 |
| Arcane | 서로 다른 속도(루프당 3/2/1바퀴)로 도는 별 나선, "nebula" 액체 | DM_Motes |

![DM_Motes Geometry Nodes](Screenshots/geonodes_motes.png)
![Venom_Bubbles 모디파이어 패널](Screenshots/props_modifiers_bubbles.png)

다섯 효과는 서로 다른 프레임(720, 738, 756, 774, 792)에서 시작하고 주기도 달라서 동기화되지 않습니다.

## 10. 색과 병 형태 바꾸기

**색**
1. `Source/build_potions.py` 상단의 `PAL` 표(deep / main / light / metal / hi)를 수정합니다.
2. 빌드 스크립트를 다시 실행합니다.

```
blender -b --factory-startup --python Source/build_potions.py -- <절대 경로>/MysticPotions.blend
```

`.blend`에서 재질 하나만 바꾸려면, 재질을 열고 DM_PaintBands 그룹 노드를 선택해 Color 0~3과 Step 1~3을 바꿉니다.

**형태**

`build_potions.py`에는 물약마다 `outer` 프로파일 목록을 가진 함수가 있습니다.
- 점을 옮기면 실루엣이 바뀌고, 유리 벽·내부 공간·액체가 자동으로 따라옵니다.
- `z_cav_top`과 `z_fill`로 내부 공간 윗면과 액면 높이를 정합니다.
- `venom_vfun` 같은 형태 함수를 바꾸면 단면이 바뀝니다.

바꾼 뒤 다시 빌드하면 새 병 움직임으로 출렁임이 다시 베이크됩니다.

**붓 터치**

재질의 `stroke=dict(space, scale, seed, rot, fine, dist)`를 수정합니다.
- scale 값이 클수록 붓 터치가 고와집니다.
- `stroke_amt`를 낮추면 색 단계가 매끄러워집니다.

## 11. 조명과 카메라

RECTANGLE 에어리어 라이트 4개를 씁니다. 각각 size·0.35 × size·1.6 크기의 소프트 박스라서 하이라이트가 길게 나옵니다.

| 라이트 | 색 | 출력 | 위치 (m) | 크기 |
| --- | --- | --- | --- | --- |
| Key | #FFE3C4 | 20 W | (−0.60, −0.65, 0.80) | 0.70 |
| Side | #FFF3E2 | 8 W | (0.75, −0.15, 0.35) | 0.35 |
| Fill | #B9CCF5 | 5 W | (0.45, −0.85, 0.25) | 1.20 |
| Rim | #FFE6CC | 12 W | (0.15, 0.75, 0.55) | 0.35 |

- 월드 색은 #6A5A4E, 강도 0.22이며 View Transform은 Standard입니다.
- 카메라는 35 mm, 세로 센서 맞춤이고 엠프티를 추적합니다. 디테일 샷은 45 mm입니다.
- 카메라 키는 구간 경계마다 컷되고, 마지막 키가 0 프레임 자세로 돌아와 루프가 닫힙니다.

![키 라이트 속성](Screenshots/props_key_light.png)

## 12. 실제 Blender 뷰포트 과정

영상의 제작 과정 구간은 목업이 아니라 실제 Blender입니다.

- **108~389 프레임**은 `bpy.ops.render.opengl(view_context=True)`로 장면 카메라에서 Blender 3D 뷰포트를 캡처한 것입니다(`Source/capture_viewport.py`).
- 뷰포트 설정: Solid 셰이딩, Studio 라이트, 균일한 회색, 바닥 그리드, X/Y 축. 252 프레임부터 와이어프레임 오버레이를 켭니다.

![실제 Blender 뷰포트: 회색 기본 지오메트리, 그리드, 축 (180 프레임)](Screenshots/stage_0180_base_geometry.png)
![실제 Blender 뷰포트: 와이어프레임 토폴로지 (300 프레임)](Screenshots/stage_0300_topology.png)

| 시간 | 프레임 | 구간 | 출처 |
| --- | --- | --- | --- |
| 0~1.8초 | 0~107 | 훅: 완성된 페인터리 컬렉션 | EEVEE |
| 1.8~4.2초 | 108~251 | 회색 기본 지오메트리, 그리드, 축 | Blender 뷰포트 |
| 4.2~6.5초 | 252~389 | 와이어프레임 토폴로지 | Blender 뷰포트 |
| 6.5~9초 | 390~539 | 기본(칠하기 전) 재질 | EEVEE, `dm_paint = 0` |
| 9~12초 | 540~719 | 페인터리 변환 | EEVEE, `dm_paint` 0 → 1 |
| 12~15.5초 | 720~929 | 살아 있는 물약: 톡, 출렁임, 효과 | EEVEE |
| 15.5~18.2초 | 930~1091 | 디테일 샷, Arcane 강조 | EEVEE, 45 mm |
| 18.2~20초 | 1092~1199 | 최종 컬렉션, 0 프레임으로 루프 | EEVEE |

![기본 재질 (450 프레임)](Screenshots/stage_0450_base_materials.png)
![페인터리 전환 중 (640 프레임)](Screenshots/stage_0640_painterly_transition.png)
![디테일 샷 (1000 프레임)](Screenshots/stage_1000_cinematic_detail.png)

## 13. EEVEE 렌더와 영상 출력

![렌더 속성](Screenshots/props_render.png)

| 항목 | 값 |
| --- | --- |
| 엔진 | EEVEE (Blender 5.2.2 LTS) |
| GPU | NVIDIA GTX 1660 SUPER 6 GB |
| 배포 해상도 | **540 × 960 (9:16), 네이티브 렌더.** 업스케일하지 않았습니다. |
| 프레임 샘플 수 | 64 (`.blend` 기본값은 48) |
| 프레임레이트 / 길이 | 60 fps, 1200 프레임, 20.0초 |
| 렌더 시간 | 540 × 960 기준 프레임당 약 6~10초 |
| 투명 처리 | 유리와 액체에 Dithered(확률적) 방식 |
| 인코딩 | Blender 내장 FFmpeg: H.264 High 프로파일, yuv420p, 품질 "High", GOP 60, 오디오 트랙 없음 |
| Fast Start | `Source/mp4_tool.py faststart`로 `moov`를 `mdat` 앞으로 이동 |

재현 방법:

```
blender -b MysticPotions.blend --python Source/render_frames.py -- <frames_dir> 540 960 64 0:107 390:1199
blender MysticPotions.blend --python Source/capture_viewport.py -- <frames_dir> <out_dir> 540 960
blender -b --factory-startup --python Source/assemble_video.py -- <frames_dir> <out.mp4> 540 960 60
python Source/mp4_tool.py faststart <out.mp4> <out_faststart.mp4>
```

`capture_viewport.py`는 실제 뷰포트를 쓰므로 Blender 창이 필요합니다(`-b` 불가).

공개 영상은 실제 렌더 해상도인 540 × 960입니다. 네이티브 2160 × 3840 렌더도 시험했지만(32 샘플에서 프레임당 약 30초, 1200 프레임에 약 10시간) 이번 배포에서는 제작하지 않았습니다. 업스케일 영상을 고해상도로 표시하지 않습니다.

## 14. 알려진 문제와 해결

| 문제 | 원인 | 상태 / 해결 |
| --- | --- | --- |
| 유리에 프레임마다 보이는 미세한 입자 | Dithered 투명 처리는 확률적입니다. 64 샘플에서는 겹친 유리 층이 완전히 수렴하지 않습니다. | 배포 영상에서 **미해결**. 해결책: EEVEE 샘플 수를 높이거나 유리 재질을 `surface_render_method = 'BLENDED'`로 바꿉니다. 시험 결과 입자가 사라졌지만 이번 배포에서는 렌더하지 않았습니다. |
| 일부 샷에서 Mana와 Frost가 앞 병에 일부 가려짐 | 구도와 카메라 키 | 배포 영상에서 **미해결**. Arcane·Frost를 높은 받침에 올리고 카메라를 높이는 안을 시험했지만 렌더하지 않았습니다. |
| Venom 액체의 붓 터치가 거침 | 작고 어두운 액체에 큰 stroke 스케일과 왜곡 | **미해결**. `stroke_amt`를 낮추고 붓 터치를 크게 하는 안을 시험했지만 렌더하지 않았습니다. |
| 수면이 유리를 뚫고 나옴 | 액체가 벽에 닿음 | **해결**: 내부 볼륨을 0.7 mm 줄임 |
| 둥글고 얼룩진 하이라이트 | 원형 에어리어 라이트 | **해결**: 세로로 긴 사각 소프트 박스와 임계 처리한 Glossy |
| Blender 5.x에서 GN 모디파이어 입력 설정 불가 | API 변경 | **해결**: `getattr(mod.properties.inputs, ident).value = v` (`Source/dm_nodes_geo.py`) |
| `.blend`에 로컬 폴더 경로 저장됨 | 창 관리자·파일 브라우저 UI 데이터가 함께 저장됨 | **해결**: 데이터 블록만 쓰는 `Source/export_clean_blend.py`로 배포 파일을 저장했습니다. 재검사에서 경로가 없었고, 다시 렌더한 결과가 원본 프레임과 픽셀 단위로 같습니다. |
| 일부 프레임에서 Arcane_Liquid에 퇴화 면 1개 | 비스듬한 각도의 불리언 교차 | 외관상 문제 없음 |

## 15. 라이선스와 재사용 범위

- `MysticPotions.blend`와 `Source/`의 Python 스크립트는 **Mystic Potions Asset License v1.0**(`LICENSE.md`)을 따릅니다. 출처 표기를 조건으로 개인·상업적 사용, 수정, 무료 재배포가 가능하며, 에셋 자체의 단독 유료 판매는 금지됩니다.
- 이 가이드, PDF, 미리보기 이미지, 영상에는 이 라이선스가 적용되지 않습니다(`LICENSE.md` §1 참고).
- 도구로 사용한 제3자 소프트웨어는 `THIRD_PARTY_NOTICES.md`에 있고, 권리 검사 결과는 `LICENSE_AUDIT_REPORT.md`에 있습니다.
- 이 프로젝트는 제작자의 아트 디렉션과 검토 아래 AI의 도움(스크립트, 셰이더 구성, 문서 작성)을 받아 만들었습니다.

출처 표기:

Mystic Potions — Painterly 3D / gonutyun-sketch
https://github.com/gonutyun-sketch/Painterly-3D-Blender/tree/main/04-MysticPotions
