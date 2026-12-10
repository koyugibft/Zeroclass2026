# Two-tower recommender: training report (2026-12-10)

Trained with the real title catalog (November 2026, 300 titles). These results
replace the earlier provisional run, which used a placeholder catalog.

| Test metric | Two-tower (epoch 10) | Popularity top 10 |
|---|---|---|
| HitRate@10 | 0.278 | 0.161 |
| NDCG@10 | 0.130 | 0.092 |

The two-tower model beats the popularity baseline on both metrics.
HitRate@10 was still rising at epoch 10.

## Setup
- Embedding size: 64
- Epochs: 10
- Batch size 256, learning rate 0.001, temperature 0.1, seed 42, CPU
- 300 titles, 599 members
- Item features: title ID, primary genre, title type
- Titles a member watched in training are excluded from their ranking
- One seed only
- Model file: `myFinal.pt` (PyTorch state dict)
