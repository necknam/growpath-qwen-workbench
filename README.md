# GrowPath Qwen Workbench

GrowPath에서 사용한 Qwen LoRA 실험을 기록하고 PostgreSQL 자료를 관리하는 작업 공간입니다.

| 경로 | 다루는 작업 |
| --- | --- |
| [`qwen_factory/`](qwen_factory/) | Qwen 학습 설정, 공통 입력으로 비교한 모델 출력, Streamlit 실험 대시보드 |
| [`database/`](database/) | PostgreSQL 스키마와 자료 적재, pgvector, 백업·복원 |

## 자료를 확인하는 순서

- **자료 적재와 검색** — [DB 스키마·pgvector 안내](docs/DATABASE.md)에서 테이블과 검색 구성을 볼 수 있습니다. [DB 복원 절차](DB_복원.md)에는 로컬 실행과 복원이 정리돼 있습니다.
- **학습 설정과 평가 입력** — [Qwen Factory](qwen_factory/README.md)에서 학습·실행 방법을, [공통 평가 입력](qwen_factory/data/eval/prompts.app_v2.jsonl)에서 비교에 사용한 입력을 확인할 수 있습니다.
- **모델 출력 평가** — [V18 5차원 재평가](docs/최신_평가_결과_보고서.md#v18-5차원-재평가)에서 V18·gpt-6-luna의 같은 입력 10건 비교, V18 단독 200건 결과, Base 27B 비교 정정 내용을 확인할 수 있습니다. [기존 `v_fin` 입력별 출력 기록](docs/model_evaluation_reports/v_fin_27B_merged_f1827b00/)
- **팀 서비스 연동** — Ollama의 출력 구조가 달라졌을 때의 정규화와 과제 누락 보완은 [응답 정규화 PR #210](https://github.com/20260528-skn-family-ai-33/SKN33-Final-2Team/pull/210)과 [부분 재요청 PR #265](https://github.com/20260528-skn-family-ai-33/SKN33-Final-2Team/pull/265)에, 사용자 흐름과 담당 범위는 [GrowPath 기여 기록](https://github.com/necknam/Portfolio/blob/main/docs/growpath.md)에 있습니다.

## 저장소 구조

시트와 DB의 변경 이유, 로컬 반영 및 배포 기록은 [시트·DB 변경 기록](시트_DB_변경점.md)에 정리했습니다.

```text
project/
├── database/                 # 스키마·규정/자료 적재·벡터·전체 백업/복원
│   ├── config/               # paths.yaml · rules.yaml, 스킬 태그 유지
│   ├── scripts/              # 설치·백업·복원·서버 관리
│   ├── src/database/         # DB 모듈·마이그레이션·적재·벡터
│   ├── src/shared/           # DB에서 사용하는 공통 검증·스킬 매칭
│   ├── data/exports/         # Git 포함: 전체 DB 덤프·해시·pgvector
│   ├── data/regulations/     # 규정 원본
│   ├── data/local_db/        # Git 제외: 실제 PostgreSQL 파일
│   ├── load_data.py          # 공식 5종 자료 수집·적재
│   ├── diagnose_catalog.py   # API·DB 읽기 전용 진단
│   ├── requirements.txt
│   ├── .env                  # 각종 API 설정, Git 제외
│   └── .env.local            # 로컬 DB 설정, Git 제외
├── qwen_factory/             # Streamlit 실험 관리·학습·비교
│   ├── scripts/
│   ├── configs/
│   ├── data/production/curation_1500/ # 확정 1,500건·분할·출처
│   ├── data/eval/            # 공통 입력 10개, 버전별 보존
│   ├── requirements.txt
│   ├── requirements-runpod.txt
│   └── .env                  # HF·Neon·RunPod, Git 제외
├── docs/                     # 공통 DB 문서·학습 안내·ERD·참고 문서
├── DB_복원.md                # 새 PC 설치·전체 복원 안내
├── .gitignore                # 최상위에서 제외 정책 관리
├── .gitattributes
├── requirements.txt          # Cloud용 팩토리 의존성 진입점
└── streamlit_app.py          # Cloud용 팩토리 진입점
```

로드맵 UI·에이전트·학습 데이터 생성 코드는 제거했다. 업무 DB 테이블과 적재 데이터는 유지한다. 확정 학습 데이터의 중복 사본은 qwen_factory로 모았다. 두 영역은 서로의 Python 모듈을 import하지 않는다.

## 설치·실행

전체 DB 설치·복원은 [DB_복원.md](DB_복원.md)를 따른다. 기존 DB는 아래처럼 실행한다.

```powershell
cd database
python -m pip install -r requirements.txt
python scripts/local_db.py start
python scripts/db.py verify
```

팩토리는 별도 Python 3.12 가상환경을 권장한다.

```powershell
cd qwen_factory
python -m pip install -r requirements.txt
streamlit run scripts/local_dashboard.py
```

Streamlit Community Cloud에서 새로 배포할 때는 `necknam/growpath-qwen-workbench`의 `main` 브랜치와 최상위 `streamlit_app.py`를 선택한다. Cloud Secrets는 별도로 설정한다. GPU용 `requirements-runpod.txt`는 RunPod Linux에서 사용한다.

## 데이터와 현재 실험

로컬 PostgreSQL 17.11 + pgvector 0.8.2, 팩토리 Neon PostgreSQL 18.6을 사용한다. 전체 DB 백업과 확정 학습 데이터는 Git에 포함한다. 실제 실행 DB 폴더·.env·토큰·로그·모델 가중치는 제외한다.

개선 v4 P01 비교와 별도 승인된 복구 원본 P02~P06 학습은 완료됐다. 현재 상태는 [핸드오프](docs/CODEX_HANDOFF.md)를 따른다. [학습·비교 실행 기준](docs/학습_비교_실행기준_20261023.md)은 당시 실험 조건을 보존한 문서이며 새 학습 실행 지시가 아니다.

최종 기록(2026-10-28):
- **27B `v_fin` 병합·평가** — V18 LoRA 가중치를 기본 모델에 병합하고 [Hugging Face 모델](https://huggingface.co/Ssum-mer/qwen3.8-27b-growpath-v18)을 올렸습니다. 변경한 공통 입력 10건으로 A100 BF16 추론을 실행했고, 평가 결과를 Streamlit과 Neon DB에 반영했습니다. 점수는 [V18 5차원 재평가](docs/최신_평가_결과_보고서.md#v18-5차원-재평가)를 기준으로 합니다. [10건의 출력 기록](docs/model_evaluation_reports/v_fin_27B_merged_f1827b00/)
- **Qwen3.5-4B 확장 3,000건 P01~P03 완료**: `Qwen/Qwen3.5-4B` 확장 3,000건 학습(P01, P02, P03) 및 1단계~4단계 비교 보고서(`docs/model_evaluation_reports/`)와 대시보드 연동을 완료했다. 상세 내역은 [파인튜닝 히스토리](docs/파인튜닝_히스토리.md) 및 [최신 평가 결과 보고서](docs/최신_평가_결과_보고서.md)를 참조한다.

project_v2는 별도 로컬 저장소이며 push 금지다. 기존 project P01 실행 설정은 별도 유지한다.

- [로컬 DB 테이블·벡터](docs/DATABASE.md)
- [팩토리 Neon DB](docs/FACTORY_DATABASE.md)
- [학습·평가 안내](docs/FINETUNING_GUIDE.md)
- [현재 상태·남은 일](docs/CODEX_HANDOFF.md)
- [ERD 최종](docs/ERD_최종.html)
- [HTML 통합 보고서](docs/DB_데이터_파인튜닝_통합보고서.html)
