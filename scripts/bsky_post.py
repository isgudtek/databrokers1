"""Post a rotating promotion of the databrokers1 site to Bluesky (with clickable facets).

Runs in GitHub Actions (cron every 20 min + manual). Credentials from repo secrets:
  BSKY_HANDLE, BSKY_APP_PASSWORD
Links and hashtags are sent as AT Protocol facets (TextBuilder), which is what
makes them actually clickable in Bluesky clients. Plain-text URLs are not enough.
Rotation: one slot = 20 minutes; each variant recurs once per 12 slots (4 hours).
"""
import os
import sys
import time

from atproto import Client, client_utils

BASE = "https://isgudtek.github.io/databrokers1"
SLOT_SECONDS = 20 * 60  # cron fires every 20 minutes

# (body, path, hashtags) - body and path are joined with the full URL on its own line
VARIANTS = [
    ("We built an open agentic website: ask an AI agent IN YOUR BROWSER what your company's data is worth to AI labs.\n\nYour key, your model. We never see it.",
     "/agentic.html", ["AgenticWeb", "AIData", "AI", "OpenSource", "LLM"]),
    ("How much is your company data worth to AI labs? Free calculator: headcount, stack history, workflow tools. Indicative range in seconds, no signup.",
     "/", ["AIData", "DataLicensing", "AI", "SaaS", "Startup"]),
    ("Selling company data to AI: 19-answer FAQ on legality, pricing, de-identification and contracts. Free PDF briefing inside.",
     "/faq.html", ["AIData", "LegalTech", "DataStrategy", "AI", "LLM"]),
    ("64 guides on licensing company data to AI labs: source code, Slack, CAD, medical, legal, book catalogs and more.",
     "/referrals.html", ["DataLicensing", "AI", "MachineLearning", "DevTools", "OpenData"]),
    ("AI data valuation in 6 languages: EN, IT, ES, FR, DE, JA. Compare 5 licensing programs, free indicative range.",
     "/", ["AIData", "GlobalSaaS", "SaaS", "AI", "Localization"]),
    ("Closed or winding down? Your company archive still has value: $100k-$3M+ bands, de-identified, you keep ownership.",
     "/sell-defunct-company-data.html", ["MA", "AIData", "Startup", "DataLicensing", "Exit"]),
    ("Your git history is worth money: source code ~$100/M tokens, git history ~$40/M for AI labs. Secrets stripped, repos stay yours.",
     "/sell-code-ai.html", ["DevTools", "AIData", "OpenSource", "Git", "LLM"]),
    ("micro1 vs BizBuyData vs Polyshares vs SourceX vs Pangea: bands, speed, privacy terms side by side.",
     "/referrals.html", ["DataLicensing", "AIData", "AI", "SaaS", "Startup"]),
    ("CAD, BIM, BOMs and PCB designs are licensable AI training data: $20k-$1M+ bands, any company size.",
     "/sell-cad-bim-data.html", ["CAD", "Engineering", "AIData", "Manufacturing", "AI"]),
    ("Is it legal to sell company data for AI training? Six risks, license types, contract checklists: 19 answers.",
     "/faq.html", ["LegalTech", "AIData", "Compliance", "AI", "Privacy"]),
    ("Free briefing: Monetizing Enterprise Data for AI. Valuation, de-identification, the 60-day path to payment.",
     "/", ["FreeGuide", "AIData", "DataStrategy", "AI", "SaaS"]),
    ("Closing your startup? Residual telemetry, support history and engineering decisions can return value to stakeholders.",
     "/sell-company-data-ai.html", ["Startup", "MandA", "AIData", "Exit", "DataLicensing"]),
]


def build_post(body: str, path: str, tags: list) -> tuple:
    url = BASE + path
    tb = client_utils.TextBuilder()
    tb.text(body + "\n\n")
    tb.link(url, url)
    for t in tags:
        tb.text("\n")
        tb.tag("#" + t, t)
    return tb, tb.build_text()


def main() -> int:
    handle = os.environ.get("BSKY_HANDLE", "").strip()
    password = os.environ.get("BSKY_APP_PASSWORD", "").strip()
    if not handle or not password:
        print("ERROR: BSKY_HANDLE / BSKY_APP_PASSWORD secrets not set")
        return 1

    slot = int(time.time() // SLOT_SECONDS)
    body, path, tags = VARIANTS[slot % len(VARIANTS)]
    builder, text = build_post(body, path, tags)
    if len(text) > 300:
        print(f"ERROR: post is {len(text)} chars (max 300)")
        return 1

    client = Client()
    client.login(handle, password)
    post = client.send_post(builder)
    print(f"POSTED slot {slot} ({len(text)} chars, {len(tags)} tags + 1 link facet)")
    print(f"URI: {post.uri}")
    rkey = post.uri.rsplit("/", 1)[-1]
    print(f"URL: https://bsky.app/profile/{client.me.handle}/post/{rkey}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
