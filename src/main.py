"""Generate, render, and publish one post.

Usage:
  python src/main.py --dry-run      # generate + render only, no publishing
  python src/main.py                # full run (used by the scheduled workflow)

The image must be at a public URL for Instagram to fetch it. The workflow commits
the image to this repo's posts/ folder, and IMAGE_BASE_URL points at its raw URL,
e.g. https://raw.githubusercontent.com/<owner>/<repo>/main/posts
"""
import argparse
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from generate import LABELS, ROTATION, full_caption, generate_post  # noqa: E402
from render import render  # noqa: E402

HISTORY = "posts/history.json"
SLOT_HOURS_UTC = (15, 18, 22)  # 8am, 11am, 3pm Arizona (UTC-7, no daylight saving)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stage", choices=["prepare", "publish"], help="split run for the workflow")
    args = ap.parse_args()

    os.makedirs("posts", exist_ok=True)
    history = json.load(open(HISTORY)) if os.path.exists(HISTORY) else []

    if args.stage != "publish":
        # One post per slot (8am, 11am, 3pm Arizona = 15, 18, 22 UTC). GitHub's cron often
        # fires late, so skip if this slot already has a post, and skip stale scheduled runs.
        if not args.dry_run:
            now = dt.datetime.utcnow()
            slots = [now.replace(hour=h, minute=0, second=0, microsecond=0) - dt.timedelta(days=d)
                     for d in (0, 1) for h in SLOT_HOURS_UTC]
            slot = max(t for t in slots if t <= now)
            if history:
                last = dt.datetime.strptime(history[-1]["date"], "%Y%m%d-%H%M")
                if last >= slot - dt.timedelta(minutes=15):
                    print("This slot already has a post; skipping.")
                    return
            if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and now - slot > dt.timedelta(minutes=90):
                print("Scheduled run arrived too late for its slot; skipping.")
                return
        # A previous run made a post but failed to publish it: retry that one instead.
        if os.path.exists("posts/pending.json") and not args.dry_run:
            print("Retrying the unpublished post from the previous run.")
            if args.stage == "prepare":
                return
        else:
            # Rotate post by post: trader, entrepreneur, law of attraction, trader, ...
            last = history[-1].get("audience") if history else None
            audience = ROTATION[(ROTATION.index(last) + 1) % len(ROTATION)] if last in ROTATION else ROTATION[0]
            # Don't reuse a theme from roughly the last two weeks of this audience's posts.
            recent = [h.get("theme") for h in history if h.get("audience") == audience][-8:]  # skip the 8 most recent of 12 themes
            post = generate_post(audience, avoid=[h["quote"] for h in history], recent_themes=recent)
            stamp = dt.datetime.utcnow().strftime("%Y%m%d-%H%M")
            post["image"] = f"{stamp}.jpg"
            render(post["quote"], f"posts/{post['image']}", label=LABELS[audience])
            post["caption_full"] = full_caption(post)
            json.dump(post, open("posts/pending.json", "w"), indent=2)
            print(json.dumps(post, indent=2))
            if args.dry_run or args.stage == "prepare":
                return

    from instagram import find_existing, publish
    post = json.load(open("posts/pending.json"))
    url = f"{os.environ['IMAGE_BASE_URL'].rstrip('/')}/{post['image']}"
    media_id = find_existing(post["caption_full"]) or publish(url, post["caption_full"])
    history.append({"date": post["image"][:13], "quote": post["quote"], "audience": post["audience"],
                    "theme": post.get("theme"), "image": post["image"], "caption": post["caption_full"], "media_id": media_id})
    json.dump(history, open(HISTORY, "w"), indent=2)
    os.remove("posts/pending.json")
    print("Published", media_id)


if __name__ == "__main__":
    main()
