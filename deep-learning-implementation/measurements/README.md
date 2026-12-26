# 측정 스크립트와 원 출력

[English below](#english)

『법률가를 위한 딥러닝 구현 자습서』의 [실측] 표를 만든 코드와 그 출력입니다. 빨리 재려고 줄여 쓴 코드라 읽기 좋은 본보기는 아닙니다. 본보기는 본문의 코드 조각입니다.

| 폴더 | 내용 |
|---|---|
| `scripts/` | 이름의 `p` 다음 수가 부 번호입니다(`p8_res.py` 는 8부). `r` · `s` 로 시작하는 것은 더 잰 것이고 `r` 다음 수가 부 번호, `s5_*` 는 5부입니다. `common.py`(공통) · `law.py`(조문 데이터) · `run.py`(여러 씨앗을 나란히 실행) · `agg.py`(씨앗별 결과를 모아 평균과 짝지은 구간을 계산) |
| `outputs/` | 원 출력. 이름은 대개 스크립트 이름에 실행 인자를 붙인 것입니다(`p9_pad_0_1.txt` 는 `p9_pad.py 0 1`). `more_` 는 더 잰 것, `re_` 는 같은 스크립트를 다시 돌린 것입니다 |

이름만으로 짝을 찾기 어려운 출력:

| 출력 | 스크립트 |
|---|---|
| `first_02` · `first_03` | `p4_loop.py` · `p4_loop2.py` |
| `first_05` · `first_06` | `p5_checks.py` · `p5b_checks.py` |
| `first_08` | `p6_checks.py` |
| `first_09` · `first_10` · `first_11` | `p12_msp.py` · `p12_single.py` · `p12_shift.py` |
| `more_r10_*` | `r10dist.py` |
| `p1_import` | 없음(명령 한 줄을 세 번 잰 것) |

`first_` 다음 수는 부 번호가 아니라 돌린 순서입니다. `p4_checks` · `p7_misc` · `p8_shape` · `p9_misc` · `p10_code` 의 출력은 2026-12-27에 다시 돌려 남긴 것입니다.

## 다시 돌리려면

- 환경: Python 3.13, PyTorch 2.14.0(CPU), torchvision 0.29.0, transformers 5.16.1.
- `scripts/` 안에서 실행합니다. 결과는 화면에 나옵니다. `run.py` 는 결과를 `../out/` 에 파일로 쓰고 `agg.py` 는 거기서 읽으므로, 이 둘을 쓰려면 그 폴더를 먼저 만듭니다.
- 데이터 폴더는 환경 변수 `DL_DATA` 로 줍니다(없으면 `../data`). `p12_shift.py` · `p12_msp.py` · `p12_single.py` 에는 첫 인자로, `s5_borrow.py` 에는 데이터 폴더와 CIFAR-10 폴더를 차례로 줍니다. `p5_checks.py` 의 인자는 도형 이미지 폴더, `p6_checks.py` 의 인자는 결과를 쓸 폴더입니다.
- 데이터 폴더에는 `MNIST/`(torchvision으로 받은 것), `shapes/`(합성 도형), `statutes/`(법령 조문 텍스트)를 둡니다. 도형을 만드는 코드와 조문 텍스트는 [앞 책의 실습 저장소](https://github.com/BowonKwon/AI-Coding-for-Lawyers)에 있습니다(`code/15/make_shapes.py`, `data/statutes/`).
- 10부는 CIFAR-10을 `../dl/cf/` 에서, 개미·벌 사진(PyTorch 전이학습 튜토리얼의 데이터)을 `../dl/hy/hymenoptera_data/` 에서 읽습니다. 데이터는 이 저장소에 넣지 않았습니다.
- 사전학습 가중치와 토크나이저는 torchvision과 Hugging Face의 배포본을 미리 받아 둡니다.
- 출력의 라벨 둘은 읽을 때 조심합니다. `p11.txt` 의 「0.9 이상 비율」은 0.9를 넘긴 비율입니다. `p9_pad_0_1.txt` 의 「128로 잘린 비율」(0.1432)은 학습에 쓴 조문 2,842개 가운데 128조각 이상인 것의 비율이고, 본문의 13.9%는 조문 3,789개 가운데 128조각을 넘은 것의 비율입니다(`p9_misc.txt`).
- 시간과 메모리는 컴퓨터마다 다르고, 정확도도 소수점 아래에서 달라질 수 있습니다.

코드는 [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)입니다.

## English

These are the scripts behind the [Measured] tables of *Implementing Deep Learning: A Self-Study Guide for Lawyers*, and their raw output. Both editions share them; comments and labels are in Korean. The code was written short to measure quickly and is not meant as a model to read. The listings in the book are.

- **`scripts/`**: the number after `p` is the part (`p8_res.py` belongs to Part 8). Files starting with `r` or `s` are additional measurements; the number after `r` is the part, and `s5_*` belongs to Part 5. `common.py` is shared code, `law.py` reads the statutes, `run.py` runs several seeds side by side, and `agg.py` collects the results by seed.
- **`outputs/`**: names are usually the script name plus its arguments (`p9_pad_0_1.txt` is `p9_pad.py 0 1`). `more_` marks additional measurements and `re_` a rerun of the same script. The second table above matches the names that do not follow this rule; the number after `first_` is the order of the runs, not the part. The outputs of `p4_checks`, `p7_misc`, `p8_shape`, `p9_misc`, and `p10_code` come from a rerun on December 27, 2026.

To run them again:

- Environment: Python 3.13, PyTorch 2.14.0 (CPU), torchvision 0.29.0, transformers 5.16.1.
- Run from inside `scripts/`. Results are printed on the screen. `run.py` writes them to files in `../out/` and `agg.py` reads them from there, so create that folder before using these two.
- Give the data folder in the environment variable `DL_DATA` (default `../data`). Pass it as the first argument to `p12_shift.py`, `p12_msp.py`, and `p12_single.py`, and pass the data folder and then the CIFAR-10 folder to `s5_borrow.py`. The argument of `p5_checks.py` is the folder of shape images, and that of `p6_checks.py` is the folder to write results to.
- The data folder holds `MNIST/` (downloaded with torchvision), `shapes/` (synthetic shapes), and `statutes/` (text of statutes). The code that makes the shapes and the text of the statutes are in the [practice repository of the earlier book](https://github.com/BowonKwon/AI-Coding-for-Lawyers) (`code/15/make_shapes.py`, `data/statutes/`).
- Part 10 reads CIFAR-10 from `../dl/cf/` and the ants-and-bees photographs (from the PyTorch transfer learning tutorial) from `../dl/hy/hymenoptera_data/`. The data are not included in this repository.
- Download the pretrained weights and tokenizers from torchvision and Hugging Face in advance.
- Two labels in the output need care. In `p11.txt`, 「0.9 이상 비율」 is the proportion strictly above 0.9. In `p9_pad_0_1.txt`, 「128로 잘린 비율」 (0.1432) is the proportion of the 2,842 training articles with 128 pieces or more; the 13.9% in the book is the proportion of all 3,789 articles with more than 128 pieces (`p9_misc.txt`).
- Time and memory differ from computer to computer, and accuracy can differ in the decimals.

The code is under [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0).
