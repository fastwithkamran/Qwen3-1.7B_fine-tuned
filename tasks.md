# Tasks — Qwen Local Hackathon 2026 (South Asia Model)

**Hard Deadline:** Saturday, 28 November 2026 — 23:59 PKT (18:59 UTC)
**Repo:** `junaiddshaukat/finetune-anywhere`
**Target Entry Path:** `showcase/qwen-local-hackathon-2026/<your-slug>/`

---

## Phase 1: Accounts & Kickoff Setup (Tonight — ~20 mins)
- [ ] Create/verify **ModelScope** account (required to receive hackathon rewards)
- [ ] Create/verify **Hugging Face** account and generate a Write access token (for uploading model & dataset)
- [ ] Join the **Qwen Pakistan WhatsApp** community & locate the official submission form link from the event page (`https://luma.com/zymwkh7c`)
- [ ] Fork `https://github.com/junaiddshaukat/finetune-anywhere` to your GitHub account
- [ ] Choose your project slug (lowercase + hyphens, e.g. `south-asia-qa-qwen3`)

## Phase 2: Baseline Colab Run (Tonight — ~30 mins)
- [ ] Open the Colab starter notebook (`paths/colab/finetune_unsloth_colab.ipynb`) with **T4 GPU** runtime enabled
- [ ] Run the default recipe end-to-end once to verify Colab training, GGUF export, and the evaluation workflow work cleanly
- [ ] Save/note the exact Unsloth, TRL, Python, and base model revision details from the notebook output

## Phase 3: Curate & Validate the South Asia Dataset (Completed!)
- [x] Finalize your specific South Asia task: **South Asia Regional Accuracy + Abstention** across all 8 countries & 7 categories
- [x] Author 200 original, fact-checked examples in Chat JSONL format (`messages`: `system`, `user`, `assistant`) with zero external unlicensed scraping
- [x] Split cleanly with zero entity/prompt overlap (`build_dataset.py`):
  - [x] `data/train.jsonl` (160 examples)
  - [x] `data/valid.jsonl` (23 examples)
  - [x] `data/eval.jsonl` (17 **strictly held-out** examples)
- [x] Validate JSON, roles, token lengths (`max=423 <= 1024`), and zero duplicate/leakage errors
- [x] **Run Base Model Evaluation (Before):** Evaluated local `qwen3:1.7b` on all 17 `data/eval.jsonl` prompts -> **`2/17` (`11.8%`)** accurate (`outputs/base_eval_results.json`)

## Phase 4: Fine-Tuning on Colab T4 (Completed!)
- [x] Open `finetune_unsloth_colab.ipynb` in Google Colab with **T4 GPU** runtime enabled (`15,360 MiB`)
- [x] Run **Check the GPU** -> **Install Unsloth** -> **Settings and recipe** (`MODEL_ALIAS = 'starter'`)
- [x] In `USE_OWN_DATA`, upload `data/train.jsonl`, `data/valid.jsonl`, and `data/eval.jsonl`, validate, restart & train (`3` epochs, `120` steps, `200.8s`, peak `4.23 GiB`)
- [x] Download **`run-evidence.zip`** and **`Qwen3-1.7B.Q4_K_M.gguf` (`1.11 GB`)** from Colab
- [ ] Upload the fine-tuned adapter/GGUF to **Hugging Face** and/or **ModelScope** (verify link loads while signed out)

## Phase 5: Local Deployment via Ollama on Windows PC (Completed!)
- [x] Place `Qwen3-1.7B.Q4_K_M.gguf` beside [Modelfile](Modelfile) (includes official Qwen3 non-thinking `TEMPLATE`, `stop` tokens, and exact V2 `SYSTEM` prompt)
- [x] Import into Ollama (`ollama create south-asia-qwen3 -f Modelfile`) and verify template (`ollama show south-asia-qwen3 --modelfile`)
- [x] Run local 20-prompt **After** evaluation (`python eval_baseline.py --model south-asia-qwen3 --output outputs/tuned_eval_results.json`) -> **`19 / 20` (`95.0%`)**, up from **`5 / 20` (`25.0%`)** base (`3.35s–8.49s` per prompt)

## Phase 6: Demo Video & Public Repo (~1 hr)
- [ ] Create your own public GitHub repository for the project (code, dataset sample/link, `Modelfile`, before/after evaluation log, `README.md`)
- [ ] Record a **2–3 minute demo video** showing:
  - [ ] Problem statement & South Asia dataset overview
  - [ ] Real before vs. after comparison on unseen prompts
  - [ ] Model running locally on your Windows PC via Ollama
- [ ] Post the demo video publicly on **LinkedIn or X**:
  - [ ] Tag **M Junaid** and **Qwen Pakistan**
  - [ ] Include hashtag `#QwenLocalHackathon`
  - [ ] Copy the public post URL for `model.yaml`

## Phase 7: Final Hackathon Submission (Before Saturday 28 Nov, 11:00 PM PKT buffer!)
- [ ] In your fork of `junaiddshaukat/finetune-anywhere`, create branch `showcase/<your-slug>`
- [ ] Copy `showcase/_template/` to `showcase/qwen-local-hackathon-2026/<your-slug>/`
- [ ] Fill out `showcase/qwen-local-hackathon-2026/<your-slug>/model.yaml`:
  - [ ] `slug` matches folder name; `event` is `qwen-local-hackathon-2026`
  - [ ] `model_link`, `quantization`, `runtime`, `hardware_tested`, `demo_video`, `repo_link`, `before_after` all populated with real values
- [ ] Fill out `showcase/qwen-local-hackathon-2026/<your-slug>/README.md` using actual metrics, commands, hardware specs, and failure/limitation notes
- [ ] Confirm **no files over 5 MB** and **no model weights** are staged in the PR
- [ ] Open PR to `junaiddshaukat/finetune-anywhere` `main` titled `Showcase: <Your Project Name>` (use the showcase PR template)
- [ ] Check automated PR validation comment and fix any reported issues on the same branch
- [ ] **Submit the official Hackathon Google/Luma Form** (from WhatsApp / event page) linking your PR and demo
