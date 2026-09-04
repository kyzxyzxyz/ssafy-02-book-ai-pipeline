핵심 키워드
- 변수/메모리
- 데이터 타입과 동적 타이핑
- 리스트/시퀀스
- 조건문
- 반복문
- 함수와 스코프

주제별 요약

## 1) 변수와 메모리
- 변수는 데이터를 저장하고 참조하는 이름입니다. 파이썬에서 변수는 실제로 객체를 가리키는 참조(reference) 역할을 합니다.
- 메모리 관리: 파이썬은 자동으로 메모리를 관리합니다. 더 이상 필요 없어진 객체는 가비지 컬렉터가 해제합니다.
- 변수 이름은 의미 있고 설명적이어야 합니다. 예: total_sum, user_name

예시
```python
# 변수 정의와 기본 사용
x = 10
print(type(x))  # <class 'int'>

# 전역(Global) 변수와 지역(Local) 변수
global_var = 10

def my_function():
    local_var = 20
    print(global_var, local_var)

my_function()        # 10 20
print(global_var)      # 10
# print(local_var)     # 오류: local_var은 함수 밖에서 접근 불가
```

## 2) 데이터 타입과 동적 타이핑
- 파이썬은 동적 타이핑 언어이지만, 변수는 특정 타입의 값을 가집니다.
- 기본 데이터 타입:
  - 정수: int (예: x = 10)
  - 실수: float (예: y = 3.14)
  - 문자열: str (예: name = "Alice")
  - 불리언: bool (예: is_valid = True)
- 타입 확인: type() 함수를 사용합니다.

예시
```python
x = 10
print(type(x))  # <class 'int'>
```

## 3) 변수의 스코프와 불변/가변성
- 스코프: 변수의 접근 가능한 범위를 뜻합니다.
  - 전역 변수(Global): 함수 밖에서 정의되어 프로그램 전체에서 접근 가능
  - 지역 변수(Local): 함수 내부에서 정의되어 해당 함수 내에서만 접근 가능
- 불변(immutable) vs 가변(mutable) 타입
  - 불변: int, float, str, tuple
  - 가변: list, dict, set

예시
```python
# 불변 예시
a = 5
b = a
a = 10
print(b)  # 5 (b는 바뀌지 않음)

# 가변 예시
lst1 = [1, 2, 3]
lst2 = lst1
lst1.append(4)
print(lst2)  # [1, 2, 3, 4] (lst2도 함께 바뀜)
```

## 4) 리스트/시퀀스
- 리스트는 순서가 있고, 다양한 타입의 값을 함께 담을 수 있습니다.
- 특징: 대괄호[], 크기 가변, 중복 허용, 서로 다른 타입 가능
- 인덱싱: 0부터 시작, 음수 인덱스도 가능
- 슬라이싱: 리스트의 부분을 추출
- 주요 메서드: append, extend, insert, remove, pop, clear, index, count, sort, reverse

예시
```python
fruits = ['apple', 'banana', 'orange']
fruits.append('grape')
fruits.insert(1, 'kiwi')
fruits.remove('banana')
last = fruits.pop()      # 마지막 요소 제거 후 반환
print(fruits)              # ['apple', 'kiwi', 'orange']
print(last)                # 'grape'
```

실습 예시 해답 아이디어
- 리스트에 새로운 과일 추가하기:
  favorite_fruits = ['apple', 'banana', 'strawberry']
  favorite_fruits.append('mango')
  print(favorite_fruits)

- 숫자 1~10에서 짝수 슬라이싱/추출 예시 아이디어
  numbers = list(range(1, 11))
  even_numbers = numbers[1::2]  # 2,4,6,8,10 (사실 2칸씩 건너며 추출하는 예시)
  print(even_numbers)

## 5) 조건문 (Conditional Statements)
- if, elif, else를 사용해 흐름 제어
- 비교 연산자: ==, !=, <, >, <=, >=
- 논리 연산자: and, or, not
- 조건부 표현식(삼항 연산자): 한 줄 표현 가능

예시
```python
x = 5
y = 10

print(x < y)        # True
print(x == y)       # False

# 중첩 조건
if x > 0:
    if x % 2 == 0:
        print("양수이면서 짝수")
    else:
        print("양수이면서 홀수")
else:
    print("0 또는 음수")

# 조건부 표현식
result = "짝수" if x % 2 == 0 else "홀수"
print(result)  # "짝수"
```

다중 조건 예시
```python
age = 25
income = 50000

if age > 18 and income > 30000:
    print("대출 가능")
else:
    print("대출 불가능")
```

## 6) 반복문 (Loops)
- for 문: 시퀀스나 이터러블 객체를 순회
- range(): 숫자 시퀀스 생성
  - range(stop): 0부터 stop-1
  - range(start, stop)
  - range(start, stop, step)
- enumerate(): 인덱스와 값을 함께 얻기
- 리스트 컴프리헨션: 한 줄로 리스트 생성
- while 문: 조건이 참인 동안 반복
- break/continue: 반복 중단 또는 건너뛰기

예시
```python
# for + range
for i in range(5):
    print(i)  # 0,1,2,3,4

for i in range(1, 6):
    print(i)  # 1,2,3,4,5

# enumerate
fruits = ['apple', 'banana', 'orange']
for index, fruit in enumerate(fruits):
    print(f"{index}: {fruit}")

# 리스트 컴프리헨션
squares = [x**2 for x in range(1, 11)]
even_squares = [x**2 for x in range(1, 11) if x % 2 == 0]

# while
count = 0
while count < 5:
    print(count)
    count += 1

# break와 continue
for i in range(10):
    if i == 5:
        break
    print(i)  # 0~4

for i in range(10):
    if i % 2 == 0:
        continue
    print(i)  # 1,3,5,7,9
```

실습 아이디어
- 1부터 100까지 숫자 중 3의 배수 출력
```python
for i in range(1, 101):
    if i % 3 == 0:
        print(i)
```
- 리스트의 모든 요소를 2배로 만들기
```python
numbers = [1, 2, 3, 4, 5]
doubled = [x * 2 for x in numbers]
print(doubled)  # [2, 4, 6, 8, 10]

# 또는
for i in range(len(numbers)):
    numbers[i] *= 2
print(numbers)  # [2, 4, 6, 8, 10]
```

## 7) 함수 (Function)
- 함수는 코드 재사용과 모듈화를 도와주는 블록입니다. 정의는 def로 시작합니다.
- 매개변수(Parameter): 함수에 전달하는 값
- 반환값(Return): 함수가 돌려주는 결과. return이 없으면 기본적으로 None을 반환
- Docstring: 함수의 목적과 사용법을 적어두는 문자열
- 스코프(Scope): 변수의 접근 범위(지역/전역)

주요 구성
```python
def function_name(parameter1, parameter2, ...):
    """함수에 대한 설명"""
    # 함수 본문
    return result
```

매개변수의 형태
- 위치 매개변수: 함수 호출 시 순서대로 전달
- 키워드 매개변수: 이름으로 전달
- 기본값 매개변수: 값이 없으면 기본값 사용
- 가변 위치 매개변수 (*args): 임의 개수의 위치 인수들
- 가변 키워드 매개변수 (**kwargs): 임의 개수의 키워드 인수들

예시
```python
def greet(name, greeting):
    return f"{greeting}, {name}!"

print(greet("Alice", "Hello"))  # "Hello, Alice!"

def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

print(greet("Charlie"))  # "Hello, Charlie!"

def sum_all(*numbers):
    return sum(numbers)

print(sum_all(1, 2, 3, 4))  # 10

def print_info(**info):
    for key, value in info.items():
        print(f"{key}: {value}")

print_info(name="Alice", age=30, city="New York")
```

반환값과 스코프
```python
def multiply(a, b):
    return a * b

result = multiply(3, 4)
print(result)  # 12
```

스코프 예시
```python
x = 10  # 전역 변수

def func():
    y = 20  # 지역 변수
    print(x)  # 전역 변수 접근 가능
    print(y)  # 지역 변수 접근 가능

func()
print(x)  # 전역 변수 접근 가능
# print(y)  # 오류: y는 지역 변수로 함수 밖에서 접근 불가
```

람다(lambda)와 재귀
```python
# 람다
square = lambda x: x**2
print(square(5))  # 25

# 재귀
def factorial(n):
    if n == 0 or n == 1:
        return 1
    else:
        return n * factorial(n-1)

print(factorial(5))  # 120
```

기타 실습 아이디어
- 두 수를 입력받아 더 큰 수를 반환하는 함수
```python
def get_larger_number(a, b):
    return a if a > b else b

print(get_larger_number(10, 5))  # 10
print(get_larger_number(3, 7))   # 7
```

- 리스트를 받아 모든 요소의 합을 반환하는 함수
```python
def sum_list(numbers):
    return sum(numbers)

my_list = [1, 2, 3, 4, 5]
print(sum_list(my_list))  # 15
```

종합 요약
- 변수는 데이터를 저장하고 참조하는 이름이며, 파이썬은 자동 메모리 관리(GC)를 사용합니다.
- 데이터 타입은 기본적으로 정수, 실수, 문자열, 불리언이며, 동적 타이핑으로 실행 시 타입이 결정됩니다.
- 리스트는 순서가 있는 가변 시퀀스로 다양한 타입의 값을 담을 수 있습니다.
- 조건문과 반복문을 통해 프로그램의 흐름과 충족 조건에 따른 동작을 구현합니다.
- 함수는 코드의 재사용성과 모듈화를 돕고, 다양한 매개변수 형태와 재귀도 사용할 수 있습니다.

필요하신다면 위 내용을 더 간단한 노트 형식으로 한 페이지 요약본으로 만들어 드리겠습니다.

---
> 🤖 이 문서는 AI(`gpt-5-nano`)가 자동 생성한 요약본입니다. 내용의 정확성은 반드시 사람이 검토해 주세요.
