# Evaluation report

Model: Qwen2.5-0.5B-Instruct GGUF Q4_K_M (0.5B, open-source, local llama.cpp).
Document: KCT B.Tech AI & DS syllabus, 175 pages.
Questions: 25 (10 easy, 10 hard, 5 not-in-document), self-written.
Scoring: keyword-based correctness (at least half of expected keywords);
hallucination = answered with zero expected keywords, or answered a
not-in-document question instead of refusing. Human spot-check recommended.

| Config | Accuracy | Avg seconds | Hallucination rate | Peak memory MB |
|---|---|---|---|---|
| Baseline: chunk 320, top-2, original retrieval | 0.56 | 8.842 | 0.44 | 721.5 |
| After: stopword + page-dedupe retrieval, chunk 320, top-2 | 0.52 | 7.928 | 0.44 | 682.0 |

Change made: question-word stopwords + page deduplication (same model, same chunk/top-k). Also tried chunk 180/top-4: accuracy 0.36, 17.9s — rejected. Accuracy change is one question (noise at n=25); latency and memory improved.

## Three worst failures
- Q1 (easy): What degree programme is this syllabus for?
  Expected: B.Tech Artificial Intelligence and Data Science
  Got: NOT_IN_DOCUMENT
- Q2 (easy): Which university is the programme affiliated to?
  Expected: Anna University, Chennai
  Got: KCT
- Q4 (easy): How many total credits are in Semester I?
  Expected: 21 credits
  Got: 14

## Fixes next
1. Table-aware chunking: course-code/credit rows split across chunks.
2. Hybrid retrieval (BM25 + embeddings) for synonym-heavy hard questions.
3. Larger local model (Qwen2.5-1.5B/3B) where laptop RAM allows; re-measure.
