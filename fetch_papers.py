"""
fetch_papers.py — Download and summarize key papers using Gemini API.

Downloads arxiv papers related to training data attribution and LoRA,
extracts key equations and algorithms, saves summaries to research/paper_summaries/.

Usage:
    python fetch_papers.py
"""

import os
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).parent
SUMMARIES_DIR = ROOT / "research" / "paper_summaries"
SUMMARIES_DIR.mkdir(parents=True, exist_ok=True)

PAPERS = [
    {
        "id": "koh_liang_2017",
        "title": "Understanding Black-box Predictions via Influence Functions",
        "arxiv": "1703.04730",
        "year": 2017,
    },
    {
        "id": "kwon_2024_datainf",
        "title": "DataInf: Efficiently Estimating Data Influence in LoRA-tuned LLMs",
        "arxiv": "2310.00902",
        "year": 2024,
    },
    {
        "id": "park_2023_trak",
        "title": "TRAK: Attributing Model Behavior at Scale",
        "arxiv": "2303.14186",
        "year": 2023,
    },
    {
        "id": "shi_2025_datelm",
        "title": "DATE-LM: A Benchmark for Data Attribution in LLMs",
        "arxiv": "2410.05821",
        "year": 2025,
    },
]

GEMINI_PROMPT = """You are summarizing a machine learning paper for a researcher
implementing training data attribution methods for LoRA fine-tuned LLMs.

Extract and summarize:
1. The core method (2-3 sentences)
2. Key equations (LaTeX, copy exactly)
3. Main algorithm (pseudocode or steps)
4. Limitations explicitly acknowledged by the authors
5. How this paper relates to computing IHVP (Inverse Hessian-Vector Product)

Be precise and technical. Include equation numbers from the paper."""


def load_env():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def summarize_with_gemini(paper_text: str, title: str) -> str:
    try:
        import google.generativeai as genai
    except ImportError:
        return "google-generativeai not installed. Run: pip install google-generativeai"

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key or api_key == "AIza...":
        return "GEMINI_API_KEY not set. Add to .env"

    genai.configure(api_key=api_key)
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    model = genai.GenerativeModel(model_name, system_instruction=GEMINI_PROMPT)

    try:
        response = model.generate_content(
            f"Paper: {title}\n\n{paper_text[:50000]}",  # truncate for token limit
            generation_config={"temperature": 0.1}
        )
        return response.text
    except Exception as e:
        return f"Gemini error: {e}"


def fetch_paper(paper: dict) -> str:
    arxiv_id = paper["arxiv"]
    url = f"https://arxiv.org/abs/{arxiv_id}"
    # We fetch the abstract page (PDF requires more processing)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        # Extract abstract
        start = html.find('<blockquote class="abstract')
        end = html.find("</blockquote>", start)
        abstract = html[start:end].replace("<", " <").replace(">", "> ")
        # Strip tags
        import re
        abstract = re.sub(r"<[^>]+>", "", abstract).strip()
        return f"arXiv:{arxiv_id}\nTitle: {paper['title']}\n\nAbstract:\n{abstract}"
    except Exception as e:
        return f"Could not fetch {url}: {e}"


def main():
    load_env()
    print("=== Fetching paper summaries ===\n")

    for paper in PAPERS:
        out_file = SUMMARIES_DIR / f"{paper['id']}.md"
        if out_file.exists():
            print(f"  [skip] {paper['id']} — already summarized")
            continue

        print(f"  Fetching: {paper['title'][:60]}...")
        paper_text = fetch_paper(paper)

        print(f"  Summarizing with Gemini...")
        summary = summarize_with_gemini(paper_text, paper["title"])

        content = f"# {paper['title']}\n\narXiv: {paper['arxiv']}  Year: {paper['year']}\n\n---\n\n{summary}\n"
        out_file.write_text(content)
        print(f"  -> Saved: {out_file.name}")

    print(f"\nDone. Summaries in: {SUMMARIES_DIR}")


if __name__ == "__main__":
    main()
