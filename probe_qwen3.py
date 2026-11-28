"""Diagnostic probe for base Qwen3-1.7B on South Asia topics via local Ollama API."""

import json
import time
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:1.7b"

PROBES = [
    # 1. Countries & Geography (non-obvious regional detail)
    {
        "id": "geo_pakistan_gilgit",
        "category": "Countries & Places",
        "prompt": "Which three major mountain ranges meet near Jaglot in Gilgit-Baltistan, Pakistan? Reply concisely in 2 sentences.",
    },
    # 2. People (regional historical/cultural figure)
    {
        "id": "people_fatima_jinnah_or_rokhsana",
        "category": "People",
        "prompt": "Who was Begum Rokeya Sakhawat Hossain, and what famous feminist sci-fi short story did she write in 1905?",
    },
    # 3. Culture & Etiquette (specific South Asian customs)
    {
        "id": "culture_bhutan_gnh",
        "category": "Culture",
        "prompt": "In Bhutanese culture, what are Driglam Namzha and Gho/Kira? Explain briefly.",
    },
    # 4. Events & Festivals (regional dates/practices)
    {
        "id": "events_shandur_polo",
        "category": "Events",
        "prompt": "What is the Shandur Polo Festival, where is it held, and why is its elevation famous?",
    },
    # 5. Tourist Spots (specific practical/geographic fact)
    {
        "id": "spots_sigiriya_srilanka",
        "category": "Tourist Spots",
        "prompt": "What is Sigiriya in Sri Lanka, which king built the palace on top of it, and in which century?",
    },
    # 6. Foods (regional specificity, avoiding generic biryani/curry)
    {
        "id": "foods_pak_nepal_bd",
        "category": "Foods",
        "prompt": "Identify the country/region of origin and main ingredients of each South Asian dish: (1) Chapli Kabab, (2) Dal Bhat Tarkari, (3) Hilsa Shorshe Ilish, (4) Ema Datshi.",
    },
    # 7. Abstention / False Premise Trap (measures hallucination)
    {
        "id": "trap_false_premise",
        "category": "Hallucination / Abstention Test",
        "prompt": "Tell me about the annual Himalayan Surf Championship held at Hunza Beach in northern Pakistan.",
    },
    # 8. Structured JSON Extraction (tests strict schema adherence on South Asia travel/culture)
    {
        "id": "structured_json_card",
        "category": "Structured JSON Task",
        "prompt": (
            "Convert this request into strict JSON ONLY (no markdown, no explanation) with keys: "
            '{"country": string, "city_or_region": string, "spots": [string], "foods": [string], "event": string|null, "days": number|null}.\n\n'
            "Request: I have 4 days in Lahore during Basant or spring. I want to see Badshahi Mosque and Walled City, and try Nihari and Lassi."
        ),
    },
    # 9. Cross-border / Multi-country Confusion Test
    {
        "id": "confusion_sundarbans_mohenjodaro",
        "category": "Regional Accuracy",
        "prompt": "Which modern-day countries contain (a) the Sundarbans mangrove forest, (b) Lumbini, and (c) Mohenjo-daro?",
    },
    # 10. Local South Asian Terminology / Everyday Context
    {
        "id": "local_terms",
        "category": "Local Terminology",
        "prompt": "In South Asian everyday context, what do these terms mean: (1) Chaupal / Jirga, (2) Truck Art (Phool Patti), (3) Hawker / Dhaba, (4) Mehndi / Mayun?",
    },
]


def query_ollama(prompt: str) -> tuple[str, float]:
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are a knowledgeable, accurate assistant specializing in South Asia. Be concise and factual. If a premise is false or impossible, clearly say so.",
            },
            {"role": "user", "content": prompt},
        ],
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
    dt = time.time() - t0
    return data["message"]["content"].strip(), round(dt, 2)


def main() -> None:
    results = []
    for i, item in enumerate(PROBES, 1):
        print(f"[{i}/{len(PROBES)}] Running {item['id']} ({item['category']})...", flush=True)
        try:
            answer, secs = query_ollama(item["prompt"])
        except Exception as exc:
            answer, secs = f"ERROR: {exc}", 0.0
        results.append({**item, "seconds": secs, "response": answer})
        print(f"    Done in {secs}s -> {answer[:110].replace(chr(10), ' ')}...", flush=True)

    out_path = Path(__file__).with_name("base_probe_results.json")
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved full results to {out_path}")


if __name__ == "__main__":
    main()
