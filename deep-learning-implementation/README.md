# 법률가를 위한 딥러닝 구현 자습서

만든 것이 맞는지 재어 확인하기

권보원 엮음 · 1.0.1판(2026. 12. 27.)

- [화면본(HTML)](https://bowonkwon.github.io/AI-Assisted-Handbooks/deep-learning-implementation/)
- [인쇄본(PDF, 118쪽)](deep-learning-implementation-v1.0.1.pdf)
- [측정 스크립트와 원 출력](measurements/)

[『법률가를 위한 인공지능 코딩 자습서』](../ai-coding-for-lawyers/)의 후속편입니다. 파이썬과 PyTorch로 모델을 한 번 학습시켜 본 법률가를 독자로 봅니다. 설치 안내와 따로 모은 연습 문제는 없습니다. 만든 것이 맞는지 어떻게 확인하는가, 널리 권하는 관행은 정말 그런가를 다룹니다. 직접 잰 수는 [실측], 검증하지 않은 경험칙은 [경험], 확인하지 못한 것은 [미확인]으로 적었습니다.

## 차례

| 부 | 다루는 것 |
|---|---|
| 0~3부 | 서술 원칙, 환경과 도구, 직접 짤 것과 가져다 쓸 것, 디버거와 기록 |
| 4~6부 | 학습의 뼈대, 데이터, 평가·저장·재현 |
| 7~10부 | 남의 코드와 논문, 이미지 모델, 순차 데이터와 어텐션, 전이학습 |
| 11~12부 | 판별과 생성, 학습 분포 밖의 입력 |

## 이용 허락

엮은이에게 권리가 있는 글은 [CC BY-NC 4.0](../LICENSE), 본문의 코드와 측정 스크립트는 PolyForm Noncommercial 1.0.0입니다. 원문에서 옮긴 인용과 수치는 각 원저작자의 권리를 따릅니다. 동봉한 글꼴은 SIL OFL 1.1입니다.

## 만든 방식

엮은이가 생성형 AI(Claude)와 함께 엮었습니다. 코드는 실행했고, [실측]을 붙인 수는 직접 쟀습니다. 다른 AI 모델(OpenAI Codex)이 원고를 받아 실험을 다시 돌리고 인용을 원문과 대조했으며, 지적은 다시 확인해 반영했습니다. 그래도 틀린 서술이 남아 있을 수 있습니다. 찾으면 [Issues](https://github.com/BowonKwon/AI-Assisted-Handbooks/issues)로 알려 주십시오.

개인적으로 공부하며 엮은 것입니다. 엮은이가 속한 기관의 견해나 업무와는 관계가 없습니다.

## English

*Implementing Deep Learning: A Self-Study Guide for Lawyers* — Measuring Whether It Works · edited by Bowon Kwon · edition 1.0-en (December 27, 2026), translated from Korean edition 1.0.1

- [Read online](https://bowonkwon.github.io/AI-Assisted-Handbooks/deep-learning-implementation/en/)
- [PDF (140 pages)](en/deep-learning-implementation-v1.0-en.pdf)
- [Measurement scripts and raw output](measurements/) (shared by both editions; comments and labels are in Korean)

This is the sequel to [*AI Coding for Lawyers: A Self-Study Guide*](../ai-coding-for-lawyers/en/), for lawyers who have trained a model at least once with Python and PyTorch. It asks how to check that what you built is right, and whether widely recommended practices work as claimed. Figures measured for the book are marked [Measured], unverified rules of thumb [Experience], and what could not be checked [Unverified]. There are no installation instructions and no separate set of exercises.

Parts 0 to 3 cover the book's principles, the environment, what to write yourself, and the debugger and version control; Parts 4 to 6 training, data, evaluation, saving, and reproduction; Parts 7 to 10 other people's code and papers, image models, sequences and attention, and transfer learning; Parts 11 and 12 discrimination and generation, and inputs outside the training distribution.

Text to which the editor holds the rights is under [CC BY-NC 4.0](../LICENSE), code and measurement scripts under PolyForm Noncommercial 1.0.0, and the bundled fonts under SIL OFL 1.1. Quotations and figures taken from other works remain subject to the rights of their authors. How the book was made is described in its colophon. Errors may remain; please report them through [Issues](https://github.com/BowonKwon/AI-Assisted-Handbooks/issues).

In the English edition, code and program output are printed exactly as in the Korean edition; a line beginning "In English:" under a listing gives the meaning of the Korean where the text depends on it.

The editor compiled this book in the course of personal study. It has no connection with the views or work of any institution the editor belongs to.
