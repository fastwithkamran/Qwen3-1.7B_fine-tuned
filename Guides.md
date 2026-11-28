# Guide Analysis & Operational Playbook (`finetune-anywhere`)

> Synthesized from `finetune-anywhere` guides (`00-start-here` through `07-share-your-model`, `choose-your-tool`, and `faq`) and mapped directly to our **South Asia Qwen3-1.7B** hackathon workflow.

---

## 1. Core Principles & Reality Checks (`00-start-here` & `faq`)

1. **What Fine-Tuning Actually Does:**
   - Fine-tuning teaches a repeated **style, output behavior, regional grounding, and abstention habit**—it is **not** a reliable infinite database for arbitrary changing facts.
   - *Project implication:* In our submission `README.md`, explicitly state that while fine-tuning fixes South Asia regional blind spots and false-premise hallucinations on our tested domain, a 1.7B model is still not a substitute for retrieval on live/exhaustive facts.
2. **LoRA vs. QLoRA vs. GGUF Quantization:**
   - **LoRA** freezes base weights and trains small adapters (needs exact matching base model).
   - **QLoRA** loads the base in 4-bit during training to save GPU VRAM (activations still consume memory).
   - **Training-time 4-bit (bitsandbytes) != Portable GGUF:** You must export a merged model → `Q4_K_M` GGUF and **re-evaluate the quantized GGUF itself** locally before claiming final scores.
3. **Evidence Over Loss Curves:**
   - Decreasing training loss only means training data got easier—it does **not** prove generalization.
   - Always score held-out `eval.jsonl` (unseen prompts) with a pre-defined rubric, and **report every remaining failure/limitation**.

---

## 2. Model Selection & Thinking Mode (`01-pick-a-model` & `configs/models.yaml`)

| Alias | HF Model | Params | FP16 | 8-bit | 4-bit (`Q4_K_M`) | Fit for Our PC (7.94 GB RAM) |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `tiny` | `Qwen/Qwen3-0.6B` | 0.6B | 1.20 GB | 0.60 GB | 0.33 GB | Fastest CPU fallback |
| **`starter`** | **`Qwen/Qwen3-1.7B`** | **1.7B** | **3.40 GB** | **1.70 GB** | **0.94 GB** | **Selected — fits comfortably in 7.94 GB RAM** |
| `larger` | `Qwen/Qwen3-4B` | 4.0B | 8.00 GB | 4.00 GB | 2.20 GB | Too heavy for smooth local CPU demo |

- **License:** Apache-2.0 across all three text models.
- **Why Qwen3 (not Qwen3.5):** Small Qwen3.5 models (0.8B/2B/4B) are multimodal (`image-text-to-text`); `Qwen3` text models share a unified pipeline across Unsloth, llama.cpp, and Ollama.
- **`enable_thinking=False` Rule:** All starter recipes disable Qwen3 thinking blocks and persist that in the saved tokenizer chat template (including GGUF exports). Never strip answers arbitrarily; verify the exported GGUF doesn't emit `<think>` blocks.

---

## 3. Dataset Rules & Anti-Leakage (`02-make-a-dataset`)

- **Size target:** 100–500 clean examples (`train.jsonl` + `valid.jsonl` + 10–20 strictly held-out `eval.jsonl`). *(Ours: `160 / 23 / 17 = 200`.)*
- **Format:** Chat JSONL (`system` → `user` → `assistant`), keeping conversations under `max_seq_length = 1024`.
- **System prompt consistency:** Must be identical across training, Colab eval, local Ollama `Modelfile`, and `eval_baseline.py` / `compare.py`.
- **Validation & Leakage:**
  - `scripts/validate_dataset.py` checks JSON validity, role alternation, non-empty text, duplicates, repeated prompts, and exact cross-file prompt overlap.
  - Because automated checks only catch *exact* prompt matches, **entities in `eval.jsonl` must also be manually kept out of `train.jsonl` and `valid.jsonl`** (already enforced in our `build_dataset.py`).
- **Rights:** Use only permitted/original data; strip any credentials or personal details.

---

## 4. Training Configuration (`03-train` & `choose-your-tool`)

- **Chosen Path:** **Google Colab T4 GPU with Unsloth** (`paths/colab/finetune_unsloth_colab.ipynb`), because our Windows PC lacks a modern CUDA training GPU (Quadro K4000) and WSL2 CUDA training isn't applicable.
- **Starter Hyperparameters:**
  - LoRA Rank `r = 16`, Alpha `32`
  - Learning rate: `2e-4` (`0.0002`)
  - Epochs: `3`
  - Max sequence length: `1024`
  - Microbatch: `1`, Gradient accumulation: `4` (effective batch = 4)
  - Seed: `42`
- **Training Pitfalls to Watch:**
  - **Do not overtrain:** Repeating small datasets too many epochs causes verbatim memorization or repetitive loops. Watch `valid.jsonl` loss.
  - **Template mismatch:** Always let Unsloth/TRL apply `tokenizer.apply_chat_template(..., enable_thinking=False)`. Never double-wrap special tokens.
  - **Colab disconnect protection:** For the real South Asia run, set `SAVE_TO_DRIVE = True` so checkpoints/evidence persist if Colab resets; if GGUF export fails on disk/RAM, still run the **Download evidence** cell first (`run-evidence.zip` + adapter are saved before export).

---

## 5. Quantization & Local Execution (`05-quantize` & `06-run-locally`)

- **Export Format:** `Q4_K_M` (`finetuned-q4_k_m.gguf`) via Unsloth's `model.save_pretrained_gguf(..., quantization_method="q4_k_m")`.
  - Use `Q5_K_M` or `Q8_0` only if `Q4_K_M` shows quality degradation on `eval.jsonl` and RAM allows.
- **Ollama Setup (our chosen local runtime, `0.40.16` on Windows, `OLLAMA_MODELS=D:\OllamaModels`):**
  - Required `Modelfile` alongside `./finetuned-q4_k_m.gguf`:
    ```dockerfile
    FROM ./finetuned-q4_k_m.gguf
    PARAMETER temperature 0
    PARAMETER num_ctx 2048
    PARAMETER stop "<|im_end|>"
    PARAMETER stop "<|im_start|>"
    ```
  - **Critical Template Warning:** Do **not** overwrite Ollama's auto-imported chat template with a custom `TEMPLATE` block unless Ollama fails to recognize the GGUF template. Inspect with:
    ```powershell
    ollama show south-asia-qwen3 --modelfile
    ```
  - **Commands to import & test:**
    ```powershell
    ollama create south-asia-qwen3 -f Modelfile
    ollama run south-asia-qwen3
    ```
  - **API Evaluation:** Serve on `http://127.0.0.1:11434` (localhost only), pass the exact dataset `system` message, `temperature: 0`, and `num_ctx: 2048` (matching `eval_baseline.py`).

---

## 6. Evaluation Protocol (`04-evaluate`)

- **Fair Comparison Rule:** Evaluate **base `qwen3:1.7b`** vs. **quantized tuned `south-asia-qwen3`** (`Q4_K_M`) on the **exact same 17 unseen prompts** in `data/eval.jsonl` using identical `system` prompt, `temperature=0`, and `num_ctx=2048`.
- **Evidence Artifacts to Keep:**
  - From Colab: `run-evidence.zip` (`comparison.md`, `comparison.json`, `run.json`, `training-log.json`).
  - From Local PC: `outputs/base_eval_results.json` (already captured: **`2 / 17`**) and `outputs/tuned_eval_results.json` (to be captured after Ollama import).
- **What to Document in Submission `README.md`:**
  - Exact base HF ID + revision (`Qwen/Qwen3-1.7B`, `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`), dataset counts & split method, Colab T4 hyperparameters & software versions, training duration, local PC specs (`Windows 10`, `7.94 GB RAM`, `Ollama 0.40.16`, `Q4_K_M`), exact before/after outputs + score, and remaining failures/limitations.

---

## 7. Publishing & Hackathon Submission (`07-share-your-model` & `showcase/README.md`)

1. **Hub Upload (Hugging Face & ModelScope):**
   - Never commit weights (> 5 MB) or tokens to GitHub.
   - Upload merged/GGUF model + complete Model Card (`README.md`) to **Hugging Face** and/or **ModelScope** (`huggingface-hub` or `modelscope` CLI).
   - **Verify while signed out** (incognito browser) that the public model URL and files load properly.
   - **ModelScope account is mandatory** to receive hackathon winner rewards.
2. **Demo Video (2–3 minutes):**
   - Show the quantized model running locally via Ollama on your Windows PC + real before/after prompts.
   - Post publicly on **LinkedIn or X**, tagging **M Junaid** and **Qwen Pakistan**, with `#QwenLocalHackathon`.
3. **GitHub PR + Form (before Saturday, 28 Nov 2026, 23:59 PKT / 18:59 UTC):**
   - Fork `junaiddshaukat/finetune-anywhere`, add only `showcase/qwen-local-hackathon-2026/<slug>/model.yaml` and `README.md`.
   - Open PR titled `Showcase: <Project Name>` and fix any automated PR check warnings.
   - Submit the official hackathon form from the Qwen Pakistan WhatsApp group / Luma page.

---

## 8. Quick Troubleshooting Reference (`faq`)

| Symptom | Most Likely Cause | Fix |
| --- | --- | --- |
| Model repeats itself endlessly | Missing `<\|im_end\|>` / `<\|im_start\|>` stop tokens or overtraining | Add `PARAMETER stop` lines in `Modelfile`; check template & reduce epochs |
| Model ignores fine-tune | Wrong system prompt, mismatched template, or adapter not merged | Match exact dataset `system` prompt; verify `ollama show --modelfile` |
| Model outputs `<think>...</think>` | Runtime applied default thinking template | Ensure `enable_thinking=False` in Colab export & `"think": False` in API calls |
| Ollama fails to load GGUF | Downloaded raw adapter or bitsandbytes 4-bit instead of merged `Q4_K_M` GGUF | Export merged GGUF (`quantization_method="q4_k_m"`) and retry |
| Colab OOM during training | Sequence length or batch size too high | Keep `max_seq_length=1024`, `per_device_train_batch_size=1`, `gradient_accumulation_steps=4` |
| Colab export fails near the end | Temporary disk/RAM full during GGUF conversion | Still run **Download evidence** cell to keep `run-evidence.zip` & adapter; export with `SAVE_TO_DRIVE=True` |
