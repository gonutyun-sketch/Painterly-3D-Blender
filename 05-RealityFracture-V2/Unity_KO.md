# Reality Fracture V2 Unity 6 URP 설치

Unity 6000.6.6f1과 URP 17.6.0을 대상으로 제작했습니다. 에디터 라이선스 서비스와 패키지 서버에 연결할 수 없어 실행 검증을 마치지 못했습니다. 먼저 테스트용 Universal 3D 프로젝트를 사용하세요. [검증 기록](Tests/README.md)

1. Assets → Import Package → Custom Package에서 Unity/RealityFracture_V2.unitypackage를 선택하세요. 또는 Unity/Assets 안의 RealityFractureV2 폴더와 같은 이름의 .meta를 함께 복사하세요. 한 가지 방법만 사용하세요. V2의 GUID, 셰이더 경로와 C# 네임스페이스는 V1과 분리했습니다.
2. 활성 URP 에셋과 카메라에서 Opaque Texture를 켜세요. 별도 Renderer Feature와 Depth Texture는 필요 없습니다. 투명 물체는 화면 복사에 포함되지 않습니다. Distortion Strength가 0이면 굴절을 생략합니다.
3. Assets/RealityFractureV2/Scenes/RealityFracture_V2_Demo.unity를 열고 Play를 누르세요. Replay와 Close, 카메라 충격 설정을 확인하세요. 바닥, 카메라와 입자는 실행 중에 만듭니다. 콘솔과 모델 참조를 [연결 목록](Tests/References.json)과 비교하세요.
4. 게임에서는 Prefabs/RealityFracture_V2.prefab을 스케일 1로 놓고 중심 위아래로 6단위를 확보하세요. 로컬 XY 면을 카메라로 향하게 합니다. Demo와 Play On Start를 끄세요. Painterly.RealityFractureV2.RealityFractureController의 Play()로 재생하고 Stop()으로 정리합니다. 전역 시간 배율과 독립적으로 진행됩니다.
5. 카메라 리그와 카메라 사이에 충격 전용 빈 오브젝트를 추가하세요. FractureCameraShake를 붙인 뒤 Camera Offset에 연결하세요. Enable Camera Shake를 끄거나 참조를 비우면 흔들리지 않습니다. 강도는 Camera Shake Intensity로 조절하세요.

| 설정 | 기본값 |
| --- | --- |
| Fracture Size / Crack Width / Crack Branch Count | 1 / 1 / 9 |
| Opening / Hold / Closing | 도입 2.5초 후 2.5 / 6 / 4초 |
| Shard Count / Separation / Movement Speed | 11 / 1 / 1 |
| Energy Color / Intensity | 저채도 보라색 / 1 |
| Distortion Strength / Particle Intensity | 0.039 / 1 |

Blender는 양쪽 절단면과 다각형 파편을 개별 변형합니다. Unity는 중심 메시 하나의 폭을 바꾸고 오각형을 여러 크기와 각도로 재사용합니다. EnergyRibbon.fbx는 희미한 연무용입니다. 불투명 화면을 읽기 때문에 최종 영상과 굴절이 다를 수 있습니다. 배포 전 실제 기기에서 투명 오버드로우와 화면 복사 비용을 측정하세요.

[라이선스](LICENSE.md)에 포함된 파일은 출처를 표시하면 상업용 게임에 사용할 수 있습니다. 에셋 자체를 유료로 재판매하는 것은 금지됩니다.
