# Reading Trainer — System Model v0.1

## 0. 문서 목적

본 문서는 Reading Trainer의 MVP 개발에 앞서,

- 독해를 무엇으로 정의할 것인지
- 좋은 독해와 잘못된 독해를 어떻게 구분할 것인지
- 학생의 독해 과정을 어떤 구조로 관찰할 것인지
- AI가 무엇을 분석하고 어떻게 개입할 것인지
- 어떤 데이터를 축적할 것인지
- MVP에서 어떤 학습 경험을 제공할 것인지

를 정의하는 초기 시스템 모델이다.

현재 내용은 완성된 독해 이론이 아니라,

1. 독해·인지 관련 기존 이론
2. 평가원 독서 지문 분석
3. 실제 학생의 독해 과정 관찰
4. AI와의 가설 형성 및 검토

를 통해 지속적으로 수정할 Reading Model v0.1이다.


# 1. 서비스의 핵심 문제

기존 국어 학습은 주로 다음에 집중한다.

- 정답 확인
- 해설 제공
- 문제풀이 방법 설명

그러나 학생이 실제로 글을 읽는 과정에서

- 무엇을 잘못 이해했는지
- 어떤 정보를 놓쳤는지
- 어떤 관계를 잘못 형성했는지
- 어디에서 과도하게 추론했는지
- 새로운 정보를 받고도 왜 기존 이해를 수정하지 못했는지

는 충분히 관찰되지 않는다.

Reading Trainer는 결과로 나타난 오답보다

> "오답을 만들어낸 독해 사고과정"

을 분석하고 수정하는 것을 목표로 한다.


# 2. 독해의 기본 정의

독해를 하나의 의미 모델 형성 과정으로 본다.

독해란,

> 선형적으로 입력되는 텍스트로부터 핵심 정보를 정확하게 처리하고,
> 이를 심적 표상으로 변환하며,
> 아직 결정되지 않은 정보를 불확실한 상태로 유지하고,
> 이후 들어오는 정보를 기존 표상과 통합·수정함으로써
> 글 전체에 대한 일관된 의미 모델을 형성하는 과정이다.

이를 단순화하면 다음과 같다.

텍스트 입력
→ 개별 정보 처리
→ 심적 표상 형성
→ 미결 정보 관리
→ 정보 통합
→ 의미 모델 유지·수정
→ 전체 의미 모델 형성
→ 추론 및 문제 해결

상위인지(Metacognition)는 이 전체 과정을 지속적으로 감시하고 조절한다.


# 3. 정보이론적 관점

독해를 정보처리 관점에서 다음과 같이 해석할 수 있다.

Reading
=
Controlled Uncertainty Reduction
+ Relevant Information Preservation
+ Integration
+ Model Updating

즉 좋은 독해자는 단순히 불확실성을 빠르게 제거하는 사람이 아니다.

좋은 독자는

- 줄일 수 있는 불확실성은 줄이고
- 아직 결정할 수 없는 것은 미결 상태로 유지하며
- 중요한 정보는 압축 과정에서도 보존하고
- 이전 정보와 새로운 정보를 연결하며
- 예상 밖의 정보가 등장하면 기존 모델을 수정한다.


## 3.1 Entropy

글을 읽기 전에는 글의 의미에 대한 여러 가능성이 존재한다.

텍스트가 입력되면서 가능한 해석의 범위는 점차 줄어든다.

하지만 다음과 같은 경우에는 불확실성을 과도하게 빨리 제거한 것이다.

- 가능 → 필연
- 일부 → 전체
- 특정 조건 → 일반적 상황
- 관찰된 관계 → 인과관계
- 아직 미결인 정보 → 임의로 확정

이를 premature uncertainty reduction으로 볼 수 있다.


## 3.2 Surprisal

새로운 정보가 기존 의미 모델의 예상과 크게 다를 경우 surprisal이 발생한다.

좋은 독자는 높은 surprisal의 정보를 무시하지 않고,

기존 모델 유지
→ 충돌 감지
→ 기존 모델 재검토
→ 모델 수정

의 과정을 수행한다.


## 3.3 Mutual Information

현재 문장의 의미는 앞에서 읽은 정보와의 관계 속에서 결정될 수 있다.

좋은 독자는 이전 정보 중 현재 문장을 이해하는 데 필요한 정보를 유지하고 연결한다.

따라서 다음 능력과 관련된다.

- 지시 대상 추적
- 문장 간 관계
- 개념 유지
- 문단 간 연결
- 앞에서 생성한 미결 정보와 후속 정보 연결


## 3.4 Information Bottleneck

독자는 모든 문장을 문자 그대로 작업기억에 유지할 수 없다.

따라서 텍스트 X를 더 압축된 심적 표상 Z로 변환한다.

X → Z

좋은 압축은 단순히 정보를 많이 제거하는 것이 아니다.

> 이후 이해와 추론에 필요한 정보는 보존하면서
> 불필요한 언어적 형식은 제거하는 것

이 중요하다.


# 4. 심적 표상 (Mental Representation)

심적 표상 형성이란,

> 선형적으로 제시된 언어 정보를 핵심 요소와 관계로 변환하여,
> 원문의 논리적 제약을 보존하면서
> 이후 이해·추론에 사용할 수 있는 내부 의미 모델을 만드는 과정이다.

예를 들어 긴 문장을 읽고

A → B

C일 때만 A → B

A와 B는 별개

실제 변화 - 자연적으로 발생할 변화 = 제도 효과

등의 구조로 압축하여 처리할 수 있다.

중요한 것은 특정 도식이나 표현 방식을 사용하는 것이 아니다.

학생마다 다른 방식의 표상을 사용할 수 있다.

표상의 질은 다음을 기준으로 판단한다.

1. Information Fidelity
   - 중요한 정보가 보존되었는가

2. Relational Fidelity
   - 정보 간 관계가 정확하게 보존되었는가

3. Compression Efficiency
   - 불필요한 표현을 줄이고 핵심 구조로 압축했는가

4. Inferential Usefulness
   - 이후 이해와 추론에 실제로 사용할 수 있는 표상인가


# 5. Uncertainty Management

Uncertainty Management란,

> 아직 충분히 결정되지 않은 핵심 정보를 감지하고,
> 이를 성급하게 확정하지 않은 채 유지하다가,
> 이후 관련 정보가 등장했을 때 기존 이해와 연결하여
> 해소하거나 수정하는 능력이다.

좋은 독자는 읽는 동안 다음 세 가지를 동시에 관리한다.

- 지금 알게 된 것
- 아직 알 수 없는 것
- 뒤에서 확인해야 할 것

예:

A는 X만으로 설명되지 않는다.

학생의 적절한 상태:

A ≠ X만으로 설명
→ 그렇다면 A는 무엇으로 설명되는가?
→ ?

이후

A는 Y와 Z의 상호작용으로 발생한다.

라는 정보가 등장하면,

기존의 ?
→ Y + Z

로 연결한다.

과정은 다음과 같다.

미결 정보 감지
→ 불확실성 유지
→ 관련 후속 정보 탐지
→ 기존 심적 표상과 연결
→ 불확실성 해소 / 모델 수정


# 6. 독해의 5단계 학습 구조

## Phase 1. Input Resource

글을 읽고 문제를 수행하기 전에 필요한 기초 자원과 과제 수행 조건을 다루는 단계이다.

### 1) 어휘

문장과 지문을 이해하는 데 필요한 단어 및 개념어의 의미를 파악한다.

### 2) 배경지식

글에서 전제하거나 활용하는 개념과 맥락을 이해하는 데 필요한 사전 지식이다.

### 3) Task Control

본 프로젝트에서 사용하는 용어.

문제가 학생에게 정확히 무엇을 요구하는지 인식하고,
풀이 과정 동안 그 요구를 유지하며,
최종 답이 처음 요구된 task와 일치하는지 확인하는 능력이다.

예:

- '적절한 것' / '적절하지 않은 것' 구분
- 판단 대상 확인
- 문제에서 주어진 기준 확인
- 개수 조건 확인
- 문제 요구를 잘못 읽는 실수 방지


# Phase 2. Local Processing

개별 문장을 정확하게 처리하고,
문장 내부의 정보를 의미 있는 심적 표상으로 변환하는 단계이다.

### 1) 개별 문장의 논리적 구조 파악

다음 요소를 정확하게 처리한다.

- 주체 / 대상
- 조건 / 예외
- 부정 / 이중 부정
- 범위
- 일부 / 전체
- 가능 / 필연
- 원인 / 결과
- 비교 대상
- 시간적 순서
- 지시 대상
- 명제 강도
- 개념 간 구분

### 2) 개별 문장의 심적 표상 형성

긴 언어 정보를 핵심 요소와 관계로 압축하여
활용 가능한 내부 의미 구조를 형성한다.

핵심 과정:

정보 단위 추출
→ 관계 파악
→ 계층화
→ 압축
→ 핵심 정보 보존
→ 심적 표상 형성

### 3) 정보 상태 인지

현재 문장에서

- 무엇이 확정되었는지
- 무엇이 아직 미결인지
- 무엇을 이후 확인해야 하는지

를 구분한다.


# Phase 3. Global Model Construction

여러 정보와 문장을 연결하여
글 전체에 대한 일관된 의미 모델을 형성한다.

### 1) 복합 심적 표상 형성

여러 개의 개별 정보 단위를 동시에 유지하면서
하나의 상위 의미 구조로 묶는다.

### 2) 문장 간 관계 연결

다음과 같은 관계를 파악한다.

- 주장 - 근거
- 원인 - 결과
- 대조
- 양보
- 일반 - 구체
- 문제 - 해결
- 조건 - 결과
- 개념 - 사례
- 기존 주장 - 반론
- 정보 추가 / 수정

### 3) 정보 유지

앞에서 중요하게 처리한 정보를
뒤 문장을 읽을 때까지 working model에 유지한다.

### 4) 정보 통합

새로운 정보를 기존 심적 표상과 연결한다.

### 5) Model Updating

새로운 정보가 기존 이해와 충돌하거나
범위를 제한하는 경우 기존 모델을 수정한다.

### 6) 지문의 거시적 흐름 인지

문단과 문장을 하나의 전체 구조로 통합하여

- 글의 중심 문제
- 핵심 주장
- 전개 방식
- 개념 관계
- 논증 구조

를 파악한다.


# Phase 4. Cognitive Control

독해 과정 전체를 감시하고 조절한다.

### 1) Information Value / Attention Allocation

모든 문장을 동일한 중요도로 처리하지 않는다.

현재 의미 모델의 불확실성을 크게 줄이거나,
기존 모델을 크게 수정할 가능성이 있는 정보에
더 많은 인지 자원을 할당한다.

즉,

> "무엇을 중요하게 읽어야 하는가"

를 판단하는 능력이다.

### 2) Inference Control

텍스트에 직접 제시된 정보와
독자가 추가한 추론을 구분한다.

구분 대상:

- 명시 정보
- 합리적으로 가능한 추론
- 근거가 약한 추론
- 과잉추론

Phase 3의 추론이
'정보를 연결하여 의미를 만드는 과정'이라면,

Phase 4의 추론 통제는
'그 추론이 텍스트가 허용한 범위를 넘어가지 않았는지 감시하는 과정'이다.

### 3) Uncertainty Monitoring

앞에서 생성한 미결 정보가

- 아직 해결되지 않았는지
- 뒤의 정보로 해결되었는지
- 새롭게 수정되어야 하는지

를 지속적으로 관리한다.

### 4) Metacognitive Monitoring

자신의 현재 이해 상태를 점검한다.

예:

- 내가 지금 이해하고 있는가?
- 어디가 불확실한가?
- 앞뒤 내용이 모순되지 않는가?
- 내가 임의로 추가한 내용은 없는가?

### 5) Error Detection & Repair

오류가 감지될 경우 다음 과정을 수행한다.

오류 감지
→ 원문 재검토
→ 오류 발생 지점 확인
→ 기존 심적 표상 수정
→ 전체 모델 재구성


# Phase 5. Application & Transfer

형성한 독해 능력을 실제 문제 해결과
새로운 지문에 적용하는 단계이다.

### 1) 문제 해결 적용

형성한 의미 모델을 이용하여

- 선택지 판단
- 사례 적용
- 추론
- 내용 일치 판단
- 관점 비교

등 실제 수능 문항을 해결한다.

### 2) Transfer

특정 훈련 지문에서 성공한 독해 방법을
처음 보는 소재와 새로운 구조의 글에서도
독립적으로 적용한다.

최종 목표는 AI가 없어도 학생 스스로
동일한 인지 과정을 수행하게 만드는 것이다.


# 7. 독해의 전체 과정

배경지식 / 어휘
↓
텍스트 입력
↓
Task 이해
↓
개별 문장 처리
↓
심적 표상 형성
↓
미결 정보 감지 및 유지
↓
새로운 정보 입력
↓
기존 정보와 통합
↓
심적 표상 유지 / 확장 / 수정
↓
전체 의미 모델 구축
↓
추론
↓
문제 해결

동시에 Cognitive Control은
전체 과정을 지속적으로 감시한다.


# 8. 주요 오류 유형

현재 주요 오류를 다음과 같이 가정한다.

### 1) Literal Misreading
텍스트의 표현 자체를 잘못 읽음.

예:
가능하다 → 반드시 그렇다

### 2) Condition Loss
조건 또는 예외가 심적 표상에서 사라짐.

### 3) Scope Distortion
일부 → 전체 등 적용 범위를 왜곡함.

### 4) Relation Distortion
인과, 대조, 비교 등의 관계를 잘못 형성함.

### 5) Representation Failure
개별 정보는 알고 있으나
이를 하나의 심적 구조로 형성하지 못함.

### 6) Representation Information Loss
압축 과정에서 중요한 조건·범위·관계를 잃음.

### 7) Unsupported Inference
텍스트에 없는 내용을 추가함.

### 8) Integration Failure
앞뒤 정보를 서로 연결하지 못함.

### 9) Uncertainty Management Failure
미결 정보를 감지·유지하지 못하거나
근거 없이 성급하게 확정함.

### 10) Model Update Failure
새로운 정보가 등장해도
기존 의미 모델을 수정하지 않음.

### 11) Viewpoint Confusion
저자, 학자 A, 학자 B 등의 관점을 혼동함.

### 12) Task Control Failure
문제의 요구 자체를 잘못 인식하거나 유지하지 못함.


# 9. Reading Loss

독해 결과를 단순 정답 / 오답으로 평가하지 않는다.

텍스트를 읽은 뒤 학생이 형성한 의미 모델과,
텍스트가 허용하는 목표 의미 구조 사이의 차이를 측정한다.

정의:

Z* = 텍스트가 허용하는 목표 의미 모델

Zs = 학생이 실제로 형성한 의미 모델

L = 두 의미 모델 사이의 차이

이를

L_reading = D(Zs, Z*)

로 표현할 수 있다.

D는 단순한 문장 유사도가 아니다.

텍스트의 의미와 관계가 얼마나 보존되었는지를 평가한다.


# 10. Reading Loss Vector

초기에는 하나의 점수보다
여러 dimension의 loss를 별도로 측정한다.

L =
w1 L_meaning
+ w2 L_relation
+ w3 L_constraint
+ w4 L_inference
+ w5 L_integration
+ w6 L_update


### L_meaning

핵심 명제와 정보가 얼마나 보존되었는가.


### L_relation

정보 간 관계를 얼마나 정확하게 형성했는가.

예:

인과
대조
포함
비교
조건
주장-근거


### L_constraint

원문의 의미를 제한하는 정보를 얼마나 보존했는가.

예:

조건
범위
부정
가능성
필연성
예외


### L_inference

텍스트가 허용하는 추론의 범위를 벗어났는가.


### L_integration

이전 정보와 새로운 정보를 적절하게 연결했는가.


### L_update

새로운 정보에 따라 기존 의미 모델을 적절하게 수정했는가.


# 11. Z*의 정의

Z*는 하나의 '정답 도식'이 아니다.

같은 글을 정확하게 읽은 사람들도
서로 다른 형태의 심적 표상을 형성할 수 있기 때문이다.

따라서 Z*는 특정 문장이 아니라
다음과 같은 semantic constraints의 집합으로 정의한다.

- Required Propositions
- Required Relations
- Required Constraints
- Allowed Inferences
- Forbidden Inferences
- Open Uncertainties
- Required Model Updates

학생의 Zs가 이러한 의미적 제약을
얼마나 보존했는지를 평가한다.


# 12. Ground Truth

각 지문에는 가능한 경우 Human-Verified Ground Truth를 구축한다.

예:

Passage ID

Target Skill

Core Proposition

Required Relations

Critical Conditions

Scope

Allowed Inference

Invalid Inference

Open Uncertainty

Required Model Update

Expected Misreading

Expected Over-inference


Ground Truth 생성 방식은 초기에는 다음 방식을 사용한다.

평가원 실제 지문
→ AI 1차 분석
→ 인간 검수
→ Reading Standard 도출
→ AI가 훈련 지문 생성
→ AI Ground Truth 생성
→ 인간 검수
→ Verified Content 저장


# 13. AI 평가 방식

LLM에게 단순히

"학생 답변을 100점 만점으로 평가하라"

고 요구하지 않는다.

대신 다음 순서로 평가한다.

1. 학생이 형성한 핵심 명제 추정
2. 학생이 형성한 관계 추정
3. Ground Truth와 일치하는 정보 확인
4. 누락된 정보 확인
5. 왜곡된 정보 확인
6. 추가된 정보 확인
7. 각 Reading Loss dimension 평가
8. 가장 중요한 loss 선택
9. 해당 loss를 줄이기 위한 최소 질문 생성


초기 점수 체계는 연속적인 0~100보다
간단한 ordinal scale을 사용할 수 있다.

0 = 문제 없음
1 = 경미한 손실
2 = 의미 있는 손실
3 = 핵심 의미를 바꾸는 손실

데이터가 축적된 이후
연속적인 scoring 또는 별도 prediction model을 고려한다.


# 14. AI Coaching Principle

AI의 역할은 정답을 설명하는 것이 아니다.

기본 구조:

학생의 독립적 사고
→ 사고 외현화
→ Student Model 추정
→ 핵심 loss 확인
→ 최소한의 AI 질문
→ 학생 재검토
→ Self-Correction
→ 수정된 Student Model
→ Loss 재측정


AI는 한 번에 하나의 핵심 오류만 다룬다.

학생이 틀렸을 때 바로

"조건을 놓쳤다"

라고 알려주기보다,

학생이 해당 오류를 스스로 발견하도록
질문의 범위를 점진적으로 좁힌다.


# 15. Scaffold Level

학생이 스스로 수정하기 위해
얼마나 많은 도움이 필요한지도 별도로 기록한다.

Independent
- 도움 없이 정확하게 처리

Self-Corrected L1
- 가벼운 질문 후 수정

Self-Corrected L2
- 확인해야 할 정보의 범위를 좁힌 후 수정

Self-Corrected L3
- 비교 선택지 등 구조화된 힌트 후 수정

Failed
- 충분한 도움 후에도 수정하지 못함


같은 Reading Loss를 보이는 학생도
필요한 Scaffold Level이 다르면
교육적으로 다른 상태로 본다.


# 16. Coaching Loss

단순히 학생의 최종 Reading Loss만 줄이는 것이
서비스의 목표는 아니다.

AI가 정답을 직접 알려주면
최종 loss는 쉽게 감소할 수 있지만
학생의 독해력이 향상되었다고 볼 수 없다.

따라서 장기적으로는

L_coach
=
L_reading
+
λ L_scaffold

처럼,

학생이 얼마나 적은 도움으로
스스로 Reading Loss를 감소시키는지도 고려할 수 있다.


# 17. 학생 데이터

학생별로 다음 데이터를 축적한다.

- Student ID
- Passage ID
- Task Type
- Target Skill
- Difficulty
- Student Initial Response
- Student Initial Mental Model
- Student Representation
- Evidence Selected
- Initial Answer
- Reading Loss Vector
- Error Type
- AI Question
- Scaffold Level
- Student Revised Response
- Revised Mental Model
- Final Answer
- Self-Correction Result
- Confidence
- Additional Observation


특히 장기적으로 중요한 데이터는

학생의 초기 이해
→ 발생한 오류
→ AI가 한 질문
→ 학생의 수정 반응
→ Self-Correction 성공 여부

의 연결 데이터이다.


# 18. Reading Profile

충분한 데이터가 쌓이면 학생별 Reading Profile을 구성한다.

예상 주요 영역:

### Input Resource
- 어휘
- 배경지식
- Task Control

### Local Processing
- 조건 유지
- 범위 판단
- 명제 강도
- 인과
- 부정
- 문장 구조
- 심적 표상 형성
- 정보 상태 인지

### Global Model Construction
- 문장 관계
- 문단 관계
- 정보 유지
- 정보 통합
- 모델 업데이트
- 전체 구조 형성

### Cognitive Control
- 중요도 판단
- 추론 통제
- 미결 정보 유지
- 오류 감지
- Self-Correction

데이터가 부족한 영역은
'약함'으로 판단하지 않고

"추가 관찰 필요"

로 처리한다.


# 19. MVP Core Loop

MVP의 핵심 사용자 경험은 다음과 같다.

학습 과제 제시
↓
학생 독립적 읽기
↓
학생의 이해 / 답 / 근거 / 표상 외현화
↓
AI Student Model 추정
↓
Ground Truth와 비교
↓
Reading Loss 분석
↓
핵심 오류 하나 선택
↓
AI의 최소 질문
↓
학생 Self-Correction
↓
수정된 의미 모델 확인
↓
Reading Profile 업데이트
↓
다음 과제 추천


# 20. MVP 학습 유형

MVP에서는 다음 유형의 훈련을 조합한다.

### Type A. Sentence Accuracy

개별 고난도 문장의 정확한 의미를 처리한다.

### Type B. Mental Representation

복잡한 한두 문장을
학생 자신의 방식으로 구조화한다.

### Type C. Uncertainty Management

현재 확정된 정보와
아직 미결인 정보를 구분한다.

### Type D. Local Integration

짧은 단락에서 문장 간 관계를 연결한다.

### Type E. Model Updating

뒤의 정보에 따라
기존 심적 표상을 수정한다.

### Type F. Global Passage Model

긴 지문의 전체 의미 구조를 구성한다.

### Type G. Application

형성한 의미 모델을
실제 수능형 문제에 적용한다.


# 21. MVP Front Structure

## Main

- 나의 독해 구조 분석하기
- Phase 1. Input Resource
- Phase 2. Local Processing
- Phase 3. Global Model Construction
- Phase 4. Cognitive Control
- Application / Transfer


## Training Screen

좌측:
- 지문

우측:
- 문제
- 학생 응답
- 선택 근거
- 필요 시 자유 설명


## AI Analysis

학생 응답을 바탕으로

- Student Mental Model
- Reading Loss
- 주요 오류
- Self-Correction 가능성

을 분석한다.


## Feedback

단순 해설보다 다음을 중심으로 제공한다.

- 이번 글의 핵심 특성
- 학생이 잘 처리한 부분
- 손실 또는 왜곡이 발생한 부분
- 학생이 스스로 수정한 부분
- 다음 훈련 목표


## Reading Profile

누적 데이터를 통해

- 자주 발생하는 오류
- Self-Correction 수준
- 영역별 변화
- 다음 추천 훈련

을 제공한다.


# 22. Human과 AI의 역할

AI에게 독해 이론 자체를 전적으로 맡기지 않는다.

Human:

- 독해의 초기 representation 설정
- 평가원 지문 분석
- Reading Standard 설정
- Ground Truth 검수
- 교육적으로 중요한 기준 설정
- AI 판단 오류 검토

AI:

- 대규모 지문 분석
- Student Model 추정
- Ground Truth 비교
- 오류 후보 탐지
- 질문 생성
- 반복 패턴 발견
- 학생 데이터 분석


기본 개발 방향:

Human-defined initial model
→ AI analysis
→ Student data
→ Human verification
→ Reading Model revision


# 23. 데이터 기반 Reading Model 개선

현재의 taxonomy를 완성된 이론으로 간주하지 않는다.

향후 평가원 지문과 학생 데이터를 이용해
bottom-up 분석을 병행한다.

예:

평가원 지문
→ 문장별 Information Impact 분석
→ 의미 모델 변화가 큰 문장 추출
→ 반복되는 정보 구조 clustering
→ 기존 Reading Taxonomy와 비교
→ taxonomy 수정


장기적인 연구 질문:

- 어떤 문장이 의미 모델을 크게 변화시키는가?
- 중요한 문장에는 어떤 공통 구조가 존재하는가?
- 어떤 학생이 어떤 정보에서 반복적으로 loss를 보이는가?
- 어떤 AI 질문이 어떤 유형의 loss에서 Self-Correction을 가장 잘 유발하는가?


# 24. 모델 사용 전략

초기 MVP에서는 자체 Foundation Model을 개발하지 않는다.

우선:

상용 LLM
+
Human-Verified Ground Truth
+
Reading Model
+
Coaching Protocol

구조를 사용한다.

독자적인 핵심 자산은 우선 다음에 둔다.

- Reading Standard
- Ground Truth
- Error Taxonomy
- 학생 사고과정 데이터
- Reading Profile
- 어떤 질문이 Self-Correction을 유발하는지에 대한 데이터

향후 충분한 데이터가 축적되면

- Prompt / RAG 유지
- Fine-Tuning
- 별도 classifier
- Reward Model
- 자체 특화 모델

중 어떤 방식이 적절한지 검토한다.


# 25. 현재 해결되지 않은 핵심 문제

v0.1에서 아직 확정되지 않은 부분은 다음과 같다.

### 1. Z* 생성 방법

인간이 모든 Ground Truth를 직접 정의할 것인가,
AI가 먼저 분석하고 사람이 검수할 것인가.

현재 가설:
AI Draft + Human Verification


### 2. D(Zs, Z*)의 구현

LLM-as-a-Judge를 사용할 것인지,
별도의 semantic representation을 구축할 것인지,
향후 전용 prediction model을 학습할 것인지 검토가 필요하다.


### 3. Loss Weight

w1 ~ w6의 중요도를 어떻게 설정할 것인지 아직 결정하지 않는다.

초기에는 동일 가중치 또는
dimension별 독립 평가를 우선한다.


### 4. Reading Taxonomy의 타당성

현재 Phase와 오류 유형이
실제 학생 데이터에서도 독립적인 요소로 나타나는지 검증해야 한다.


### 5. Information Value

어떤 정보를 중요하게 읽어야 하는지를
정량화할 수 있는지 추가 연구가 필요하다.

Entropy
Surprisal
Mutual Information
Information Gain
Model Revision

등의 관점에서 분석 가능성을 검토한다.


# 26. MVP에서 검증할 핵심 가설

MVP의 목적은 완전한 학습 서비스를 만드는 것이 아니다.

다음 핵심 가설을 검증한다.

### H1

학생의 정오답만으로는 보이지 않는
반복적인 독해 오류 패턴을
학생의 사고과정 데이터에서 탐지할 수 있다.

### H2

LLM은 Human-Verified Ground Truth를 기준으로
학생의 주요 Reading Loss를 일정 수준 이상 안정적으로 탐지할 수 있다.

### H3

정답을 직접 제공하지 않고
오류에 맞는 질문을 제공하면
학생이 자신의 이해를 Self-Correct할 수 있다.

### H4

반복적인 훈련을 통해
특정 Reading Loss가 감소하는지를 관찰할 수 있다.

### H5

훈련된 독해 행동이
새로운 소재와 평가원 수준의 지문으로 Transfer될 수 있다.


# 27. 서비스의 최종 목표

Reading Trainer의 최종 목적은

AI가 학생보다 더 잘 읽는 모습을 보여주는 것이 아니다.

또한 학생이 AI에게 의존해
정답을 얻도록 만드는 것도 아니다.

최종 목표는

> 학생이 자신의 독해 과정을 외현화하고,
> AI의 도움을 통해 자신의 정보처리 오류를 관찰·수정하며,
> 반복 훈련을 통해 이러한 조절 과정을 점차 내부화하여,
> 최종적으로는 AI 없이도 스스로 정확한 의미 모델을 형성하는 독자가 되는 것

이다.


# 28. 핵심 시스템 요약

TEXT
↓
Human-Verified Ground Truth = Z*
↓
Student reads TEXT
↓
Student Mental Model = Zs
↓
Reading Loss = D(Zs, Z*)
↓
Loss Vector 생성
↓
가장 중요한 오류 선택
↓
AI 최소 개입
↓
Student Self-Correction
↓
Zs'
↓
Reading Loss 재측정
↓
Reading Profile Update
↓
Adaptive Next Training
↓
반복
↓
독립적인 독해 능력으로 Internalization