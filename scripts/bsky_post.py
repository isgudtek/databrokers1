"""Post a rotating promotion of the databrokers1 site to Bluesky.

Runs in GitHub Actions (cron every 20 min + manual). Credentials from repo secrets:
  BSKY_HANDLE, BSKY_APP_PASSWORD
Rotation is time-slot based: one slot = 20 minutes, so each variant
recurs once per (12 slots x 20 min) = 4 hours, never back-to-back.
"""
import os
import sys
import time

from atproto import Client

BASE = "https://isgudtek.github.io/databrokers1"
SLOT_SECONDS = 20 * 60  # cron fires every 20 minutes

VARIANTS = [
    # 1 open agentic launch
    f"We built an open agentic website: ask an AI agent IN YOUR BROWSER what your company's data is worth to AI labs.\n\n"
    f"Your key, your model. We never see it.\nLive valuation + 5 licensing programs + 64 guides.\n\n"
    f"{BASE}/agentic.html\n\n#AgenticWeb #AIData",
    # 2 calculator
    f"How much is your company data worth to AI labs?\n\n"
    f"Free calculator: headcount, stack history, workflow tools, geography. Indicative range in seconds, no signup.\n\n"
    f"{BASE}/\n\n#AIData #DataLicensing",
    # 3 FAQ
    f"Selling company data to AI labs: 19-answer seller FAQ covering legality, pricing benchmarks, de-identification and contract checklists. Free PDF briefing inside.\n\n"
    f"{BASE}/faq.html\n\n#AIData #DataStrategy",
    # 4 guides
    f"64 guides on licensing company data to AI labs: source code, Slack archives, CAD files, medical imaging, legal briefs, book catalogs and more.\n\n"
    f"{BASE}/referrals.html\n\n#DataLicensing #AI",
    # 5 six languages
    f"AI data valuation in 6 languages: EN, IT, ES, FR, DE, JA. Compare 5 licensing programs ($100k-$3M+ bands) and get an indicative range free.\n\n"
    f"{BASE}/\n\n#AIData #GlobalSaaS",
    # 6 defunct archives
    f"Closed or winding down? Your company's archive still has value. Defunct-company data partnerships: $100k-$3M+ bands, de-identified, you keep ownership.\n\n"
    f"{BASE}/sell-defunct-company-data.html\n\n#MA #AIData",
    # 7 source code rates
    f"Your git history is worth money: source code licensed to AI labs at ~$100/M tokens, git history ~$40/M. Secrets stripped, repos stay yours.\n\n"
    f"{BASE}/sell-code-ai.html\n\n#DevTools #AIData",
    # 8 program comparison
    f"micro1 vs BizBuyData vs Polyshares vs SourceX vs Pangea: payout bands, speed, privacy terms, side by side. Pick the right route to sell your data.\n\n"
    f"{BASE}/referrals.html\n\n#DataLicensing",
    # 9 CAD
    f"Manufacturers and engineers: CAD, BIM, BOMs and PCB designs are licensable training data. $20k-$1M+ published bands, any company size.\n\n"
    f"{BASE}/sell-cad-bim-data.html\n\n#CAD #Engineering #AIData",
    # 10 legal
    f"Is it legal to sell company data for AI training? Six real risks, exclusive vs non-exclusive licenses, contract checklists: 19 answers, no fluff.\n\n"
    f"{BASE}/faq.html\n\n#LegalTech #AIData",
    # 11 PDF guide
    f"Free executive briefing: Monetizing Enterprise Data for AI. Valuation dynamics, de-identification protocol, the 60-day path from audit to payment.\n\n"
    f"{BASE}/\n\n#FreeGuide #AIData",
    # 12 wind-down
    f"Closing your startup? Residual data assets can return value to stakeholders: telemetry, support history, engineering decisions. Rights-clean archives only.\n\n"
    f"{BASE}/sell-company-data-ai.html\n\n#Startup #MandA",
]

def main() -> int:
    handle = os.environ.get("BSKY_HANDLE", "").strip()
    password = os.environ.get("BSKY_APP_PASSWORD", "").strip()
    if not handle or not password:
        print("ERROR: BSKY_HANDLE / BSKY_APP_PASSWORD secrets not set")
        return 1

    slot = int(time.time() // SLOT_SECONDS)
    idx = slot % len(VARIANTS)
    text = VARIANTS[idx]
    if len(text) > 300:
        print(f"ERROR: variant {idx + 1} is {len(text)} chars (max 300)")
        return 1

    client = Client()
    client.login(handle, password)
    post = client.send_post(text)
    print(f"POSTED variant #{idx + 1}/{len(VARIANTS)} ({len(text)} chars), slot {slot}")
    print(f"URI: {post.uri}")
    rkey = post.uri.rsplit("/", 1)[-1]
    print(f"URL: https://bsky.app/profile/{client.me.handle}/post/{rkey}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
