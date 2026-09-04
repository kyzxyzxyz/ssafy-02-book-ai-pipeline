"""
심화 학습 2) 챗봇 동작을 할 수 있도록 전체 코드를 정리해보기

요구사항 번호: F220

- A/B/C 그룹에서 만든 '도서 검색' 기능들을 생성형 AI가 호출할 수 있는
  도구(tool/function calling)로 등록한다.
- 사용자가 자연어로 질문하면, AI가 필요한 도구를 스스로 선택해 실행하고
  그 결과를 바탕으로 대화형(챗봇 UI)으로 답변한다.

실행: python advanced/advanced_F220_chatbot.py
종료: 'exit' 또는 'quit' 입력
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
OPENAI_API_KEY = os.getenv('MY_API_KEY')
ALADIN_SEARCH_URL = 'https://www.aladin.co.kr/ttb/api/ItemSearch.aspx'

client = OpenAI(
    base_url='https://gms.ssafy.io/gmsapi/api.openai.com/v1',
    api_key=OPENAI_API_KEY,
)


# ---------------------------------------------------------------------------
# 1. 챗봇이 호출할 '도구(tool)' 함수들 — 앞서 A/B 그룹에서 만든 기능을 재사용/정리
# ---------------------------------------------------------------------------
def search_books_by_title(title, max_results=5):
    """도서 제목으로 알라딘에서 책을 검색한다."""
    params = {
        'TTBKey': MY_TTBKEY,
        'Query': title,
        'QueryType': 'Title',
        'MaxResults': max_results,
        'start': 1,
        'SearchTarget': 'Book',
        'output': 'js',
        'Version': '20131101',
    }
    response = requests.get(ALADIN_SEARCH_URL, params=params, timeout=10)
    items = response.json().get('item', [])
    return [
        {
            'title': book.get('title'),
            'author': book.get('author'),
            'price': book.get('priceStandard'),
            'pubDate': book.get('pubDate'),
        }
        for book in items
    ]


def search_books_by_topic(topic, max_results=5):
    """주제(장르/키워드)로 알라딘에서 책을 검색한다."""
    params = {
        'TTBKey': MY_TTBKEY,
        'Query': topic,
        'QueryType': 'Keyword',
        'MaxResults': max_results,
        'start': 1,
        'SearchTarget': 'Book',
        'output': 'js',
        'Version': '20131101',
    }
    response = requests.get(ALADIN_SEARCH_URL, params=params, timeout=10)
    items = response.json().get('item', [])
    return [
        {
            'title': book.get('title'),
            'author': book.get('author'),
            'price': book.get('priceStandard'),
            'pubDate': book.get('pubDate'),
        }
        for book in items
    ]


def get_topic_price_stats(topic, max_results=30):
    """특정 주제 도서들의 평균 가격과 평균 출판 연도를 계산한다. (problem_B1 로직 재사용)"""
    params = {
        'TTBKey': MY_TTBKEY,
        'Query': topic,
        'QueryType': 'Keyword',
        'MaxResults': max_results,
        'start': 1,
        'SearchTarget': 'Book',
        'output': 'js',
        'Version': '20131101',
    }
    response = requests.get(ALADIN_SEARCH_URL, params=params, timeout=10)
    items = response.json().get('item', [])

    prices = [book['priceStandard'] for book in items if book.get('priceStandard')]
    years = [int(book['pubDate'][:4]) for book in items if book.get('pubDate')]

    return {
        'topic': topic,
        'count': len(items),
        'avg_price': round(sum(prices) / len(prices)) if prices else 0,
        'avg_pub_year': round(sum(years) / len(years)) if years else None,
    }


# ---------------------------------------------------------------------------
# 2. AI에게 알려줄 '도구 명세서(schema)' — 함수 이름/설명/파라미터를 JSON으로 정의
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_books_by_title",
            "description": "도서 제목(또는 제목 키워드)으로 알라딘에서 책을 검색한다.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "검색할 도서 제목/키워드"},
                    "max_results": {"type": "integer", "description": "가져올 최대 권수 (기본 5)"},
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_books_by_topic",
            "description": "주제(장르/키워드)로 알라딘에서 책을 검색한다.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "검색할 주제/장르"},
                    "max_results": {"type": "integer", "description": "가져올 최대 권수 (기본 5)"},
                },
                "required": ["topic"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_topic_price_stats",
            "description": "특정 주제 도서들의 평균 가격과 평균 출판 연도를 계산한다.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "통계를 계산할 주제/장르"},
                },
                "required": ["topic"],
            },
        },
    },
]

AVAILABLE_FUNCTIONS = {
    'search_books_by_title': search_books_by_title,
    'search_books_by_topic': search_books_by_topic,
    'get_topic_price_stats': get_topic_price_stats,
}


# ---------------------------------------------------------------------------
# 3. 챗봇 루프
# ---------------------------------------------------------------------------
def ask_ai(conversation_history):
    """도구 호출이 필요하면 실행하고, 최종 답변 문자열을 반환한다."""
    # ! 참고: gpt-5-nano는 추론형 모델이라 답변 전에 내부적으로 'reasoning_tokens'를
    #   먼저 소모한다. reasoning_effort='low'로 추론 강도를 낮추고, 도구 실행 결과까지
    #   반영해야 하는 만큼 max_completion_tokens 도 넉넉히 준다.
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=conversation_history,
        tools=TOOLS,
        max_completion_tokens=2000,
        reasoning_effort='low',
    )
    message = response.choices[0].message

    if not message.tool_calls:
        conversation_history.append({"role": "assistant", "content": message.content or ''})
        return message.content or '(응답이 비어 있습니다)'

    # tool_calls가 있으면: 메시지 자체를 대화 이력에 넣고, 각 도구를 실행한 결과를 이어붙인다.
    conversation_history.append(message)

    for tool_call in message.tool_calls:
        func_name = tool_call.function.name
        func_args = json.loads(tool_call.function.arguments or '{}')
        func = AVAILABLE_FUNCTIONS.get(func_name)

        try:
            result = func(**func_args) if func else {'error': f'알 수 없는 도구: {func_name}'}
        except Exception as exc:  # 도구 실행 실패도 AI에게 알려줘서 회복하게 한다
            result = {'error': str(exc)}

        conversation_history.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result, ensure_ascii=False),
        })

    # 도구 실행 결과를 반영해 최종 자연어 답변을 한 번 더 요청한다.
    final_response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=conversation_history,
        max_completion_tokens=2000,
        reasoning_effort='low',
    )
    answer = final_response.choices[0].message.content or '(응답이 비어 있습니다)'
    conversation_history.append({"role": "assistant", "content": answer})
    return answer


def run_chatbot():
    conversation_history = [
        {
            "role": "system",
            "content": (
                "당신은 'AI 도서 분석 어시스턴트'입니다. "
                "사용자가 도서를 검색하거나 통계를 물어보면 제공된 도구(tool)를 사용해 "
                "실제 알라딘 데이터를 조회한 뒤, 친절한 한국어로 답변하세요. "
                "도구 결과가 없거나 비어 있으면 솔직하게 없다고 말하세요. "
                "답변은 마크다운 형식으로 간결하게 정리하세요."
            ),
        }
    ]

    print("📚 도서 챗봇입니다. 종료하려면 'exit' 또는 'quit' 을 입력하세요.\n")
    print("예시 질문: '해리포터 책 찾아줘', '경제 도서 평균 가격 알려줘', '역사 주제 책 3권만 추천해줘'\n")

    while True:
        try:
            user_input = input("나: ").strip()
        except EOFError:
            break

        if user_input.lower() in ('exit', 'quit'):
            print("챗봇을 종료합니다.")
            break
        if not user_input:
            continue

        conversation_history.append({"role": "user", "content": user_input})
        answer = ask_ai(conversation_history)
        print(f"\n챗봇: {answer}\n")


if __name__ == '__main__':
    run_chatbot()
