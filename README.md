# On-Device Syllabus Assistant — Reducate.ai AI Intern Assignment

A question-answering assistant over a 175-page public B.Tech AI & Data Science
syllabus that runs **fully on a laptop**: TF-IDF retrieval + a small open-source
language model (<4B parameters) via llama.cpp (GGUF) or Ollama.
**No paid API. No cloud model.** Every answer cites syllabus pages, and
questions outside the document return `NOT_IN_DOCUMENT`.

## Document
- KCT B.Tech Artificial Intelligence and Data Science, Curriculum & Syllabi
  R2018 (Batch 2021 onwards), affiliated to Anna University, AICTE approved.
- Source: https://kct.ac.in/wp-content/uploads/2024/03/R2018A-2021-Batch-onwards.pdf
- 175 pages. Download it to `data/syllabus.pdf` (see `data/README.md`);
  it is not committed to GitHub as a third-party binary document.

## Run in under 10 minutes
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
mkdir -p models
curl -L -o models/qwen2.5-0.5b-instruct-q4_k_m.gguf \
  https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf
python src/assistant.py "What is the prerequisite for Reinforcement Learning?"
```
Alternative: install Ollama, `ollama pull qwen2.5:1.5b`, `ollama serve`, then run
the same command (the code auto-detects Ollama on localhost:11434).
If no local model is found, it falls back to clearly-labelled extractive mode.

## How it works
1. `pypdf` extracts text page by page (page numbers preserved).
2. Pages are chunked (320 words, 40-word overlap).
3. TF-IDF retrieval returns top-2 passages; a score gate returns
   `NOT_IN_DOCUMENT` for out-of-scope questions before the model is called.
4. The local SLM answers only from those passages and must cite `[p.N]`.

## Evaluation
25 self-written questions (10 easy / 10 hard / 5 not-in-document) in
`eval/questions.json`. Run: `python src/evaluate.py`
Outputs `eval/evaluation.csv` + `eval/results.json` with accuracy, average
response time, peak memory, hallucination rate, and a before/after table
(baseline vs improved retrieval, same chunk/top-k). See `docs/evaluation-report.md`.

## Submission files
- `submission/evaluation.xlsx`, `submission/university-scoring.xlsx`
- `submission/one-page-note.pdf`
- `docs/video-scripts.md` (3-min pitch + 1–2 min interview)
- `docs/submission-checklist.md`

## Honest limitations
Built and tested in a Linux cloud workspace because the author currently has
no laptop; the same commands run on any laptop with Python 3.10+.
A laptop with webcam is required for the internship role and demo recording.
Small models can still misread tables; citations let a human verify in seconds.
