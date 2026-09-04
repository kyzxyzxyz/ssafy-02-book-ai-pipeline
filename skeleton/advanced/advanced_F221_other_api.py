"""
심화 학습 3) 다른 도서 API를 확인하고 프로젝트 내에서 활용할 방법을 연구해보기

요구사항 번호: F221

- 알라딘 API 외에 '카카오 도서검색 API'를 추가로 연동한다.
  문서: https://developers.kakao.com/docs/latest/ko/daum-search/dev-guide
- 두 API의 응답 스키마(필드명)가 서로 다르므로, 같은 형태(공통 스키마)로
  정규화(normalize)한 뒤 하나의 리스트로 합친다.
- 생성형 AI를 활용해 두 소스의 결과를 비교/정리한 코멘트를 덧붙인다.

⚠️ 카카오 REST API 키가 필요합니다.
   1) https://developers.kakao.com 에서 애플리케이션 생성
   2) '앱 키 > REST API 키' 발급
   3) skeleton/.env 에 KAKAO_API_KEY=발급받은키 추가
   키가 없으면 카카오 검색은 건너뛰고 알라딘 결과만 사용합니다.
"""

import os
import json
from pathlib import Path

import requests
from openai import OpenAI
from dotenv import load_dotenv


# advanced/ 폴더에서 실행해도 skeleton/.env 를 찾을 수 있도록 절대 경로로 지정
load_dotenv(Path(__file__).resolve().parent.parent / '.env')

MY_TTBKEY = os.getenv('MY_TTBKEY')
KAKAO_API_KEY = os.getenv('KAKAO_API_KEY')
OPENAI_API_KEY = os.getenv('MY_API_KEY')

ALADIN_SEARCH_URL = 'https://www.aladin.co.kr/ttb/api/ItemSearch.aspx'
KAKAO_SEARCH_URL = 'https://dapi.kakao.com/v3/search/book'

client = OpenAI(
    base_url='https://gms.ssafy.io/gmsapi/api.openai.com/v1',
    api_key=OPENAI_API_KEY,
)


# ---------------------------------------------------------------------------
# 1. 알라딘 검색 (기존 problem_A1과 동일한 방식)
# ---------------------------------------------------------------------------
def search_aladin(keyword, max_results=5):
    params = {
        'TTBKey': MY_TTBKEY,
        'Query': keyword,
        'QueryType': 'Title',
        'MaxResults': max_results,
        'start': 1,
        'SearchTarget': 'Book',
        'output': 'js',
        'Version': '20131101',
    }
    response = requests.get(ALADIN_SEARCH_URL, params=params, timeout=10)
    items = response.json().get('item', [])

    # 공통 스키마로 정규화: title, author, publisher, price, source
    return [
        {
            'source': '알라딘',
            'title': book.get('title'),
            'author': book.get('author'),
            'publisher': book.get('publisher'),
            'price': book.get('priceStandard'),
        }
        for book in items
    ]


# ---------------------------------------------------------------------------
# 2. 카카오 도서검색 API
#    - 인증 방식이 알라딘(쿼리 파라미터)과 다르게 Authorization 헤더를 사용한다.
#    - 응답 필드명도 다르다: title, authors(list), publisher, price
# ---------------------------------------------------------------------------
def search_kakao(keyword, max_results=5):
    if not KAKAO_API_KEY:
        print("KAKAO_API_KEY가 설정되지 않아 카카오 검색을 건너뜁니다.")
        return []

    headers = {'Authorization': f'KakaoAK {KAKAO_API_KEY}'}
    params = {'query': keyword, 'size': max_results}

    response = requests.get(KAKAO_SEARCH_URL, headers=headers, params=params, timeout=10)
    if response.status_code != 200:
        print(f"카카오 API 요청 실패 (status={response.status_code}): {response.text}")
        return []

    documents = response.json().get('documents', [])

    # 알라딘과 동일한 공통 스키마로 정규화
    return [
        {
            'source': '카카오',
            'title': doc.get('title'),
            'author': ', '.join(doc.get('authors', [])),
            'publisher': doc.get('publisher'),
            'price': doc.get('price'),
        }
        for doc in documents
    ]


# ---------------------------------------------------------------------------
# 3. 두 소스를 합쳐 생성형 AI로 비교 코멘트 생성
# ---------------------------------------------------------------------------
def compare_with_ai(keyword, merged_books):
    if not merged_books:
        return '비교할 도서 데이터가 없습니다.'

    books_text = '\n'.join(
        f"[{book['source']}] {book['title']} / {book['author']} / {book['publisher']} / {book['price']}원"
        for book in merged_books
    )

    conversation_history = [
        {
            "role": "system",
            "content": "당신은 여러 도서 판매 사이트의 데이터를 비교 분석하는 도서 데이터 분석가입니다.",
        },
        {
            "role": "user",
            "content": (
                f"'{keyword}' 검색 결과로 알라딘과 카카오 두 곳에서 가져온 도서 목록이야. "
                "두 소스의 결과가 겹치는지, 가격 차이는 없는지 3~4문장으로 짧게 비교해줘.\n\n"
                f"{books_text}"
            ),
        },
    ]

    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=conversation_history,
        max_completion_tokens=1500,
        reasoning_effort='low',
    )
    content = response.choices[0].message.content
    return content.strip() if content else '(AI 비교 결과가 비어 있습니다)'


def main():
    keyword = '파이썬'

    aladin_books = search_aladin(keyword, max_results=5)
    kakao_books = search_kakao(keyword, max_results=5)
    merged_books = aladin_books + kakao_books

    print(f"'{keyword}' 검색 결과: 알라딘 {len(aladin_books)}건, 카카오 {len(kakao_books)}건\n")
    for book in merged_books:
        print(f"[{book['source']}] {book['title']} / {book['author']} / {book['price']}원")

    print("\n=== AI 비교 코멘트 ===")
    print(compare_with_ai(keyword, merged_books))

    output_dir = Path(__file__).resolve().parent.parent / 'output'
    output_dir.mkdir(exist_ok=True)
    (output_dir / 'merged_books.json').write_text(
        json.dumps(merged_books, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    print(f"\n통합 결과가 {output_dir / 'merged_books.json'} 에 저장되었습니다.")


if __name__ == '__main__':
    main()
