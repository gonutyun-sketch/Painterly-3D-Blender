# Unity 6 URP 설치 가이드

대상 환경은 Unity 6000.6.6f1, URP 17.6.0입니다. 라이선스 문제로 에디터 실행 검증을 마치지 못했습니다. 먼저 테스트 프로젝트에서 가져오세요. [검사 내역](Tests/README.md)

1. Universal 3D 프로젝트에서 Assets → Import Package → Custom Package로 Unity/RealityFracture.unitypackage를 선택하세요. 또는 Unity/Assets 안의 RealityFracture 폴더와 같은 이름의 .meta 파일을 함께 복사하세요. 두 방법 중 하나만 사용하세요.
2. 활성 URP 에셋과 카메라에서 Opaque Texture를 켜세요. SpatialDistortion과 FractureShard가 불투명 화면을 읽습니다. 다른 투명 물체는 이 복사본에 없습니다. 별도 Renderer Feature, 볼륨, Depth Texture, Cinemachine은 필요 없습니다. 굴절을 생략하려면 Distortion Strength를 0으로 설정하세요.
3. Assets/RealityFracture/Scenes/RealityFracture_Demo.unity를 열고 Play를 누르세요. 격자, 카메라, 분기, 에너지 줄기와 입자는 실행할 때 만듭니다. Replay와 Close, 카메라 충격과 굴절 슬라이더를 시험하세요. 콘솔 오류를 확인하고 모델 참조가 풀리면 Meshes에서 같은 이름의 FBX를 모델 슬롯에 다시 연결하세요.
4. 게임에서는 Prefabs/RealityFracture.prefab을 빈 공간에 스케일 1로 배치하세요. 중심 위아래로 약 6단위를 확보하고 로컬 XY 면이 카메라를 향하도록 두세요. 게임에서는 Demo를 끄면 바닥과 카메라를 추가하지 않습니다.
5. 카메라 리그와 카메라 사이에 빈 오브젝트를 넣으세요. 여기에 FractureCameraShake를 붙이고 Camera Offset에 연결하세요. Enable Camera Shake를 끄거나 참조를 비우면 충격이 생기지 않습니다. 다른 시스템은 상위 리그만 움직이게 하세요.
6. 직접 발동하려면 Play On Start를 끄세요. Painterly.RealityFracture.RealityFractureController 형식의 참조에서 Play()는 처음부터 재생하고 Stop()은 즉시 정리합니다. Playing과 Seconds로 상태를 확인합니다. 전역 시간 배율의 영향을 받지 않는 시간을 씁니다.

| 설정 | 기본값 | 용도 |
| --- | --- | --- |
| Fracture Size / Crack Width | 1 / 1 | 전체 크기와 균열 폭 |
| Crack Branch Count | 10 | 분기 최대 18개 |
| Opening / Hold / Closing Duration | 3 / 5 / 3초 | 도입 4초 뒤부터 적용 |
| Shard Count / Separation / Movement Speed | 26 / 1 / 1 | 최대 40개, 필요할 때 생성해 재사용 |
| Energy Color / Intensity | 보라색 / 1.3 | 빛의 색과 강도 |
| Distortion Strength / Particle Intensity | 0.019 / 1 | 굴절과 입자 방출량 |
| Camera Shake Intensity | 1 | 카메라 충격 배율 |

Unity에서는 중심 메시의 폭과 UV 노출 범위를 조절합니다. Blender에서는 양쪽 가장자리를 독립적으로 변형합니다. Unity는 파편과 줄기 메시를 각각 하나씩 재사용해 위치와 회전을 바꿉니다. ParticleQuad는 기본 빌보드 교체용입니다. 모바일에서는 화면 복사와 투명 오버드로우를 측정하고 파편과 입자 수부터 조절하세요.

[라이선스](LICENSE.md)에 명시된 에셋은 출처를 표시하면 상업용 게임에 사용할 수 있습니다. 에셋 자체의 유료 재판매는 금지됩니다.
