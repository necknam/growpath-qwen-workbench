# Qwen Factory

GrowPath의 로드맵 응답을 개선하기 위해 Qwen을 LoRA·QLoRA로 학습하고, 같은 입력으로 기본 모델과 학습 가중치의 출력을 비교합니다. Streamlit에서 실험과 평가를 확인하고, 실험 메타데이터는 Neon PostgreSQL에 저장합니다. 모델 가중치는 Hugging Face와 RunPod에서 관리합니다.

| 경로 | 역할 |
| --- | --- |
| [`configs/`](configs/) | 모델, 데이터, 학습 조건을 저장한 실험 설정 |
| [`data/production/curation_1500/`](data/production/curation_1500/) | 확정 학습 데이터 1,500건과 학습·검증·테스트 분할 |
| [`data/eval/prompts.app_v2.jsonl`](data/eval/prompts.app_v2.jsonl) | 모델 출력을 비교하는 공통 평가 입력 10개 |
| [`scripts/`](scripts/) | 학습 실행, 모델 출력 비교, Streamlit 대시보드 |
| [`dashboard/`](dashboard/) | 대시보드에서 사용하는 실험 결과 요약 |

## 로컬 대시보드

Python 3.12 환경에서 `qwen_factory` 폴더를 열고 [`.env.example`](.env.example)을 참고해 필요한 로컬 연결값을 `.env`에 설정합니다. Hugging Face와 Neon 연결값은 [연결 안내](../docs/FINETUNING_GUIDE.md#연결)에 정리돼 있습니다. 옆 `database/` 폴더를 별도로 실행할 필요는 없습니다.

```powershell
python -m pip install -r requirements.txt
streamlit run scripts/local_dashboard.py
```

Streamlit Community Cloud에서 새로 배포할 때는 `necknam/growpath-qwen-workbench`의 `main` 브랜치와 저장소 최상위 [`streamlit_app.py`](../streamlit_app.py)를 선택합니다. 외부 서비스 연결값은 Cloud Secrets에서 관리합니다.

## GPU 학습과 평가

Linux RunPod 환경에서 [`requirements-runpod.txt`](requirements-runpod.txt)를 사용합니다. B200에서 고속 커널을 사용한 실험의 추가 의존성은 [B200 환경 전환 기록](../docs/B200_고속커널_전환_20261023.md)에 정리돼 있습니다.

비교할 때는 입력과 생성 조건을 맞추고 모델, 가중치, 평가 입력 버전을 기록합니다. 공통 입력 10개 결과는 해당 사례에 대한 비교로 읽을 수 있습니다. 학습 준비, 재개, 출력 비교 단계는 [실행·평가 안내](../docs/FINETUNING_GUIDE.md)를 참고하세요.

## 실험 기록

| 실험 | 기록된 결과 |
| --- | --- |
| 27B `v_fin` | V18 LoRA 가중치를 기본 모델에 병합하고 공통 입력 10개를 다시 추론했습니다. 점수는 [V18 5차원 재평가](../docs/최신_평가_결과_보고서.md#v18-5차원-재평가)를 기준으로 합니다. |
| Qwen3.5-4B · 확장 3,000건 | B200에서 P01~P03 학습을 마쳤습니다. 프리셋별 비교 결과와 보존 범위는 아래 현황 문서에서 확인할 수 있습니다. |
| 이전 27B 개선 v4 | P01 비교는 품질 기준을 통과하지 못했습니다. 이후 별도 실행한 원본 P02~P06은 가중치 저장 기록으로 남아 있습니다. |

2026-10-28 기록 기준입니다. 상세 결과는 [평가 보고서](../docs/최신_평가_결과_보고서.md)와 [실험 현황](../docs/CODEX_HANDOFF.md), 저장 구조는 [팩토리 DB 안내](../docs/FACTORY_DATABASE.md)에 있습니다.
