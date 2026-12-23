# Orpheus and the Golden Lyre — 전체 제작 기록 및 재현 매뉴얼

> **Live Reader:** https://kingspledu.github.io/orpheus-reader/  
> **Public Playbook Web:** https://kingspledu.github.io/orpheus-reader/playbook.html  
> **GitHub Repository:** https://github.com/kingspledu/orpheus-reader  
> **Reading Level:** Lexile 250L / AR 2.0 · American English (New York)  
> **Scale:** 11 Chapters · 1,814 words (+5.28% vs `bellerophon-reader` 1,723 words) · **315 Cinematic Photorealistic Scenes** · 9 Characters · 6 Core Locations · 173 TTS Utterances · Louvre A4 Landscape Coloring Page

---

## 1. 프로젝트 개요 및 설계 원칙

이 프로젝트는 초등 영어 신화 영웅 읽기 수업 시리즈(Nike → Psyche → Thor → Hercules → Odysseus → Achilles → Theseus → Perseus → Jason → Bellerophon)의 **11번째 영웅: 오르페우스(Orpheus)** 올인원 교육 패키지입니다.

### 핵심 사양
1. **원문 집필 규격 (`orpheus.md`)**
   - 대상 수준: **Lexile 250L / AR 2.0**, **American English (New York)** 동화책 작가 톤
   - 분량: **1,814 words** (`bellerophon-reader` 1,723 words 대비 **+5.28%** 증량)
   - 오르페우스의 세상에서 가장 잘 알려진 **핵심 사실 10가지**를 Ch.1~10에 배치하고, Ch.11에 **직접적인 교훈 + 교육자용 스몰토크(말하기 활동)** 구성
2. **3중 일관성 바이블 (실사 35mm Kodak Portra 고정)**
   - **캐릭터 바이블 (`data/characters.json` → `characters.html`)**: 9명(Orpheus 176cm, Eurydice 164cm, Apollo 192cm, Calliope 172cm, Jason 184cm, Charon 188cm, Cerberus 155cm, Hades 196cm, Persephone 173cm) 단독 16:9 턴어라운드 시트 + 전체 키 비교 라인업(`height_lineup.png`)
   - **배경 바이블 (`data/backgrounds.json` → `backgrounds.html`)**: 6개 핵심 로케이션 16:9 4뷰 시트 (`thrace_woods`, `argo_sea`, `wedding_meadow`, `cave_descent`, `river_styx`, `hades_hall`)
3. **초정밀 시네마틱 장면 분할 (총 315장면 · 평균 2.32장면/문장)**
   - 1차 베이스: 136문장 → **216장면** (54장의 2×2 시트, `illustrations/s001.png`~`s216.png`)
   - 2차 시네마틱 확장: **+99장면** (25장의 2×2 시트, `illustrations/c001.png`~`c099.png`)
     - Ch.1~11 전용 시네마틱 오프닝 타이틀 샷 11장
     - 9~13단어 1비트 문장 전수 2분할 + 클라이맥스 감정·디테일 ECU/CU/OTS 클로즈업 88장
   - 연속 동일 샷 금지 규칙 적용 (EWS / WS / MS / MCU / CU / ECU / Low Angle / High Angle / OTS / Backlit Silhouette)
4. **워터마크 0% 격리 생성 & Pillow 자동 4분할**
   - 16:9 캔버스 **좌측 86%에 2×2 4패널 + 우측 14%에 순백(`#FFFFFF`) 워터마크 격리 여백**
   - Aside Browser 다중 Google Flow 탭 라운드 로빈(`scripts/flow_rotation_engine.js`, Nano Banana 3 한도 도달 시 Nano Banana 2.1 자동 전환)
   - Python Pillow 89% 지점 역스캔 여백 절단 & 중앙 흰색 구분선 감지 자동 4분할 (`scripts/crop_2x2_sheets.py`)
   - **품질 검증 프로토콜:** MD5 중복 검사 + 전체 79시트 + 16일관성 시트 컨택트 시트 육안 전수 검수 (실제로 3건의 이전 프로젝트 타일 혼입을 발견·전량 교체 완료)
5. **가로모드 인터랙티브 리더 UX (`index.html`, `app.js`, `styles.css`)**
   - 상단 바 `[페이지 | 가로모드 | 스크롤]` + `[전체화면]` 동기화
   - 가로모드: 좌측 고정 삽화(`object-fit: contain`, 핀치줌 1×~4×, 더블탭 1×↔2.2×) + 책등 음영 + 우측 독립 스크롤 원문(최대 70pt)
   - 전체화면: 메뉴 기본 숨김 + 우측 상단 플로팅 메뉴 + `overscroll-behavior: none` 쓸어내림 해제 방지
   - 클릭 전용 단어 팝업(0.8×~8.0× 크기 슬라이더), 단어장(`vocabulary.html`), 스몰토크 활동(`activities.html`)
6. **오디오북(TTS) 파이프라인 (`tts_pipeline/`)**
   - `audiobook-reader-skill`의 `dramatic-tts-2` 규약 준수 (`reproduction-source.zip` SHA-256 검증)
   - 9명 고정 배역(Narrator `Gacrux`, Orpheus `Puck`, Eurydice `Aoede`, Apollo `Fenrir`, Jason `Orus`, Charon `Charon`, Hades `Algenib`, Persephone `Kore`, Little Girl `Leda`)
   - 11챕터 **173개 발화**(1문장/1화자 = 1MP3) 분리 및 공식 `review_script.py prepare` 통과 (`DRAMA_SCRIPT.html` / `DRAMA_SCRIPT.md`)
7. **루브르 박물관 유물 A4 가로 컬러링 페이지 (`coloring/`)**
   - 루브르 소장 피에르 프랑크빌(1598) 《동물들을 매혹하는 오르페우스》 (*Orphée charmant les animaux*) 드라마틱 로우 앵글 선화
   - 색칠 가능한 외곽선 텍스트(`ORPHEUS / LOUVRE MUSEUM · PARIS`), A4 가로 300 DPI (`3508×2480`) PNG & PDF

---

## 2. 저장소 파일 구조 및 리소스 맵

| 경로 | 역할 |
| :--- | :--- |
| `orpheus.md` | Lexile 250L / AR 2.0 영어 원문 (1,814 words, 11챕터) |
| `index.html`, `app.js`, `styles.css` | 가로모드·전체화면·핀치줌 인터랙티브 메인 리더 |
| `audio-player.js`, `audio-player.css` | 오디오북 재생 및 Whisper 단어 하이라이트 플레이어 |
| `characters.html`, `data/characters.json` | 9명 캐릭터 턴어라운드 & 키 비교 라인업 웹페이지·바이블 |
| `backgrounds.html`, `data/backgrounds.json` | 6개 핵심 배경 4뷰 시트 웹페이지·바이블 |
| `vocabulary.html`, `data/vocab_data.js` | AR 2.0 어휘 58개 (영영·한국어·발음·루비) |
| `activities.html` | 챕터별 스몰토크 말하기 활동 & 루브르 조각 감상 질문 |
| `data/book_data.js`, `data/scenes_data.js` | 315장면 리더 런타임 데이터 |
| `data/scenes.json`, `data/sheets_2x2.json`, `data/cinematic_sheets_26.json` | 전체 315장면 프롬프트 및 79개 2×2 시트 프롬프트 원본 |
| `data/illustrations_manifest.js`, `illustrations/` | 315개 분할 삽화(`s001`~`s216`, `c001`~`c099`) |
| `scripts/build_story_data.py` | 원문 → JSON/JS 데이터 + 1차 시네마틱 샷 리스트 빌더 |
| `scripts/expand_cinematic_scenes.py` | 216장면 → 315장면 클로즈업·오프닝 확장 빌더 |
| `scripts/flow_rotation_engine.js` | Aside Browser Google Flow 다중 탭 라운드 로빈 자동화 엔진 |
| `scripts/crop_2x2_sheets.py` | 89% 역스캔 우측 워터마크 절단 + 중앙선 4분할 Pillow 크로퍼 |
| `scripts/build_tts_review.py` | `dramatic-tts-2` 규약 TTS 소스 & 검수 대본 생성기 |
| `tts_pipeline/orpheus_drama_source.json`, `tts_pipeline/script-review/` | TTS 배역·173발화 소스 및 검수용 대본(HTML/MD) |
| `coloring/orpheus_louvre_coloring_A4_landscape.pdf` / `.png` | 루브르 박물관 A4 가로(300 DPI) 컬러링 페이지 |
| `playbook.html`, `reproduction/orpheus-reproduction-kit.zip` | 공개 재현 가이드 웹페이지 및 원클릭 재현 키트 ZIP |

---

## 3. 단계별 재현 명령어 (다른 신화 영웅으로 100% 재현하기)

```bash
# 1. 원문 작성 후 1차 데이터 및 샷 리스트 빌드
python scripts/build_story_data.py

# 2. 시네마틱 클로즈업/오프닝 2차 확장 (315장면급 밀도)
python scripts/expand_cinematic_scenes.py

# 3. Aside Browser REPL에서 scripts/flow_rotation_engine.js 로 2x2 시트 생성 후 4분할
python scripts/crop_2x2_sheets.py

# 4. TTS 검수 대본 생성 (dramatic-tts-2)
python scripts/build_tts_review.py

# 5. 검수 승인 후 장별 Gemini Canvas TTS HTML 빌드 (audiobook-reader-skill)
python tts_pipeline/skill_src/assets/gemini-canvas-tts/scripts/review_script.py approve \
  tts_pipeline/orpheus_drama_source.json --out tts_pipeline/script-review \
  --reviewer "Reviewer Name" --note "Approved cast and utterances"
```

---

## 4. AI 원샷 재현 프롬프트 (새 영웅 제작 시 복사 사용)

```text
다음 영웅 [영웅 이름]으로 https://kingspledu.github.io/orpheus-reader/playbook.html 과 동일한 올인원 영어 읽기 수업 패키지를 처음부터 끝까지 제작하고 GitHub Pages에 공개 배포해 줘:

1. [리서치 & 원문 집필]
   - 해당 영웅의 세상에서 가장 잘 알려진 사실 10가지를 조사해 11개 챕터로 구성해.
   - Lexile 250L / AR 2.0, American English (New York) 유명 동화책 작가 톤, 분량은 약 1,800 words 수준으로 작성해.
   - 직접적인 교훈과 교육자용 스몰토크 질문을 포함해.
2. [3중 일관성 바이블 — 실사 35mm Kodak Portra 고정]
   - characters.json(단독 16:9 턴어라운드 + 전체 키 비교 라인업 → characters.html)과 backgrounds.json(핵심 배경 4뷰 시트 → backgrounds.html)을 먼저 구축해.
3. [초정밀 시네마틱 장면 분할 & 2×2 자동 분할]
   - 최소 1문장 = 1장면, 긴 문장 및 클라이맥스는 2~3장면(챕터 오프닝 샷 + ECU/CU/OTS 클로즈업 포함, 약 300+ 장면)으로 분할해.
   - 16:9 캔버스 좌측 86% 2×2 / 우측 14% 순백(#FFFFFF) 워터마크 격리 규격으로 생성하고, MD5 중복 검사 + 컨택트 시트 육안 전수 검수 후 Pillow 89% 역스캔으로 4분할해.
4. [가로모드 리더 & TTS & 루브르 컬러링 페이지]
   - [페이지 | 가로모드 | 스크롤] + [전체화면 플로팅 메뉴 + 핀치줌 1×~4× + 우측 70pt 독립 스크롤 + 클릭 단어 팝업 8배] UI를 적용해.
   - audiobook-reader-skill(dramatic-tts-2) 규약으로 배역표·검수 대본을 생성해.
   - 루브르 박물관 소장 관련 유물 1점을 드라마틱한 구도의 A4 가로(1:1.414, 300 DPI) 외곽선 텍스트 컬러링 페이지(PNG + PDF)로 제작해.
```
