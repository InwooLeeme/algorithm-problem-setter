# Algorithm Problem Setter

`algorithm-problem-setter`는 Codex가 한국어 프로그래밍 대회 문제를 만들고 검증한 뒤 배포 파일까지 생성하도록 안내하는 스킬입니다. 백준 스타일 문제 지문, C++17 정답 코드, 검증기, 생성기, 결정론적 테스트 데이터 20쌍 이상을 만들며 최종 결과를 지문과 테스트 ZIP으로 분리합니다.

사용자가 문제 개요를 **한 번** 승인하면 지문 작성부터 패키징까지 중간 승인 없이 진행합니다. 별도의 채점 계획 승인 단계는 없습니다.

## 주요 기능

- 한국어 백준 스타일 지문과 예제 작성
- C++17 기준 정답 코드 작성 및 컴파일·실행 검증
- 입력 검증기, 테스트 생성기, 생성 명령 작성
- 경계·랜덤·오답 방지·성능 케이스를 포함한 테스트 20쌍 이상 생성
- 모든 정답 출력을 기준 정답 코드로 다시 생성
- 지문 파일과 테스트 ZIP을 서로 분리하여 출력
- 기존 문제 수정 시 영향을 받은 산출물을 자동으로 다시 생성하고 검증

## 요구 사항

- 스킬을 지원하는 Codex 앱, CLI 또는 IDE 확장
- Python 3.9 이상
- PATH에서 실행할 수 있는 `g++`와 C++17 지원 환경

Codex의 스킬 동작 방식은 [OpenAI Codex Skills 문서](https://developers.openai.com/codex/skills)를 참고하세요.

## 설치

### Codex에 설치 요청하기

Codex에서 다음과 같이 요청하는 방법이 가장 간단합니다.

```text
$skill-installer
https://github.com/InwooLeeme/algorithm-problem-setter 저장소의
algorithm-problem-setter 스킬을 설치해줘
```

설치가 끝나면 다음 파일이 존재하는지 확인합니다.

```text
~/.codex/skills/algorithm-problem-setter/SKILL.md
```

새 스킬은 일반적으로 자동 탐지됩니다. 스킬 목록에 보이지 않으면 Codex를 다시 시작하세요.

### 설치 스크립트 직접 실행하기

macOS, Linux, WSL2에서는 Codex에 포함된 설치 스크립트를 직접 실행할 수도 있습니다.

```sh
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo InwooLeeme/algorithm-problem-setter \
  --path algorithm-problem-setter
```

같은 이름의 스킬 디렉터리가 이미 있으면 설치가 중단될 수 있습니다. 이 경우 기존 스킬에서 보존할 변경이 있는지 먼저 확인한 뒤 업데이트하세요.

## Windows 지원

Codex 자체는 Windows에서 스킬을 지원합니다. 자세한 환경 요구 사항은 [OpenAI Codex Windows 문서](https://developers.openai.com/codex/windows)를 참고하세요. 이 저장소의 패키징 도구는 현재 `g++`와 Unix 계열 실행 환경을 기준으로 검증되었으므로, Windows에서는 **WSL2 사용을 권장**합니다.

### 권장: Windows 11 + WSL2

WSL2의 Ubuntu 터미널에서 필요한 도구를 설치합니다.

```sh
sudo apt update
sudo apt install -y python3 g++
```

그다음 WSL2 터미널에서 위의 설치 명령을 실행하고 Codex가 접근할 수 있는 작업 디렉터리에서 스킬을 사용합니다. 이 방식은 Linux와 같은 실행·검증 경로를 사용합니다.

### 네이티브 PowerShell

네이티브 Windows 실행은 아직 이 저장소에서 완전히 검증되지 않았습니다. 사용하려면 다음 조건이 필요합니다.

- Python 3.9 이상 설치
- MinGW-w64 또는 MSYS2의 `g++`를 PATH에 등록
- 환경에 따라 `python3` 대신 `python` 또는 `py -3` 사용

Microsoft C++ 컴파일러인 `cl.exe`만 설치된 환경에서는 동작하지 않습니다. 현재 패키징 도구가 컴파일러 명령으로 `g++`를 직접 호출하기 때문입니다.

또한 네이티브 Windows에서는 검증 보고서의 `memory_limit_enforced`가 `false`입니다. 제한 시간 검증은 수행하지만 프로세스 메모리 제한은 적용하지 않습니다. macOS도 같은 이유로 메모리 제한을 적용하지 않으며, Linux와 WSL2에서는 실행 환경이 지원할 때 적용됩니다.

| 환경 | 권장도 | 메모리 제한 | 비고 |
| --- | --- | --- | --- |
| Linux | 권장 | 지원 | `python3`, `g++` 필요 |
| Windows + WSL2 | Windows 권장 경로 | 지원 | Linux 환경과 동일하게 실행 |
| macOS | 지원 | 미적용 | 나머지 검증은 수행 |
| 네이티브 Windows | 조건부 | 미적용 | `g++` 필요, 완전 검증 전 |

## 사용법

### 명시적으로 스킬 호출하기

프롬프트 첫 줄에 `$algorithm-problem-setter`를 적으면 이 스킬을 명시적으로 호출할 수 있습니다.

```text
$algorithm-problem-setter
1차원 그래프에서 BFS를 처음 배우는 사람이 풀 수 있는 문제를 만들어줘.
테스트는 25개, 제한 시간은 2초, 메모리는 512MB로 해줘.
```

### 자연어로 호출하기

스킬 설명과 일치하는 요청이라면 이름을 쓰지 않아도 Codex가 자동으로 선택할 수 있습니다.

```text
한국어 백준 스타일의 위상 정렬 문제를 만들고 검증기와 테스트 데이터까지 패키징해줘.
```

항상 특정 스킬을 사용하고 싶다면 명시적 호출 방식을 권장합니다.

## 승인 흐름

스킬은 요청에서 제목 또는 개념, 알고리즘, 난이도, 제약, 테스트 수, 시간·메모리 제한, 출력 위치와 금지 조건을 모읍니다. 빠진 정보는 문제의 의도를 바꾸지 않는 범위에서 안전한 기본값으로 채웁니다.

진행 순서는 다음과 같습니다.

1. Codex가 문제 정의, 의도한 풀이, 알고리즘이 필요한 이유, 제약, 제한, 테스트 수, 출력 위치, 방지할 오답을 하나의 요약으로 제시합니다.
2. 사용자가 `승인`이라고 답하거나 수정 사항과 함께 진행을 지시합니다.
3. Codex가 지문, 풀이, 검증기, 생성기, 테스트, 검증과 패키징을 연속으로 완료합니다.

확인 요청은 한 번만 합니다. 승인 이후의 문구 수정이나 제약 변경은 영향을 받는 산출물만 다시 만들며 추가 콘텐츠 승인을 요구하지 않습니다. 파일 쓰기 권한처럼 시스템 차원의 권한이 필요할 때는 별도 허용 요청이 나타날 수 있습니다.

## 요청에 포함할 수 있는 항목

| 항목 | 설명 | 생략했을 때 |
| --- | --- | --- |
| 제목·소재 | 문제 이름과 이야기 | 개념에 맞게 생성 |
| 필수 알고리즘 | BFS, 다익스트라, 동적 계획법 등 | 문제 의도에서 추론 |
| 난이도 | 입문, 실버 수준 등 | 안전한 입문 난이도 선택 |
| 입력 제약 | 정점 수, 값 범위 등 | 알고리즘과 제한에 맞게 결정 |
| 테스트 수 | 생성할 입력·출력 쌍 수 | 최소 20쌍 생성 |
| 시간 제한 | 밀리초 또는 초 | 문제 규모에 맞게 결정 |
| 메모리 제한 | MB 단위 | 문제 규모에 맞게 결정 |
| 언어 | 정답 코드 언어 | C++17만 생성 |
| 출력 위치 | 최종 파일을 둘 디렉터리 | 현재 작업 범위에서 결정 |
| 금지 조건 | 사용하지 않을 기법·표현 | 별도 제한 없음 |

Python 3 또는 Java 21 정답 코드도 필요하다면 최초 요청이나 확인 요약을 수정할 때 명시하세요.

## 프롬프트 예시

### 최소 요청

```text
$algorithm-problem-setter
BFS 1차원 기초 문제 제작
```

### 상세 요청

```text
$algorithm-problem-setter
수직선 위에서 시작점 S부터 목표점 T까지 이동하는 BFS 입문 문제를 만들어줘.
한 번에 x-1, x+1, 2*x로 이동할 수 있고 모든 이동 비용은 1이야.
0 <= S, T <= 100000, 테스트 30개, 시간 2초, 메모리 512MB로 해줘.
한국어 백준 스타일 지문과 C++17 풀이, 검증기, 생성기, 테스트 ZIP을 만들어줘.
```

### 확인 요약 수정 후 바로 진행

```text
난이도는 실버 4로 낮추고 테스트는 24개로 바꿔서 진행해줘.
```

### 기존 문제 수정·재검증

```text
$algorithm-problem-setter
./problems/line-bfs 문제의 좌표 상한을 200000으로 바꾸고,
영향받는 지문과 테스트를 다시 만든 뒤 재검증하고 패키징해줘.
```

### 패키지만 다시 만들기

```text
$algorithm-problem-setter
./problems/line-bfs를 검증하고 최종 지문과 테스트 ZIP을 ./dist에 다시 만들어줘.
```

## 최종 산출물

검증이 성공하면 문제의 `slug`를 기준으로 두 파일을 반환합니다.

- `<slug>-problem.md`: `statement/problem.md`를 그대로 복사한 공개용 문제 지문
- `<slug>-tests.zip`: 서로 이름이 일치하는 `.in`/`.out` 테스트 쌍만 포함한 ZIP

테스트 ZIP의 루트에는 입력·출력 파일만 들어갑니다. 정답 코드, 검증기, 생성기, 매니페스트, 내부 README는 포함하지 않습니다.

예를 들어 slug가 `line-bfs`라면 다음 파일이 생성됩니다.

```text
line-bfs-problem.md
line-bfs-tests.zip
```

## 내부 작업 디렉터리

문제를 생성하는 동안에는 다음 구조를 사용합니다.

```text
<problem-root>/
├── manifest.json
├── README.txt
├── statement/
│   └── problem.md
├── solutions/
│   └── solution.cpp
├── judging/
│   ├── validator.cpp
│   ├── generator.cpp
│   └── generator-script.txt
└── tests/
    ├── 01.in
    ├── 01.out
    └── ...
```

`manifest.json`에는 slug, 시간·메모리 제한, 정답 코드와 검증 도구 경로, 체커와 테스트 디렉터리를 기록합니다. 버전 1의 기본 체커는 공백 단위로 비교하는 `tokens`입니다.

## 패키징 도구 직접 사용하기

스킬이 설치된 기본 경로를 기준으로 기존 문제를 검증합니다.

```sh
python3 ~/.codex/skills/algorithm-problem-setter/scripts/problem_package.py <problem-root>
```

검증과 함께 공개 산출물을 만들려면 출력 디렉터리를 지정합니다.

```sh
python3 ~/.codex/skills/algorithm-problem-setter/scripts/problem_package.py \
  <problem-root> \
  --output-dir <output-dir>
```

검증기는 모든 `.out` 파일을 컴파일한 기준 정답 코드의 출력으로 다시 씁니다. 이는 정답 데이터가 기준 코드와 항상 일치하도록 하는 정상 동작입니다. 완료로 판단하려면 출력 JSON의 `ok`가 `true`이고, 보고된 문제 지문과 테스트 ZIP이 실제로 존재해야 합니다.

## 개발 및 테스트

저장소 루트에서 전체 테스트를 실행합니다.

```sh
python3 -m unittest discover -s algorithm-problem-setter/tests
```

주요 구현과 규칙은 다음 파일에서 확인할 수 있습니다.

- [`algorithm-problem-setter/SKILL.md`](algorithm-problem-setter/SKILL.md): 전체 워크플로 계약
- [`algorithm-problem-setter/references/`](algorithm-problem-setter/references/): 지문, 코드, 채점, 패키지 규칙
- [`algorithm-problem-setter/scripts/problem_package.py`](algorithm-problem-setter/scripts/problem_package.py): 검증·패키징 도구
- [`algorithm-problem-setter/tests/`](algorithm-problem-setter/tests/): 회귀 테스트

## 문제 해결

### 스킬 이름이 인식되지 않음

설치 경로에 `SKILL.md`가 있는지 확인하고 Codex를 다시 시작하세요. 폴더 이름은 `algorithm-problem-setter`여야 합니다.

### `g++`를 찾을 수 없음

터미널에서 `g++ --version`이 성공하는지 확인하세요. macOS는 Xcode Command Line Tools 또는 별도 GCC 환경이, Linux·WSL2는 배포판의 C++ 컴파일러 패키지가 필요합니다.

### 검증 JSON의 `ok`가 `false`임

오류가 발생한 가장 이른 단계부터 수정해야 합니다. 지문·제약 변경은 샘플과 테스트를, 정답 코드 변경은 모든 `.out`과 최종 패키지를 다시 생성해야 합니다.

### Windows에서 `python3` 명령이 없음

WSL2 사용을 권장합니다. 네이티브 PowerShell을 사용한다면 `python` 또는 `py -3`으로 명령을 바꿀 수 있지만, `g++`도 PATH에 있어야 하며 네이티브 Windows 경로는 아직 완전 검증 전입니다.
