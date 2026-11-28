"""Print dataset split counts and base model failure examples cleanly for the 0:00-0:25 video intro."""

import json
from pathlib import Path

root = Path(__file__).parent

print("=== South Asia Grounded QA Dataset Splits ===")
for name in ("data/train.jsonl", "data/valid.jsonl", "data/eval.jsonl"):
    count = sum(1 for line in (root / name).read_text(encoding="utf-8").splitlines() if line.strip())
    print(f"  {name:<16} -> {count} examples")

print("\n=== Base qwen3:1.7b Baseline Failures (5 / 20 Total) ===")
results = json.loads((root / "outputs" / "base_eval_results.json").read_text(encoding="utf-8"))
for item in results:
    if item["index"] in (1, 5, 11, 18):
        print(f"  [#{item['index']} | {item['category']}] {item['output']}")
