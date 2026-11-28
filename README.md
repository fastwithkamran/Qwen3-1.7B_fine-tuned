# South Asia Grounded QA & Abstention (`Qwen3-1.7B` QLoRA / Q4_K_M)

Fine-tuned **`Qwen/Qwen3-1.7B`** (non-thinking mode) for **grounded question answering, negation/contradiction resolution, prompt-injection defense, and strict abstention** across all eight SAARC countries (Pakistan, India, Bangladesh, Nepal, Sri Lanka, Bhutan, Maldives, and Afghanistan).

Built for the **Qwen Local Hackathon 2026** (Qwen Pakistan) using [junaiddshaukat/finetune-anywhere](https://github.com/junaiddshaukat/finetune-anywhere).

- **Quantized Model (`Q4_K_M`, 1.11 GB):** https://huggingface.co/fastwithkamran/Qwen3-1.7B-SouthAsia-QA-GGUF
- **License:** Code & authored dataset are MIT; `Qwen/Qwen3-1.7B` base & derivative weights are Apache-2.0.

---

## Key Results (Held-Out `data/eval.jsonl`, 20 Unseen Prompts)

Evaluated locally on Windows 10 (`7.94 GB` RAM, Ollama `0.40.16`, `temperature=0`, `num_ctx=2048`):

| Model | Runtime & Quantization | Held-Out Score | Accuracy | Latency / Prompt |
| --- | --- | ---: | ---: | ---: |
| Base `qwen3:1.7b` | Ollama `0.40.16` (`Q4_K_M`) | **5 / 20** | 25.0% | `2.6s – 5.1s` |
| **Fine-tuned `south-asia-qwen3`** | **Ollama `0.40.16` (`Q4_K_M`, `1.11 GB`)** | **19 / 20** | **95.0%** | `3.35s – 8.49s` |

### Why We Built & Pivoted This Task
1. **Diagnostic V1 Probe (`outputs/v1_closed_book/`):** Probing unmodified `qwen3:1.7b` showed severe South Asia hallucinations (`2/17` closed-book)—e.g., attributing *Ema Datshi* to India as tofu/fish, placing *Ranikot Fort* in Kashmir, and inventing a surfing championship at "Hunza Beach". Closed-book fine-tuning taught style, not unseen entities.
2. **V2 Grounded Passage QA + Abstention (`5/20 → 19/20`):** When given a short South Asia reference passage, base `qwen3:1.7b` still scored only **5/20**:
   - **Negation-to-abstention collapse (10/20):** Wrongly answered *"The passage does not specify that"* on explicit contradictions (e.g., asking if Ranikot Fort is in Kashmir when the passage stated Sindh, Pakistan).
   - **Parametric hallucination (1/20):** Invented *"18 years old"* for Jahangir Khan when his age was omitted.
   - **Self-contradiction & abstention drift (4/20).**
   - Fine-tuning resolved **19 / 20** held-out cases cleanly on the final quantized GGUF.

### Honest Limitation
On held-out prompt `#10` (*Sigiriya*), the pre-quantization model in Colab abstained correctly (`run-evidence/comparison.md`), whereas the `Q4_K_M` quantized GGUF in Ollama leaked a false parametric claim (*"King Kotte (Kotte Dynasty) in the 12th century"*). Always re-evaluate quantized exports directly.

---

## Dataset (`data/`)

- **214 original, manually authored examples** in Chat JSONL format (`build_dataset.py`):
  - `data/train.jsonl`: **174** examples (`156–230` est. tokens)
  - `data/valid.jsonl`: **20** examples (`164–199` est. tokens)
  - `data/eval.jsonl`: **20** strictly held-out examples (`168–211` est. tokens, disjoint entities from `train`/`valid`)
- **8 Categories:** `Countries & Places`, `People`, `Culture`, `Events`, `Tourist Spots`, `Foods`, `Local Terms`, and `Abstention` (including quoted prompt-injection traps).

---

## Training Setup (`run-evidence/run.json`)

- **Platform & Hardware:** Google Colab NVIDIA Tesla T4 (`15,360 MiB` VRAM)
- **Framework:** Unsloth `2026.11.12`, Transformers `4.57.6`, TRL `0.22.2`, PyTorch `2.14.1+cu130`, PEFT `0.21.2`
- **Base Model:** `Qwen/Qwen3-1.7B` (loaded revision `a972f4304f86a0a705d35b378d7a7675d58063a7`, `enable_thinking=False`)
- **Hyperparameters:** QLoRA (`r=16`, `lora_alpha=32`, 28 layers), `lr=2e-4`, `epochs=2`, `max_seq_length=1024`, `batch_size=1`, `gradient_accumulation_steps=4`, `seed=42`
- **Duration & Memory:** `142.71s` training (`4.23 GiB` peak VRAM), `412.15s` GGUF export (`llama.cpp` `b12776-mix-ef2df21`)

---

## Run Locally with Ollama

1. Download `Qwen3-1.7B.Q4_K_M.gguf` (`1.11 GB`) from [Hugging Face](https://huggingface.co/fastwithkamran/Qwen3-1.7B-SouthAsia-QA-GGUF) into this directory beside [Modelfile](Modelfile).
2. Import and verify the template:
   ```powershell
   ollama create south-asia-qwen3 -f Modelfile
   ollama show south-asia-qwen3 --modelfile
   ```
3. Run interactively or launch the side-by-side live demo:
   ```powershell
   ollama run south-asia-qwen3
   python demo_cli.py
   ```
4. Reproduce the 20-prompt evaluation:
   ```powershell
   python eval_baseline.py --model south-asia-qwen3 --output outputs/tuned_eval_results.json
   ```

---

## Repository Contents

- `build_dataset.py` — Dataset generator and anti-leakage validator (`data/train.jsonl`, `valid.jsonl`, `eval.jsonl`)
- `Modelfile` — Ollama config with explicit Qwen3 non-thinking ChatML template, stop tokens, and system prompt
- `demo_cli.py` — Live side-by-side Base vs. Fine-tuned comparison + interactive QA CLI
- `eval_baseline.py` — Automated 20-prompt evaluator against local Ollama API
- `show_intro.py` / `probe_qwen3.py` — Diagnostic probe and dataset summary scripts
- `outputs/` — Full Base (`5/20`) and Tuned (`19/20`) JSON logs, plus archived V1 closed-book results
- `run-evidence/` — Colab `run.json`, `comparison.md`, `comparison.json`, and `training-log.json`
- `Decision.md` / `Guides.md` / `tasks.md` — Decision log and engineering notes
