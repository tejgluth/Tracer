"""
scripts/test_gemini.py — Quick smoke test for the Gemini API key.

Usage:
    python scripts/test_gemini.py

Prints: ✓ Gemini responded: GEMINI_OK
"""

import os
import pathlib
import sys

# Load .env
root = pathlib.Path(__file__).parent.parent
env_file = root / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key or api_key in ("AIza...", ""):
    print("✗ GEMINI_API_KEY not set or is placeholder. Add it to .env")
    sys.exit(1)

try:
    import google.generativeai as genai
except ImportError:
    print("✗ google-generativeai not installed. Run: pip install google-generativeai")
    sys.exit(1)

genai.configure(api_key=api_key)
model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

try:
    model = genai.GenerativeModel(model_name)
    response = model.generate_content(
        'Reply with exactly the text: GEMINI_OK',
        generation_config={"temperature": 0.0, "max_output_tokens": 10}
    )
    text = response.text.strip()
    print(f"✓ Gemini responded: {text}")
    if "GEMINI_OK" not in text:
        print(f"  (unexpected response: {text!r})")
        sys.exit(1)
except Exception as e:
    print(f"✗ Gemini call failed: {e}")
    sys.exit(1)
