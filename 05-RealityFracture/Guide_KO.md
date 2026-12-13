# REALITY FRACTURE 제작 가이드

![공간이 벌어지는 241프레임](Screenshots/241.jpg)

처음 2초는 화면 중앙의 격자를 보세요. 먼저 바닥 선이 휘고, 그 위치에서 균열이 시작됩니다. 소리 없이도 시선을 한곳에 모으는 역할을 합니다.

## 1. Blender에서 편집하기

Blender 5.2.2에서 RealityFracture.blend를 여세요. Rupture 컬렉션의 Rim을 선택하고 오브젝트 데이터 속성에서 Shape Keys를 확인하세요. 160, 241, 304, 481, 806프레임을 차례로 봅니다. Open pose는 기준 메시입니다. 각 Pose 키는 Source/fracture.py에서 계산한 모양이며 키 사이를 선형으로 보간합니다.

한 순간만 고치려면 가까운 Pose 키를 선택하고 편집 모드에서 정점을 이동하세요. 정점 수와 UV는 유지하세요. 기본 재질은 배치 확인용입니다. 양쪽 비교 화면과 굴절은 아래 GPU 렌더 명령으로 출력합니다.

## 2. 균열 모양 바꾸기

fracture.py의 spine 각 행은 높이, 좌우 위치, 왼쪽 폭, 오른쪽 폭입니다. 높이 0.14인 행의 세 번째 값만 키워 보세요. 왼쪽이 더 벌어집니다. 끝점 두 곳은 폭을 0으로 유지하세요. forks는 시작 정점 번호, 방향, 꺾이는 지점 목록으로 구성됩니다. 한 지점을 변경한 뒤 다시 만들어 221프레임을 확인하세요.

Chasm은 깊은 안쪽, Escarpment는 경사진 벽, Rim은 밝은 가장자리입니다. Forks와 Hairline은 끝으로 갈수록 좁아집니다. xyz 함수가 가로, 세로, 깊이를 지면 위 6단위의 공간으로 변환합니다. 가까운 파편은 깊이 검사로 뒤쪽 구조를 가립니다.

## 3. 빛과 굴절 조절하기

Source/rift.frag의 k==1 구간은 VoidNoise를 다른 방향으로 두 번 읽어 안쪽 윤곽을 흔듭니다. 중앙의 검은색을 유지한 채 좁은 빛과 넓은 보라색 층을 겹칩니다. k==2는 내벽입니다. 그다음은 림과 분기입니다. 오브젝트의 사용자 정의 속성 Energy로 각 층의 밝기를 바꿀 수 있습니다. Threads를 0.75로 낮춰 481프레임을 비교해 보세요.

바닥 격자는 월드 XY 좌표로 그립니다. 균열 주변에서만 좌표를 휘고 왼쪽에는 그 변화를 청록색 보조 격자로 표시합니다. 파편을 그리기 직전 장면을 복사한 뒤 조각마다 다른 위치를 읽습니다. 화면 밖 정보는 읽을 수 없어 오른쪽 패널 경계에서 샘플 위치를 제한합니다.

![파편과 에너지 흐름](Screenshots/481.jpg)

## 4. 파편과 에너지

시드 802로 큰 파편 5개, 중간 9개, 작은 12개를 만듭니다. 분리된 조각은 서로 다른 깊이와 위상으로 천천히 기울어집니다. 에너지 줄기 8개는 각각 42개 단면을 연결하고 UV.y 방향으로 빛을 보냅니다. 입자 55개는 궤적 양끝에서 작아지고 일부는 안쪽으로 돌아옵니다.

## 5. 타이밍과 카메라

1~60은 빈 격자, 61~120은 왜곡, 121~180은 첫 균열, 181~240은 분기입니다. 241~300에서 주 파열이 발생합니다. 301~420에서 파편이 분리되고 421~600에서도 에너지가 흐릅니다. 601~720에서 에너지를 회수하고 721~840에서 파편을 합칩니다. 841~900에서 남은 왜곡을 없앱니다.

camera.py에서 이동, 롤과 렌즈에 감쇠하는 코사인 곡선을 적용합니다. 4초에 가로 0.075, 세로 0.064 단위, 롤 0.014라디안, 렌즈 4mm 변화로 시작해 0.35초 안에 감쇠합니다. amount를 0으로 바꿔 다시 만들면 충격을 끌 수 있습니다. 색 분리는 render.py 후처리에서 off를 vec2(0.)로 설정해 끄세요. 제목과 구분선은 마지막에 합성합니다.

## 6. 출력하기

프로젝트를 복사하고 복사본에서 실행하세요. Blender가 PATH에 있어야 합니다. 첫 명령은 장면과 FBX를 덮어쓰므로 제공된 장면을 그대로 쓰거나 직접 셰이프 키를 편집한 경우 생략하세요. Source와 Unity 폴더 위치를 유지하세요. 맵은 포함돼 있습니다. 다시 만들려면 NumPy, Pillow와 해당 Windows 글꼴이 있는 Python으로 Source/maps.py를 실행하세요.

```sh
blender -b --factory-startup --python-exit-code 1 -P Source/build.py
blender -b RealityFracture.blend --python-exit-code 1 -P Source/render.py -- 720 121 221 241 481 736
blender -b RealityFracture.blend --python-exit-code 1 -P Source/render.py -- 360 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- proof
blender -b RealityFracture.blend --python-exit-code 1 -P Source/render.py -- 2160 all
blender -b --factory-startup --python-exit-code 1 -P Source/encode.py -- all
```

Revision에 영상이 생성됩니다. Proof와 Frames는 각각 프리뷰와 4K 이미지입니다. all은 기존 이미지를 건너뜁니다. 타이밍 변경 후에는 이전 출력 폴더를 다른 이름으로 보관하세요. 일부 프레임만 다시 그릴 때는 2160 뒤에 번호를 나열합니다. GPU 사용 환경이 필요하며 일부 드라이버에서 푸시 상수 제한에 걸릴 수 있습니다.

[Unity 설치](Unity_KO.md) · [검증 내역](Tests/README.md) · [라이선스](LICENSE.md). 코드, 효과 조정과 문서 작성에 AI 보조를 사용했습니다.
