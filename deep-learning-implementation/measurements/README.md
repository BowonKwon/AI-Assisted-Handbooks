# 측정 스크립트와 원 출력

『딥러닝 구현 자습서』의 [실측] 표를 만든 코드와 그 출력입니다. 빨리 재려고 줄여 쓴 코드라 읽기 좋은 본보기는 아닙니다. 본보기는 본문의 코드 조각입니다.

| 폴더 | 내용 |
|---|---|
| `scripts/` | 이름의 `p` 다음 수가 부 번호입니다(`p8_res.py` 는 8부). `r` · `s` 로 시작하는 것은 더 잰 것이고 `r` 다음 수가 부 번호, `s5_*` 는 5부입니다. `common.py`(공통) · `law.py`(조문 데이터) · `run.py`(여러 씨앗을 나란히 실행) · `agg.py`(씨앗별 결과를 모아 평균과 짝지은 구간을 계산) |
| `outputs/` | 원 출력. 이름은 스크립트와 같고, `first_` · `more_` 는 먼저 잰 것과 더 잰 것, 그 뒤의 `re_` 는 같은 스크립트를 다시 돌린 것입니다 |

## 다시 돌리려면

- 환경: Python 3.13, PyTorch 2.14.0(CPU), torchvision 0.29.0, transformers 5.16.1.
- `scripts/` 안에서 실행합니다. 결과는 `../out/` 에 쓰므로 그 폴더를 먼저 만듭니다.
- 데이터 폴더는 환경 변수 `DL_DATA` 로 줍니다(없으면 `../data`). 그 안에 `MNIST/`(torchvision으로 받은 것), `shapes/`(합성 도형), `statutes/`(법령 조문 텍스트)를 둡니다. 도형을 만드는 코드와 조문 텍스트는 [앞 책의 실습 저장소](https://github.com/BowonKwon/AI-Coding-for-Lawyers)에 있습니다(`code/15/make_shapes.py`, `data/statutes/`).
- `../dl/` 에는 CIFAR-10과 개미·벌 사진(PyTorch 전이학습 튜토리얼의 데이터)을 둡니다. 데이터는 이 저장소에 넣지 않았습니다.
- 사전학습 가중치와 토크나이저는 torchvision과 Hugging Face의 배포본을 미리 받아 둡니다.
- 시간과 메모리는 컴퓨터마다 다르고, 정확도도 소수점 아래에서 달라질 수 있습니다.

코드는 [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)입니다.
