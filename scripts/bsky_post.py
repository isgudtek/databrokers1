"""Post a rotating promotion of the databrokers1 site to Bluesky.

Runs in GitHub Actions (cron + manual). Credentials come from repo secrets:
  BSKY_HANDLE, BSKY_APP_PASSWORD
One post per run; rotates through variants by ISO week so repeats never fire back-to-back.
"""
import os
import sys
from datetime import date

from atproto import Client

BASE = "https://isgudtek.github.io/databrokers1"

VARIANTS = [
    #1 open agentic launch
    f"We built an open agentic website: ask an AI agent IN YOUR BROWSER what your company's data is worth to AI labs.\n\n"
    f"Your key, your model. We never see it.\nLive valuation + 5 licensing programs + 64 guides.\n\n"
    f"{BASE}/agentic.html\n\n#AgenticWeb #AIData",
    #2 calculator
    f"How much is your company data worth to AI labs?\n\n"
    f"Free calculator: headcount, stack history, workflow tools, geography. Indicative range in seconds, no signup.\n\n"
    f"{BASE}/\n\n#AIData #DataLicensing",
    #3 FAQ + PDF guide
    f"Selling company data to AI labs: 19-answer seller FAQ covering legality, pricing benchmarks, de-identification and contract checklists. Free PDF briefing inside.\n\n"
    f"{BASE}/faq.html\n\n#AIData #DataStrategy",
    #4 64 guides
    f"64 guides on licensing company data to AI labs: source code, Slack archives, CAD files, medical imaging, legal briefs, book catalogs and more.\n\n"
    f"{BASE}/referrals.html\n\n#DataLicensing #AI",
    #5 six languages + waitlists
    f"AI data valuation in 6 languages: EN, IT, ES, FR, DE, JA. Compare5 licensing programs ($100k-$3M+ bands) and get an indicative range free.\n\n"
    f"{BASE}/\n\n#AIData #GlobalSaaS",
]

def main() -> int:
    handle = os.environ.get("BSKY_HANDLE", "").strip()
    password = os.environ.get("BSKY_APP_PASSWORD", "").strip()
    if not handle or not password:
        print("ERROR: BSKY_HANDLE / BSKY_APP_PASSWORD secrets not set")
        return 1

    idx = date.today().isocalendar().week % len(VARIANTS)
    text = VARIANTS[idx]
    if len(text) > 300:
        print(f"ERROR: variant {idx} is {len(text)} chars (max 300)")
        return 1

    client = Client()
    client.login(handle, password)
    post = client.send_post(text)
    print(f"POSTED variant #{idx} ({len(text)} chars)")
    print(f"URI: {post.uri}")
    rkey = post.uri.rsplit("/", 1)[-1]
    print(f"URL: https://bsky.app/profile/{client.me.handle}/post/{rkey}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
