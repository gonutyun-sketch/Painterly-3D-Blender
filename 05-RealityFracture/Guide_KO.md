# REALITY FRACTURE 제작 노트
AI의 도움으로 제작한 6초 분량의 공간 파열 실험이다. 

## 장면 수정
1. 압축을 풀고 RealityFracture.blend를 연다. 69프레임에서 Rupture 컬렉션의 Plate_00부터 Plate_17까지 살펴본다. Chasm을 표시하면 분리 전 면과 대조할 수 있다. Ground와 카메라는 그대로 둔다.
2. Dope Sheet에서 조각의 위치와 회전을 수정한다. 원점, 이름, UV를 유지한다. 전체 외곽은 Source/fracture.py의 upper, lower, spine을 수정한다. 121개 지점에서 양쪽 조각이 같은 중심선을 공유한다. pose는 깊이 방향 분리 후 옆으로 이동하는 순서를 결정한다. 형태나 게임용 동작을 바꿀 때는 복사본에서 build.py로 재생성한다. 이 작업은 수동 편집한 장면과 FBX 및 Partition.json을 덮어쓴다.
3. 31~33 정지, 34 첫 절단, 58 파열, 109 재충격, 169 회수, 184 재결합을 확인한다. 카메라 움직임은 Source/camera.py, 절단면의 색과 배경 굴절은 Source/rift.frag에서 조절한다. PROCESS는 같은 메시를 별도 투영한 것이다.
4. Blender 기본 F12와 뷰포트 재질은 구조 확인용이다. 최종 룩은 Blender GPU 오프스크린 렌더러로 만든다. 외부 Source와 Unity 하위 텍스처를 함께 둔다. 아래 명령은 프로젝트 폴더에서 실행한다. all은 기존 PNG를 건너뛰므로 재작업할 때 기존 Revision 폴더를 다른 이름으로 보관한다.

~~~powershell
$b = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
# Optional rebuild in a working copy only
# & $b -b --factory-startup -P Source/build.py
& $b -b RealityFracture.blend -P Source/render.py -- 360 all
& $b -b --factory-startup -P Source/encode.py -- proof
& $b -b RealityFracture.blend -P Source/render.py -- 2160 all
& $b -b RealityFracture.blend -P Source/render.py -- 2160 solo
& $b -b --factory-startup -P Source/encode.py -- all
& $b -b --factory-startup -P Source/encode.py -- FINAL_ONLY
python Source/finish.py PREVIEW FINAL_1080x1920 FINAL_4K FINAL_ONLY
~~~

기본 재생성에는 Blender 5.2.2, GPU 및 Python 3이 필요하다. Type.png와 노이즈를 새로 만들 때만 maps.py와 Windows 글꼴, Pillow, NumPy가 필요하다. Tests/pixels.py도 Pillow와 NumPy를 사용한다. Source/package.py로 Unity 패키지를 갱신한다.

## Unity 6 URP
1. 빈 테스트 프로젝트에 Unity/RealityFracture.unitypackage를 가져온다. URP Opaque Texture가 켜진 카메라에서 테스트한다. 이 텍스처가 없으면 배경 굴절이 검게 보일 수 있다.
2. Assets/RealityFracture/Scenes/RealityFracture_Demo.unity를 열고 재생한다. 데모 카메라와 바닥은 실행 시 생성한다. 게임에서는 Prefabs/RealityFracture.prefab을 배치하고 앞쪽을 로컬 -Z로 둔다.
3. Inspector에서 Fracture Size, Direction Degrees, Opening Speed, Hold Duration, Recovery Speed로 크기와 박자를 정한다. Energy Color, Energy Intensity, Distortion Strength로 표면을 조정한다. Shard Count를 줄이면 일부 조각은 제자리에 남는다. 기본 18조각에서 먼저 확인한다. 카메라 전용 자식에 FractureCameraShake를 추가하고 Camera Offset에 연결한다. Enable Camera Shake로 끈다.
4. 게임 버전은 Partition.json에서 메시와 키를 재생한다. 불투명 배경만 굴절한다. 독립 파티클은 기본 0개이며 Particle Intensity는 내부 흔적 밝기다. 선택 리소스인 ParticleAtlas는 2×2다. 영상의 타이포그래피, 다단 블룸, 분할 화면은 포함하지 않는다. Unity 실행과 셰이더 컴파일은 미검증이다.
