# Two-tower recommender: training report (2026-12-10)

**Status: provisional.** `catalog.csv` was not available, so training used a placeholder
catalog (one dummy genre and title type). This is effectively an ID-only model.
Do not use it downstream.

| Test metric | Two-tower (epoch 10) | Popularity top 10 |
|---|---|---|
| HitRate@10 | 0.074 | 0.161 |
| NDCG@10 | 0.034 | 0.092 |

The two-tower model does **not** beat the popularity baseline.

## Setup
- Embedding size: 64
- Epochs: 10
- Batch size 256, learning rate 0.001, temperature 0.1, seed 42, CPU
- 287 titles (those appearing in the interaction files), 599 members
- Model file: `myFinal.pt` (PyTorch state dict)

## To finalise
Rerun `two_tower.py` with the real `catalog.csv` and replace these numbers.
