# Arcane Shield 제작 가이드

[프로젝트](README.md) · [영문 그림 가이드](WaterShield_Guide.pdf) · [Unity 연결](Unity_KO.md)

## 1. 첫 장면 확인

저장소의 **Code → Download ZIP**을 누르고 압축을 푼다. 04-ArcaneShield 폴더 안의 WaterShield.blend를 Blender 5.2.2에서 연다. 숫자패드 0으로 카메라 시점을 전환한다. 타임라인에서 781프레임을 선택한다. 기본 화면에서는 단순화된 재질과 카메라 구도를 확인할 수 있다.

| 오브젝트 | 역할 |
|---|---|
| Shield / Echo | 반지름 2의 외피와 1.83의 안쪽 에너지층 |
| Ground / Seal preview | 240 × 240 바닥과 지면 문양 확인용 평면 |
| Orbit | 두 화면이 공유하는 카메라 |
| Shield_Game / Crimson_VFX_Card | 숨겨진 게임용 반구와 마력 카드 |

## 2. 충돌 장면 렌더

F12는 EEVEE 미리보기를 렌더한다. 영상의 충돌과 분할 화면은 Blender GPU에서 별도로 계산한다. 탐색기에서 04-ArcaneShield 폴더를 열고 주소창에 powershell을 입력한다. 아래 명령에서 Blender 설치 경로를 확인한다.

~~~powershell
$b = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
& $b -b WaterShield.blend --python-exit-code 1 -P Source/render.py -- 1080 757 772 781 798 815 877
~~~

Output 폴더에서 p781.png를 연다. 움푹 들어간 윗부분과 바닥에 닿은 밝은 링을 비교한다. [README](README.md)의 명령으로 저해상도 프리뷰와 전체 시퀀스를 만들 수 있다.

## 3. 붓결과 마법진

1. Shader Editor에서 Shield를 선택한다. 간이 재질은 UV → Vector Math의 Add → Energy 이미지 → 밝기 계산 순서로 연결된다. 프레넬 IOR은 1.21이다. 투명 셰이더에 발광을 더해 안쪽을 보이게 한다.
2. 최종 재질은 Source/shield.frag에서 확인한다. Energy의 RGB를 0.5, 0.3, 0.2로 섞는다. 세 획의 각도 차이는 120도다. 흐름을 느리게 하려면 복사본에서 위상 계산의 0.58을 0.35로 바꾼 뒤 같은 프레임을 다시 렌더한다.
3. Seal의 R은 외곽 룬, G는 에너지 전달 경로, B는 중심 별이다. 각 채널에 서로 다른 회전 UV를 적용한다. 지면의 격자는 Ground의 월드 XY로 계산한다.

## 4. 충돌을 단계별로 관찰하기

| 프레임 | 확인할 변화 |
|---|---|
| 757 | 접근하는 붉은 핵과 잔상 |
| 772 | 첫 접촉과 지면의 섬광 |
| 781 | 국소 함몰과 눌린 핵 |
| 798 | 갈라진 붉은 잔광과 육각 셀 |
| 815 | 청록색 파동의 확산 |
| 877 | 반구 복원 |

Source/shield.vert에서 접촉 방향과 표면 방향의 내적에 acos를 적용해 각거리 d를 구한다. 중심 압축은 −0.22 × exp(−9d²)이며 지면에 가까워지면 변형을 줄인다. 복사본에서 −0.22를 −0.11로 바꾸고 781프레임을 렌더해 함몰 깊이를 비교한다. 셀과 파동은 Source/shield.frag, 접근 경로와 파편은 Source/render.py에서 조정한다.

## 5. 변경이 보이지 않을 때

- 외부 Source 파일을 수정해야 한다. Blender의 내장 텍스트는 저장 시점의 사본이다.
- 메시의 로컬 좌표와 UV를 직접 읽으므로 변환과 모디파이어를 복사본에서 먼저 적용한다.
- 기본 맵은 blend에 패킹돼 있다. PNG만 바꾼 경우 이미지를 다시 불러와 패킹하거나 별도 복사본에서 build.py로 재생성한다. 재생성하면 기존 모델과 FBX가 덮어써진다.
- 기존 4K PNG는 재사용한다. 디자인 변경 전 Output/Frames 폴더 이름을 바꾼다. 필요한 경우 먼저 1080 단일 프레임으로 확인한다.

AI가 코드 작성, 테스트와 문서 정리를 보조했다. Unity 실행 성능과 기기 호환성은 검증하지 않았다.
