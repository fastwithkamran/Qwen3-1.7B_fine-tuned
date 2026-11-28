"""Run a local Ollama model on data/eval.jsonl and save outputs for before/after comparison."""

import argparse
import json
import time
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/chat"


def query_ollama(model: str, messages: list[dict]) -> tuple[str, float]:
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_ctx": 2048},
    }
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["message"]["content"].strip(), round(time.time() - t0, 2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen3:1.7b")
    parser.add_argument("--eval", type=Path, default=Path(__file__).parent / "data" / "eval.jsonl")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "outputs" / "base_eval_results.json")
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.eval.read_text(encoding="utf-8").splitlines() if line.strip()]
    meta_path = args.eval.with_name("eval_metadata.json")
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else [{} for _ in rows]

    results = []
    for idx, (row, m) in enumerate(zip(rows, meta), 1):
        prompt_msgs = row["messages"][:-1]
        reference = row["messages"][-1]["content"]
        category = m.get("category", "General")
        print(f"[{idx}/{len(rows)}] {category}: {prompt_msgs[-1]['content'][:65]}...", flush=True)
        answer, secs = query_ollama(args.model, prompt_msgs)
        results.append({
            "index": idx,
            "category": category,
            "prompt": prompt_msgs[-1]["content"],
            "reference": reference,
            "model": args.model,
            "seconds": secs,
            "output": answer,
        })
        print(f"    -> {secs}s: {answer[:95].replace(chr(10), ' ')}...", flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {len(results)} evaluation results to {args.output}")


if __name__ == "__main__":
    main()
