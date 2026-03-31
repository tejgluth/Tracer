# Pre-Spark Week Plan
# AI reads the papers. AI runs the math. You need two free keys.

## DAY 1 — Push repo + two keys (1 hour)

Push to GitHub:
    cd tracer-research
    git init && git add . && git commit -m "Initial research system"
    git remote add origin https://github.com/YOUR_USERNAME/tracer-research
    git push -u origin main

Get GEMINI_API_KEY (free, no card): aistudio.google.com → Get API key
Get HUGGINGFACE_TOKEN (free):       huggingface.co/settings/tokens → New token

Add both to .env. Then test:
    pip install google-generativeai sympy
    python scripts/test_gemini.py       # → ✓ Gemini responded: GEMINI_OK
    python research/sympy_checks.py     # → ✓ All checks passed

## DAY 2 — AI reads the papers (5 min of your time)

    python fetch_papers.py

Downloads 5 arxiv papers, Gemini extracts equations and algorithms into
research/paper_summaries/. Agents use these automatically. You don't read them.

## DAYS 3-7 — Optional: advance the derivation early

Paste research/derivation.md into Claude and ask:
"Derive Step 4: H_AA and H_BB via the Fisher approximation."
Run python research/sympy_checks.py to verify. Commit if it passes.

## SPARK DAY — Full setup (15 min)

    git clone https://github.com/YOUR_USERNAME/tracer-research && cd tracer-research
    cp .env.example .env && nano .env   # paste your two keys

    chmod +x scripts/setup.sh && ./scripts/setup.sh

    codex login --device-auth   # shows a code, enter at openai.com/device on phone

    chmod +x scripts/setup_cron.sh && ./scripts/setup_cron.sh

    python orchestrate.py --status      # should be all green
    python orchestrate.py --mode papers # fetch summaries if not done
    python orchestrate.py --mode library

    tmux attach -t tracer               # watch the agents run
    # Ctrl+B W = list windows  Ctrl+B D = detach

## After that, everything runs automatically

Three Codex agents build the library in tmux windows.
Nightly GPU experiments write results to RESULTS.md at 10pm.
Every morning: read RESULTS.md, talk to Claude, decide what's next.
