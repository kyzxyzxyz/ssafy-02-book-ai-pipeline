# 📚 AI 기반 도서 분석과 창작 지원 통합 솔루션 서비스

> SSAFY Python 관통 프로젝트 2회차 (02-pjt)
> 진행일: 2026.09.04

알라딘 도서 API로 데이터를 수집·가공하고, 생성형 AI로 분류·요약한 뒤 gTTS로 음성까지 생성하는 파이썬 프로젝트입니다. 과제 그룹 A / B / C를 전부 구현했고, 심화 기능(F218~F221)까지 추가로 진행했습니다.

---

## 🛠 기술 스택

- **언어/버전**: Python 3.11+
- **라이브러리**: `requests`, `python-dotenv`, `gTTS`, `openai`, `json`, `pathlib`
- **API**: [알라딘 상품 검색 API](https://blog.aladin.co.kr/openapi/popup/6695306), OpenAI 호환 Chat Completions API (SSAFY GMS)
- **개발 툴**: VS Code

---

## 📁 프로젝트 구조

```
pjt-02/
├── skeleton/                        # 실제 구현 코드
│   ├── .env                         # API 키 (Git 미포함)
│   ├── requirements.txt
│   ├── Example/                     # 학습용 예제 코드
│   ├── problem_A1.py ~ A3.py        # A그룹: API 요청 기본기
│   ├── problem_B1.py ~ B3.py        # B그룹: 다중 주제 수집·통계·분류
│   ├── problem_C1.py ~ C3.py        # C그룹: 페이징 수집·AI 분류
│   ├── advanced/                    # 심화 기능 (F218~F221)
│   │   ├── advanced_F218_F219_summary_tts.py
│   │   ├── advanced_F220_chatbot.py
│   │   └── advanced_F221_other_api.py
│   ├── output/                      # 실행 결과물 (mp3/json/txt)
│   └── screenshots/                 # 실행 결과 캡처
├── live_code/                       # 라이브 코딩 실습 코드
└── 프로젝트_소감문.md                 # 상세 소감문
```

---

## ⚙️ 환경 설정

```bash
cd skeleton
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

`.env.example`을 복사해 `.env`로 만들고 본인 키를 채워 넣습니다.

```
MY_TTBKEY=발급받은_알라딘_TTB_키
MY_API_KEY=발급받은_OpenAI(GMS)_키
KAKAO_API_KEY=발급받은_카카오_REST_API_키   # (선택, F221에서만 사용)
```

- 알라딘 TTB Key 발급: https://blog.aladin.co.kr/openapi/popup/6695306
- 카카오 REST API 키 발급: https://developers.kakao.com

---

## ▶️ 실행 방법

```bash
cd skeleton
python problem_A1.py    # 원하는 파일명으로 교체
```

심화 기능은 `advanced/` 폴더 안에서 실행합니다.

```bash
python advanced/advanced_F218_F219_summary_tts.py
python advanced/advanced_F220_chatbot.py    # 대화형 챗봇 (exit으로 종료)
python advanced/advanced_F221_other_api.py
```

실행 결과 파일(txt/json/mp3)은 모두 `output/` 폴더에 생성됩니다.

---

## ✅ 구현 내용

### A그룹 — API 요청 함수 작성 (F201~F206)
| 파일 | 내용 |
|---|---|
| `problem_A1.py` | 알라딘 API로 도서 검색, JSON 파싱 |
| `problem_A2.py` | 검색 결과를 마크다운 형식으로 가공해 txt 저장 |
| `problem_A3.py` | 검색된 도서 제목을 gTTS로 음성 변환 |

### B그룹 — 다중 주제 데이터 수집·분류 (F207~F210)
| 파일 | 내용 |
|---|---|
| `problem_B1.py` | 여러 주제(자연/예술/기술) 도서 수집 및 평균 가격·연도 통계 |
| `problem_B2.py` | 할인/정가 여부로 도서 분류 후 JSON 저장 |
| `problem_B3.py` | 요약 있는 도서만 골라 제목+요약을 음성 파일로 변환 |

### C그룹 — 검색 확장·AI 분류 (F211~F217)
| 파일 | 내용 |
|---|---|
| `problem_C1.py` | 페이징으로 100권 수집 후 가격순 상위 10권 저장 |
| `problem_C2.py` | 생성형 AI로 도서를 키워드 기준 자동 분류 |
| `problem_C3.py` | 도서 정보를 텍스트로 정리 후 통째로 음성 변환 |

### 심화 (F218~F221)
| 파일 | 내용 |
|---|---|
| `advanced_F218_F219_summary_tts.py` | A/B/C 그룹 결과 데이터를 AI로 요약해 오디오 브리핑 생성 |
| `advanced_F220_chatbot.py` | 함수 호출(tool calling)로 기존 기능을 대화형 챗봇에 연결 |
| `advanced_F221_other_api.py` | 카카오 도서검색 API를 추가 연동해 알라딘과 결과 병합 |

---

## 📝 소감

구현 과정에서 겪은 트러블슈팅과 배운 점은 [`프로젝트_소감문.md`](./프로젝트_소감문.md)에 상세히 정리했습니다.

---

## 📤 제출 정보

- 제출 기한: 진행일 18시까지
- ⚠️ 명세서 기준 GitLab 프로젝트명은 `02-pjt`이지만 현재 원격 저장소 이름은 `pjt-02`입니다. 제출 전 확인이 필요합니다.
