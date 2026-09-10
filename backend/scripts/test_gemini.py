"""Quick Gemini connectivity test (does not print API key)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from env_loader import load_env

load_env(Path(__file__).resolve().parent.parent)

import httpx
import os

key = os.environ.get("GEMINI_API_KEY", "").strip()
if not key:
    print("FAIL: GEMINI_API_KEY not set")
    sys.exit(1)

list_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={key}"
lr = httpx.get(list_url, timeout=30.0)
print("list models status:", lr.status_code)
if lr.status_code == 200:
    names = [m.get("name", "") for m in lr.json().get("models", [])[:8]]
    print("sample models:", names)
else:
    print("list error:", lr.text[:250])

MODELS = (
    "gemini-3.6-flash",
    "gemini-2.5-flash",
    "gemini-2.0-flash-lite",
)

for model in MODELS:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={key}"
    )
    r = httpx.post(
        url,
        json={"contents": [{"parts": [{"text": "Reply with exactly: OK"}]}]},
        timeout=30.0,
    )
    print(f"{model}: status {r.status_code}")
    if r.status_code == 200:
        text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        print("response:", text.strip()[:80])
        break
    if r.status_code not in (404,):
        print("error:", r.text[:200])
        break
else:
    print("FAIL: no working Gemini model found")
