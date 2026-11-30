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

    r = requests.post(f"{GRAPH}/{ig_user}/media_publish",
                      data={"creation_id": container, "access_token": token}, timeout=60)
    r.raise_for_status()
    return r.json()["id"]
