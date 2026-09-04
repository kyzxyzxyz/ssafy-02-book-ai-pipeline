import os
import requests
import json
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

# 1. [ 환경 변수 로드 ]
load_dotenv()
MY_TTBKEY = os.getenv('MY_TTBKEY')
OPENAI_API_KEY = os.getenv('MY_API_KEY')
ALADIN_SEARCH_URL = 'https://www.aladin.co.kr/ttb/api/ItemSearch.aspx'

# 2. OpenAI API 클라이언트 초기화
client = OpenAI(
    base_url='https://gms.ssafy.io/gmsapi/api.openai.com/v1',
    api_key=OPENAI_API_KEY,
)


# 3. [ 최대 100개까지 주제별 도서 데이터를 가져오는 함수 정의 ]
def fetch_books_by_topic(topic, max_results=100):
    per_page = 50
    collected = []
    seen_ids = set()
    start = 1

    while len(collected) < max_results:
        params = {
            'TTBKey': MY_TTBKEY,
            'Query': topic,
            'QueryType': 'Keyword',
            'MaxResults': per_page,
            'start': start,
            'SearchTarget': 'Book',
            'output': 'js',
            'Version': '20131101',
        }
        response = requests.get(ALADIN_SEARCH_URL, params=params, timeout=10)
        items = response.json().get('item', [])

        if not items:
            break

        before_count = len(collected)
        for book in items:
            item_id = book.get('itemId')
            if item_id not in seen_ids:
                seen_ids.add(item_id)
                collected.append(book)

        # 일부 API 키(등급)는 start 파라미터를 무시하고 같은 페이지를 반복 응답하기도 한다.
        # 새로 추가된 데이터가 없다면 더 요청해도 소용이 없으므로 무한 루프 방지를 위해 종료한다.
        if len(collected) == before_count:
            break

        start += per_page

    return collected[:max_results]


# 4. 책 데이터를 ChatGPT로 분류하는 함수 정의 (습관, 시간관리, 독서법, 기타)
def classify_books_with_gpt(books):
    # 4.1 [ 분류할 책 제목들을 전달하기 편한 문자열로 취합 ]
    titles_text = '\n'.join(
        f"{idx}. {book.get('title')}" for idx, book in enumerate(books, start=1)
    )

    # 4.2 [ ChatGPT 대화 메시지 설정 (프롬프트 작성) ]
    # 습관, 시간관리, 독서법, 기타 로 분류
    conversation_history = [
        {
            "role": "system",
            "content": (
                "당신은 도서 제목만 보고 주제를 분류하는 전문 사서입니다. "
                "반드시 JSON 형식으로만 응답하며, 다른 설명 문장은 절대 포함하지 않습니다."
            ),
        },
        {
            "role": "user",
            "content": (
                "아래 도서 제목 목록을 '습관', '시간관리', '독서법', '기타' 중 "
                "하나의 카테고리로 분류해줘.\n\n"
                f"{titles_text}\n\n"
                "응답은 반드시 아래와 같은 JSON 형식으로만 반환해줘.\n"
                '{"습관": ["제목1", "제목2"], "시간관리": [...], "독서법": [...], "기타": [...]}'
            ),
        },
    ]

    # 4.3 [ 생성형 AI에 분류 요청 보내기 ]
    # client.chat.completions.create() 호출 (example 코드 참고)
    # ! 참고: gpt-5-nano(추론형 모델)는 temperature/top_p 를 기본값(1.0) 외의
    #   값으로 바꾸면 400 에러가 발생한다. 대신 response_format 으로
    #   JSON 응답을 강제하여 "응답이 JSON으로 반환되도록" 하는 요구사항을 만족시킨다.
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=conversation_history,
        temperature=1.0,   # 이 모델은 기본값(1.0)만 지원
        top_p=1.0,          # 이 모델은 기본값(1.0)만 지원
        n=1,
        response_format={"type": "json_object"},  # JSON 형식 응답을 강제
    )

    # 4.4 [ ChatGPT의 응답을 가져와 JSON 으로 추출 ]
    # ! 주의. JSON 형태로 프롬프팅을 하지 못하면 파싱에서 에러가 발생할 수 있습니다.
    content = response.choices[0].message.content.strip()
    # 혹시 모델이 코드블록(```json ... ```)으로 감싸 응답하는 경우를 대비해 제거
    if content.startswith('```'):
        content = content.strip('`')
        content = content.replace('json\n', '', 1).strip()

    classification = json.loads(content)  # 응답에서 JSON 데이터를 추출하고 파싱

    return classification   # 분류 정보 반환


# 5. [ 데이터를 JSON 파일로 저장하는 함수 정의 ]
def save_to_json(data, filename):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


# 6. '독서' 도서 데이터를 처리하는 함수 정의
def process_reading_books():
    # 6.1 [ '독서'와 관련된 도서 검색 (100개) ]
    books = fetch_books_by_topic('독서', 100)  # fetch_books_by_topic() 호출

    # 6.2 [ 생성형 AI를 이용해 책 분류 ]
    classification = classify_books_with_gpt(books)  # classify_books_with_gpt() 호출

    # 6.3 [ 분류된 책 정보를 JSON 파일로 저장 ]
    # output/reading_habits.json 으로 저장하기
    save_to_json(classification, 'output/reading_habits.json')  # save_to_json() 호출

    # 완료 메시지 출력
    print("'output/reading_habits.json' 파일이 생성되었습니다.")


# 함수 실행
if __name__ == '__main__':
    process_reading_books()
