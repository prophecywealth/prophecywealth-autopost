"""Publish an image post through the Instagram Graph API (content publishing)."""
import os
import time

import requests

GRAPH = "https://graph.facebook.com/v21.0"


def publish(image_url: str, caption: str) -> str:
    ig_user = os.environ["IG_USER_ID"]          # Instagram Business account id
    token = os.environ["IG_ACCESS_TOKEN"]       # long-lived token with instagram_content_publish

    r = requests.post(f"{GRAPH}/{ig_user}/media",
                      data={"image_url": image_url, "caption": caption, "access_token": token}, timeout=60)
    r.raise_for_status()
    container = r.json()["id"]

    # Wait for Instagram to fetch and process the image.
    for _ in range(20):
        s = requests.get(f"{GRAPH}/{container}",
                         params={"fields": "status_code", "access_token": token}, timeout=30).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram could not process the image: {s}")
        time.sleep(5)

    # media_publish sometimes returns a 5xx even though Instagram goes on to publish,
    # so check the container before retrying to avoid a double post.
    for attempt in range(4):
        r = requests.post(f"{GRAPH}/{ig_user}/media_publish",
                          data={"creation_id": container, "access_token": token}, timeout=60)
        if r.ok:
            return r.json()["id"]
        if r.status_code < 500 or attempt == 3:
            r.raise_for_status()
        print(f"media_publish returned {r.status_code}; checking before retrying")
        time.sleep(15)
        if _status(container, token) == "PUBLISHED":
            return _find_published(ig_user, token, caption)


def find_existing(caption: str) -> str | None:
    """Return the media id if the latest post already has this caption (a publish that
    errored but went through)."""
    return _find_published(os.environ["IG_USER_ID"], os.environ["IG_ACCESS_TOKEN"], caption)


def _status(container: str, token: str) -> str | None:
    return requests.get(f"{GRAPH}/{container}", params={"fields": "status_code", "access_token": token},
                        timeout=30).json().get("status_code")


def _find_published(ig_user: str, token: str, caption: str) -> str | None:
    r = requests.get(f"{GRAPH}/{ig_user}/media", params={"fields": "id,caption", "limit": 3,
                                                         "access_token": token}, timeout=30)
    r.raise_for_status()
    for m in r.json().get("data", []):
        if (m.get("caption") or "").strip() == caption.strip():
            return m["id"]
    return None
