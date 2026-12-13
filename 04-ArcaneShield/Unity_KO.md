# Arcane Shield · Unity URP 이식

Unity 6 URP를 대상으로 작성한 시작용 소스다. Unity에서 컴파일, 플레이 모드, 기기 성능을 검증하지 않았다. 기존 프로젝트에 합치기 전에 빈 URP 씬에서 테스트한다.

## 1. 리소스 연결

1. Game 폴더를 Assets 아래에 복사한다. 두 shader 파일과 WaterShield.hlsl은 같은 폴더에 둔다. Include 경로와 URP 패키지 오류부터 확인한다.
2. Shield.fbx를 원점에 배치하고 지름 4, 높이 2, 위쪽 +Y, 바닥 중심 피벗을 확인한다. 필요하면 Import Settings에서 Bake Axis Conversion을 적용해 **메시 로컬 Y가 위**로 향하게 한다. 부모를 회전하는 것만으로 로컬 축이 바뀌지는 않는다. UV0의 V가 바닥 0, 꼭대기 1이어야 한다. 이음매 버텍스를 용접하지 않는다.
3. 모든 PNG는 데이터 맵이다. sRGB를 끄고 Energy와 Noise는 Repeat, Seal과 Spark는 Clamp로 설정한다. Bilinear와 Mip Maps를 켠다. 최초 확인은 압축 없이 하고 이후 플랫폼별 압축으로 룬의 번짐을 비교한다.
4. Material을 생성하고 Water Shield/Dome를 선택한다. Energy.png를 Energy RGB에, Noise.png를 Noise에 연결한 뒤 반구 Renderer에 할당한다. Energy의 RGB가 곧 회화풍 마스크다. 별도의 알파 채널은 없다.
5. 지면에 가로세로 4.744 단위 Quad를 눕혀 중심을 (0, 0.002, 0)에 맞춘다. Water Shield/Seal 재질에 Seal.png를 넣는다. 반구 하단과 밝은 링이 겹치는지 본다. 게임의 기존 지형 위에 놓고 경사진 곳에서는 데칼이나 지형 투영을 사용한다.
6. 빈 부모에 WaterShieldDriver를 추가한다. dome과 seal에는 각각 자식 Renderer를 연결한다. Start Active를 끄면 상승부터 시작한다. 그림자 생성과 수신은 끈다. HDR 카메라에서 Bloom은 낮게 시작한다.

## 2. 이벤트

- RaiseShield()로 상승을 시작한다. 유지 중에는 흐름 시계가 계속 진행한다.
- Pulse(worldPoint)에 충돌의 월드 위치를 넘긴다. 예를 들어 로컬 (1.2, 1.6, 0)을 dome.transform.TransformPoint로 변환한다. 단일 접촉 상태이므로 새 이벤트가 앞선 파동을 대체한다.
- LowerShield()로 해제한다. 약 2.12초 뒤 오브젝트 풀에 반환한다.
- 선택 사항으로 청록색 Point Light를 Impact Light에 연결한다. Range 3, Shadows None부터 시작한다. 전용 자식 조명을 사용한다. Burst에는 Play On Awake와 Emission을 끈 Particle System을 연결한다. Simulation Space World, Shape Cone 65°, 수명 0.34~1.17초, 속도 0.8~2.5, 크기 0.025~0.08, Size/Color over Lifetime으로 끝을 0으로 줄인다. Spark의 G를 발광 코어로 사용한다. 호출당 24개를 방출한다.

## 3. Shader Graph 대안

Unlit Graph의 Surface Transparent, Blending Additive, Both Faces, Depth Write Off를 사용한다. Custom Function File 모드에서 WaterShield.hlsl을 선택하고 Precision Float, Name WaterShield를 쓴다. 포트 순서와 타입은 함수 서명을 따른다. LocalDir에 Object Position, HitDir에 로컬 단위 방향, Height01에 UV0.y, Clock에 활성화 시간, HitAge에 충격 이후 초(대기 5), Noise에 Noise.r, Facing에 정규화한 월드 법선과 뷰 방향의 내적을 준다. Vertex 경로의 Noise는 상수 0.5 또는 Sample Texture 2D LOD로 공급한다.

Vertex Position = PositionOS × (1 + Displacement). Fragment에서 Rim과 붓 마스크를 섞은 색에 Wave, Cells, Edge를 더한다. 본체에 Visibility를 곱한다. WaterRing 함수는 UV와 시간으로 세 회전 UV를 구한다. 각 UV에서 Seal의 R, G, B를 따로 읽는다. Fresnel.png는 선택형 조회표다. U에 abs(Facing), V에 0.5를 넣고 R을 읽으면 Rim의 근사값을 얻는다.

## 4. 경량화와 차이

영상의 안쪽 Echo, GPU 후처리, 격자, 궤도 카메라는 제외했다. 게임용 조명과 입자는 간략한 대안이다. 표면 밀착 파편은 VFX Graph에서 VFX_Spec의 곡면 경로를 적용해야 한다. 원거리에는 Cull Back과 저해상도 마스크를 시험한다. Frame Debugger에서 투명 패스와 중복 그리기를 보고 GPU Profiler로 화면 점유율 25%, 80% 및 복수 인스턴스를 비교한다. 프리팹과 실측 성능 수치는 제공하지 않는다.
