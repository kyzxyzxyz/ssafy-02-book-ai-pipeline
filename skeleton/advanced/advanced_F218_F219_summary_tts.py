"""
심화 학습 1) 도서 데이터를 생성형 AI를 활용하여 분석 및 요약하고,
            요약된 데이터를 오디오로 생성해보기

요구사항 번호: F218, F219

- A, B, C 그룹을 진행하며 output/ 폴더에 쌓인 결과물(JSON/TXT)을 모두 모아
  생성형 AI에게 "오디오 브리핑 대본"으로 요약을 요청한다.
- 요약된 텍스트를 gTTS로 변환해 output/summary_report.mp3 로 저장한다.

실행 전에 problem_A2, problem_B2, problem_B3, problem_C1, problem_C2, problem_C3
등을 먼저 실행해서 output/ 폴더에 데이터가 쌓여 있어야 한다.
(데이터가 없는 그룹은 자동으로 건너뛴다.)
"""

import os
import json
from pathlib import Path

from gtts import gTTS
from openai import OpenAI
from dotenv import load_dotenv


# advanced/ 폴더에서 실행해도 skeleton/.env 를 찾을 수 있도록 절대 경로로 지정
load_dotenv(Path(__file__).resolve().parent.parent / '.env')
OPENAI_API_KEY = os.getenv('MY_API_KEY')

client = OpenAI(
    base_url='https://gms.ssafy.io/gmsapi/api.openai.com/v1',
    api_key=OPENAI_API_KEY,
)

# advanced/ 폴더 기준이 아니라 skeleton/output 을 바라보도록 경로를 고정한다.
OUTPUT_DIR = Path(__file__).resolve().parent.parent / 'output'


def load_json(filename):
    path = OUTPUT_DIR / filename
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding='utf-8'))


def load_text(filename):
    path = OUTPUT_DIR / filename
    if not path.exists():
        return None
    return path.read_text(encoding='utf-8')


def collect_report_sources():
    """그룹별로 생성된 output 데이터를 모아 요약용 소스 텍스트 리스트로 정리한다."""
    sources = []

    # A그룹: 컴퓨터 도서 목록
    computer_books = load_text('computer_books.txt')
    if computer_books:
        sources.append(f"[A그룹 - 컴퓨터 도서 목록 일부]\n{computer_books[:600]}")

    # B그룹: 경제 도서 할인 현황
    discounted = load_json('discounted_books.json')
    regular = load_json('regular_priced_books.json')
    if discounted is not None or regular is not None:
        sources.append(
            f"[B그룹 - 경제 도서 할인 현황] 할인 중인 책 {len(discounted or [])}권, "
            f"정가인 책 {len(regular or [])}권"
        )

    # B그룹: 한국문학 도서 요약
    korean_lit = load_json('korean_literature_books.json')
    if korean_lit:
        titles = ', '.join(book.get('제목', '') for book in korean_lit)
        sources.append(f"[B그룹 - 한국문학 도서 목록] {titles}")

    # C그룹: 인공지능 고가 도서 TOP10
    ai_top10 = load_json('ai_top10_books.json')
    if ai_top10:
        titles = ', '.join(book.get('제목', '') for book in ai_top10[:5])
        sources.append(f"[C그룹 - 인공지능 고가 도서 TOP5] {titles}")

    # C그룹: 독서 습관 도서 분류
    reading_habits = load_json('reading_habits.json')
    if reading_habits:
        counts = ', '.join(f"{k} {len(v)}권" for k, v in reading_habits.items())
        sources.append(f"[C그룹 - 독서 습관 도서 분류 결과] {counts}")

    # C그룹: 음악 도서 소개
    music_info = load_text('music_books_info.txt')
    if music_info:
        sources.append(f"[C그룹 - 음악 도서 소개 일부]\n{music_info[:600]}")

    return sources


def summarize_with_ai(sources):
    """생성형 AI로 수집된 데이터를 오디오 브리핑 대본 형태로 요약한다."""
    combined = '\n\n'.join(sources)

    conversation_history = [
        {
            "role": "system",
            "content": (
                "당신은 도서 데이터를 분석해 청취자에게 들려줄 짧은 오디오 브리핑 "
                "대본을 작성하는 북 큐레이터입니다. 데이터를 딱딱하게 나열하지 말고, "
                "자연스럽게 말하듯이 핵심만 정리해서 들려주세요."
            ),
        },
        {
            "role": "user",
            "content": (
                "아래는 도서 분석 프로젝트에서 수집한 데이터 요약이야. "
                "이 내용을 바탕으로 300자 내외의 한국어 오디오 브리핑 대본을 작성해줘. "
                "숫자나 통계는 자연스러운 문장으로 풀어서 설명해줘.\n\n"
                f"{combined}"
            ),
        },
    ]

    # ! 참고: gpt-5-nano는 추론형 모델이라 답변 전에 내부적으로 'reasoning_tokens'를
    #   먼저 소모한다. max_completion_tokens 를 너무 작게 주면 추론 단계에서 예산을
    #   다 써버려 실제 답변(content)이 빈 문자열로 반환될 수 있으므로 넉넉히 준다.
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=conversation_history,
        max_completion_tokens=2000,
    )
    content = response.choices[0].message.content
    return content.strip() if content else ''


def create_tts_file(text, filename):
    tts = gTTS(text=text, lang='ko', slow=False)
    tts.save(filename)


def main():
    sources = collect_report_sources()

    if not sources:
        print(
            "요약할 데이터가 없습니다. "
            "먼저 A/B/C 그룹의 problem_*.py 를 실행해 output 폴더에 데이터를 생성하세요."
        )
        return

    print(f"총 {len(sources)}개 항목을 바탕으로 AI 요약을 요청합니다...\n")
    summary = summarize_with_ai(sources)

    print("=== AI 요약 결과 ===")
    print(summary)

    if not summary:
        print("AI 요약 결과가 비어 있어 음성 파일을 생성하지 않습니다.")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)
    audio_path = OUTPUT_DIR / 'summary_report.mp3'
    create_tts_file(summary, str(audio_path))
    print(f"\n요약 음성 파일이 {audio_path} 로 저장되었습니다.")


if __name__ == '__main__':
    main()
