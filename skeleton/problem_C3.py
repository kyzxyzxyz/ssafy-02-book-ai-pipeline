import os
import requests
from pathlib import Path
from gtts import gTTS
from dotenv import load_dotenv

# 1. [ 환경 변수 로드 ]
load_dotenv()
MY_TTBKEY = os.getenv('MY_TTBKEY')
ALADIN_SEARCH_URL = 'https://www.aladin.co.kr/ttb/api/ItemSearch.aspx'

# 2. [ 최대 100개까지 주제별 도서 데이터를 가져오는 함수 정의 ]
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
            'MaxResults': min(per_page, max_results),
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


# 3. [ 도서 정보를 텍스트 파일로 저장하는 함수 정의 ]
# 책 정보를 "제목, 저자, 소개" 형식으로 변환하여 txt 파일로 저장
def save_books_info(books, filename):
    lines = []
    for book in books:
        title = book.get('title', '')
        author = book.get('author', '')
        description = book.get('description', '')
        lines.append(f"제목: {title}")
        lines.append(f"저자: {author}")
        lines.append(f"소개: {description}")
        lines.append('-' * 40)

    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(lines), encoding='utf-8')

    print(f"{filename} 파일이 생성되었습니다.")


# 5. [ 텍스트 파일을 오디오 파일로 변환하는 함수 정의 ]
def create_audio_file(text_file, audio_file):
    text = Path(text_file).read_text(encoding='utf-8')
    tts = gTTS(text=text, lang='ko', slow=False)
    tts.save(audio_file)

    print(f"{audio_file} 파일이 생성되었습니다.")


# 6. [ 음악 관련 도서 데이터를 처리하는 함수 정의 ]
def process_music_books():
    # 6.1 [ '음악' 주제의 도서 데이터 수집 ]
    books = fetch_books_by_topic('음악', 10)

    # 6.2 [ 도서 정보를 텍스트 파일로 저장 ]
    save_books_info(books, 'output/music_books_info.txt')

    # 6.3 [ 텍스트 파일을 오디오 파일로 변환 ]
    create_audio_file('output/music_books_info.txt', 'output/music_books.mp3')

    print("모든 작업이 완료되었습니다.")


# 함수 실행
if __name__ == '__main__':
    process_music_books()
