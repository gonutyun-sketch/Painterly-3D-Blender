# REALITY FRACTURE V2 제작 가이드

![185프레임](Screenshots/185.jpg)

## 1. 장면 열기

Blender 5.2.2에서 RealityFracture_V2.blend를 열고 82, 151, 308, 481, 803프레임을 비교하세요. Rupture 컬렉션의 Rim을 선택하고 오브젝트 데이터 속성에서 Shape Keys를 여세요. Open pose가 기준입니다. 가까운 Pose 키를 선택한 뒤 편집 모드에서 정점을 이동하면 해당 순간의 모양을 조절할 수 있습니다. 정점 순서와 UV는 유지하세요.

기본 재질은 배치 확인용입니다. 왼쪽은 실제 메시의 삼각형과 왜곡 계산을 보여주는 보조 격자입니다. 오른쪽은 Source/rift.frag로 그립니다. Veil의 Energy 사용자 속성을 0.6으로 낮춰 481프레임을 다시 출력하면 연무의 차이가 보입니다.

## 2. 맞물리는 절단면

Source/fracture.py의 spine은 34개 행으로 구성됩니다. 각 행에는 높이, 닫힌 이음선 위치, 열렸을 때 왼쪽과 오른쪽 위치가 있습니다. 높이 0인 행의 마지막 값 1.97을 1.7로 바꾸고 다시 만들면 오른쪽 폭이 줄어듭니다. 양 끝점은 일치하도록 두세요. forks는 행 번호를 참조하므로 순서를 유지하세요.

Chasm은 뒷면이고 Escarpment는 가장자리에서 안쪽으로 기울어진 벽입니다. Rim은 조금 앞에 둡니다. Forks와 Hairline은 끝으로 갈수록 좁아집니다.

## 3. 격자 왜곡

rift.frag에서 k==0 부분을 확인하세요. 지면의 월드 XY 좌표를 중심으로 압축한 뒤 양쪽에 서로 반대 방향의 변위를 줍니다. 거리가 멀어지면 영향이 줄어듭니다. 82프레임과 308프레임에서 한 가로선을 따라가 보세요. 좌우 어긋남을 줄이려면 부호가 적용되는 부분의 .77을 낮추세요.

![481프레임](Screenshots/481.jpg)

## 4. 심연과 파편

가상 깊이층 세 개가 카메라의 좌우 이동에 서로 다르게 반응합니다. 카메라가 옆으로 움직이면서 균열을 다시 바라보고, 실제 내벽과 뒷면도 서로 다른 깊이에 있습니다. 멀리 보이는 점은 셰이더로 계산하고 가까운 입자 38개는 내부로 이동합니다. 연무용 메시 6개는 절단면 가까이에 둡니다.

파편 11개는 5~7각형입니다. 각 다각형의 중심과 외곽을 연결합니다. UV.x는 중심에서 가장자리까지의 거리이고 UV.y에는 조각 번호와 둘레 위치를 저장합니다. 조각마다 화면 복사본의 다른 좌표를 읽고 일부 모서리만 밝힙니다. 화면 밖 정보는 복원할 수 없고 움직이는 동안 바깥 조각 일부가 화면 경계를 지나갈 수 있습니다.

## 5. 타이밍

1~30은 빈 공간, 31~90은 격자 압축, 91~150은 최초 균열과 분기입니다. 151~180에서 충격이 발생하고 181~300에서 중심이 넓어집니다. 301~540은 시차와 파편 이동, 541~660은 불안정성 증가, 661~780은 파편과 에너지 회수입니다. 781~840에 닫히고 841~900에 남은 왜곡이 사라집니다.

camera.py에서 2.5초에 이동, 롤 0.014라디안, 렌즈 4mm 변화를 더하고 0.32초 안에 감쇠합니다. 13.89초에는 작은 복원 충격이 있습니다. amount를 0으로 바꾸고 다시 만들면 충격이 꺼집니다. 색 분리는 render.py 후처리의 off를 vec2(0.)로 바꿔 끌 수 있습니다. 제목과 구분선은 마지막에 합성합니다.

## 6. 렌더링

폴더를 복사한 뒤 Blender가 PATH에 등록된 상태에서 복사본의 루트에서 실행하세요. 첫 명령은 장면과 FBX를 다시 씁니다. 제공된 장면을 그대로 쓰거나 셰이프 키를 직접 수정했다면 생략하세요. Source/Type.png와 Unity/Assets/RealityFractureV2/Textures의 위치는 유지하세요. 맵을 다시 만들 때만 NumPy, Pillow와 Windows 글꼴을 준비하고 Source/maps.py를 실행하세요.

```sh
blender -b --factory-startup --python-exit-code 1 -P Source/build.py
blender -b RealityFracture_V2.blend --python-exit-code 1 -P Source/render.py -- 720 100 151 185 481 736
blender -b RealityFracture_V2.blend --python-exit-code 1 -P Source/render.py -- 360 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- proof
blender -b RealityFracture_V2.blend --python-exit-code 1 -P Source/render.py -- 2160 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- all
```

Revision에 영상이 생깁니다. Proof와 Frames에는 각각 프리뷰와 4K 이미지가 저장됩니다. all은 기존 이미지를 건너뛰므로 타이밍을 바꿨다면 기존 Revision을 다른 이름으로 보관하세요. 일부만 그리려면 2160 뒤에 프레임 번호를 나열하세요. GPU와 176바이트 푸시 상수가 필요합니다. 일부 환경은 128바이트만 보장합니다.

[Unity 설치](Unity_KO.md) · [검증 기록](Tests/README.md) · [라이선스](LICENSE.md). 코드와 시각 조정, 문서 작성에 AI 보조를 사용했습니다.
