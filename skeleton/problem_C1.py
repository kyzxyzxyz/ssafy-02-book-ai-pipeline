import os
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

# 1. [ 환경 변수 로드 ]
load_dotenv()
MY_TTBKEY = os.getenv('MY_TTBKEY')
ALADIN_SEARCH_URL = 'https://www.aladin.co.kr/ttb/api/ItemSearch.aspx'


# 2. [ 최대 100개까지 주제별 도서 데이터를 가져오는 함수 정의 ]
def fetch_books_by_topic(topic, max_results=100):
    # 알라딘 API는 한 번에 최대 50개까지만 응답하므로,
    # start(페이지 시작 위치)를 옮겨가며 여러 번 요청해 중복 없이 모은다.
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
            break  # 더 이상 가져올 데이터가 없으면 종료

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

        start += per_page  # 다음 페이지로 이동

    return collected[:max_results]


# 3. '인공지능' 도서 데이터를 처리하는 함수 정의
def process_ai_books():
    # 3.1 [ '인공지능' 관련 도서 검색 ]
    # fetch_books_by_topic()을 호출하여 '인공지능' 관련 도서를 100개 수집합니다.
    books = fetch_books_by_topic('인공지능', 100)

    # 3.2 [ 수집된 데이터에서 가격 정보가 있는 책 필터링 및 가격순 정렬 ]
    priced_books = [book for book in books if book.get('priceStandard')]
    sorted_books = sorted(priced_books, key=lambda book: book['priceStandard'], reverse=True)

    # 3.3 [ 상위 10개 도서 선택 ]
    top10_books = sorted_books[:10]

    # 3.4 [ 상위 10개 도서 정보 출력 ]
    print("가격이 높은 순서대로 상위 10개 도서:")
    for idx, book in enumerate(top10_books, start=1):
        print(f"{idx}. 제목: {book.get('title')}, 가격: {book.get('priceStandard')}원")

    # 3.5 [ JSON 파일로 저장할 데이터 준비 ]
    # output/ai_top10_books.json 파일로 저장
    summary = [
        {'제목': book.get('title'), '저자': book.get('author')}
        for book in top10_books
    ]
    output_folder = Path('output')
    output_folder.mkdir(exist_ok=True)
    (output_folder / 'ai_top10_books.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8'
    )

    # 3.6 [ 완료 메시지를 출력 ]
    print("'ai_top10_books.json' 파일이 생성되었습니다.")

# 함수 실행
if __name__ == '__main__':
    process_ai_books()
