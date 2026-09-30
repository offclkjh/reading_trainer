# Reading Trainer

아이패드에서 지문을 읽고 직접 필기한 뒤, 풀이 후 코칭과 수정 과정을 기록하는 독해 훈련 앱 구상이다. 현재 저장소에는 실행 가능한 **로컬 웹 MVP**와 설계 문서가 있다. 독해 지표와 사용할 LLM 제공자는 미정이다.

## 문서 구조

| 위치 | 역할 |
| --- | --- |
| [app.py](./app.py), [static](./static), [trainer](./trainer) | 로컬 MVP 서버, 읽기 화면, 분석·기록 모듈 |
| [dev-notes/sketch.md](./dev-notes/sketch.md) | 현재 제품 범위, 분석·코칭 루프, 데이터 흐름을 정한 개발 구상 |
| [dev-notes/llm-modularization.md](./dev-notes/llm-modularization.md) | 프롬프트, 데이터 계약, LLM 제공자 연결을 분리하는 개발 방향 |
| [guidelines/README.md](./guidelines/README.md) | 현재 교육·코칭 가이드라인의 목차와 상태 |
| [guidelines/reading-criteria.md](./guidelines/reading-criteria.md) | 독해를 판단할 때 볼 근거와 팀에서 정의할 지표의 자리 |
| [guidelines/coaching-policy.md](./guidelines/coaching-policy.md) | 풀이 후 코칭·재분석 루프와 도움 수준 기록 원칙 |
| [guidelines/worked-example.md](./guidelines/worked-example.md) | 한 회차가 어떻게 기록되는지 보여주는 가상 예시 |
| [archive/README.md](./archive/README.md) | 이전 기획서, 대화 기록, 원본 스케치·이미지의 보관 안내 |

## 문서를 읽는 순서

1. [개발 구상](./dev-notes/sketch.md)에서 현재 MVP 범위와 루프를 확인한다.
2. [가이드라인 목차](./guidelines/README.md)에서 독해 판단과 코칭 원칙을 확인한다.
3. 구현 방법을 결정할 때 [LLM 모듈화 개발 노트](./dev-notes/llm-modularization.md)를 참고한다.
4. [archive](./archive/README.md)는 과거 결정과 검토 과정을 확인할 때 사용한다.

현재 구상과 이전 자료가 다르면 현재 구상·가이드라인을 따른다. 가상 예시는 실제 학생 자료나 검수된 정답 자료가 아니다. 독해 지표, 점수, LLM 모델, 앱 기술 등 미정 항목은 문서에 있는 후보만으로 확정하지 않는다.

## 문서 갱신 원칙

- 제품 흐름이나 MVP 범위를 바꾸면 개발 구상을 갱신한다.
- 교육적 판단 기준이나 코칭 원칙을 합의하면 해당 가이드라인에 반영한다.
- 프롬프트·데이터 형식·모델 연결 방법은 개발 노트에 기록한다.
- 이전 자료는 보관하고, 현재 적용할 결정은 위 기준 문서에 명시한다.


## 실행 가능한 로컬 MVP

Python 3.12 이상에서 추가 패키지 없이 실행한다.

```bash
python3 app.py
```

브라우저에서 `http://127.0.0.1:8000`을 연다. 같은 네트워크의 아이패드로 개발 중인 서버에 접속하려면 `READING_TRAINER_HOST=0.0.0.0 python3 app.py`로 실행하고 컴퓨터의 로컬 IP와 포트 8000을 사용한다. 이 개발 서버에는 계정 인증이 없으므로 신뢰하는 로컬 네트워크에서만 사용한다. 학습 기록은 `.data/trainer.sqlite3`에 저장되며 Git에서 제외된다.

현재 구현은 단일 로컬 학습자의 지문 두 개를 제공하고, 지문 위 펜·형광펜 필기, 답·메모, 최초 제출 후 질문, 코칭 뒤 수정, 회차 기록을 지원한다. 제출마다 필기 전체를 원본 이벤트로 저장한다. 지문 내용도 회차를 만들 때 스냅샷으로 저장한다. 화면에 실제 제공한 질문은 계획과 별도 이벤트로 남는다.

`trainer/contracts.py`는 분석·코칭 결과의 공통 형식, `trainer/prompts.py`는 향후 모델용 프롬프트 초안, `trainer/analysis.py`는 교체할 분석 제공자 인터페이스와 로컬 데모 구현, `trainer/store.py`는 원본·분석·코칭 이벤트 저장을 담당한다. 현재 데모는 LLM을 호출하지 않고 답의 정오나 독해 능력을 판정하지 않는다. 제공자·모델을 정한 뒤 해당 인터페이스에 맞는 어댑터와 검수 자료를 추가해야 한다.

검증: `python3 -m unittest discover -s tests -v`.

아직 인증, 다중 사용자, 검수된 독해 지표, 실제 LLM 분석, 코칭 사례의 변화 판정은 구현하지 않았다. 이 기능을 확장할 때는 현재 가이드라인의 판단 보류와 독립 수행 구분 원칙을 유지한다.
