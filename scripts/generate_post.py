
import os
import json
import re
import urllib.request
import urllib.parse
import urllib.error

from datetime import datetime
from zoneinfo import ZoneInfo


# ==========================================
# SIPSARA BOOK SHOP - AI AUTO POST SYSTEM
# Powered by Sachintha Bandara
# ==========================================

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
FB_PAGE_ID = os.environ.get("FB_PAGE_ID", "")
FB_PAGE_ACCESS_TOKEN = os.environ.get(
    "FB_PAGE_ACCESS_TOKEN", ""
)

FACEBOOK_GRAPH_VERSION = os.environ.get(
    "FACEBOOK_GRAPH_VERSION", "v23.0"
)

GEMINI_MODEL = "gemini-3.5-flash-lite"

ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

POSTS_FILE = os.path.join(ROOT, "posts.json")

TODAY = datetime.now(
    ZoneInfo("Asia/Colombo")
).strftime("%Y-%m-%d")


# ==========================================
# READ WEBSITE POSTS
# ==========================================

def read_posts():

    if not os.path.exists(POSTS_FILE):
        return []

    with open(
        POSTS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        posts = json.load(file)

    if not isinstance(posts, list):
        raise ValueError(
            "posts.json must contain a JSON list."
        )

    return posts


# ==========================================
# SAVE WEBSITE POSTS
# ==========================================

def save_posts(posts):

    with open(
        POSTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            posts,
            file,
            ensure_ascii=False,
            indent=2
        )


# ==========================================
# GENERATE POST USING GEMINI AI
# ==========================================

def generate_post():

    print("Connecting to Gemini AI...")

    prompt = """
You are the official social media content creator
for SIPSARA BOOK SHOP in Sri Lanka.

Create ONE attractive daily marketing post.

Business details:
Name: SIPSARA BOOK SHOP
Address: Bahukarya Godanagilla, Poththapitiya
WhatsApp: 075 065 9855
Phone: 074 217 3720

Products and services:
- School Books
- Story Books
- Novels
- Educational Books
- Stationery
- School Supplies
- Gift Items
- Mobile Reload
- Printing and Photocopy
- Photo Editing
- T-Shirt Printing
- Online Services

Requirements:
1. Write in Sinhala and English.
2. Use friendly and attractive language.
3. Use suitable emojis.
4. Include a short title.
5. Encourage customers to visit the shop.
6. Do not invent prices, discounts or offers.
7. Make the post different and interesting.

Return ONLY valid JSON in this format:

{
  "title": "Short attractive title",
  "content": "Complete Sinhala and English post"
}
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{GEMINI_MODEL}:generateContent"
    )

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": GEMINI_API_KEY
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=90
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

    except urllib.error.HTTPError as error:

        details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        print("GEMINI API ERROR:")
        print(details)

        raise RuntimeError(
            f"Gemini API failed with HTTP {error.code}"
        )

    candidates = result.get("candidates", [])

    if not candidates:
        raise RuntimeError(
            "Gemini did not return any candidates."
        )

    parts = candidates[0].get(
        "content", {}
    ).get("parts", [])

    if not parts:
        raise RuntimeError(
            "Gemini returned empty content."
        )

    content = parts[0].get("text", "").strip()

    # Remove accidental Markdown JSON fences

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content
    )

    content = re.sub(
        r"\s*```$",
        "",
        content
    )

    post = json.loads(content)

    title = post.get("title", "").strip()
    body = post.get("content", "").strip()

    if not title or not body:
        raise RuntimeError(
            "Gemini returned an incomplete post."
        )

    print("Gemini AI post generated successfully.")

    return {
        "title": title,
        "content": body
    }


# ==========================================
# PUBLISH POST TO FACEBOOK PAGE
# ==========================================

def publish_to_facebook(post):

    if not FB_PAGE_ID or not FB_PAGE_ACCESS_TOKEN:
        raise RuntimeError(
            "Facebook Page ID or Page Access Token is missing."
        )

    print("Connecting to SIPSARA Facebook Page...")

    url = (
        f"https://graph.facebook.com/"
        f"{FACEBOOK_GRAPH_VERSION}/"
        f"{FB_PAGE_ID}/feed"
    )

    message = (
        post["title"]
        + "\n\n"
        + post["content"]
    )

    data = urllib.parse.urlencode({
        "message": message,
        "access_token": FB_PAGE_ACCESS_TOKEN
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        method="POST"
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=60
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

    except urllib.error.HTTPError as error:

        details = error.read().decode(
            "utf-8",
            errors="replace"
        )

        print("FACEBOOK ERROR DETAILS:")
        print(details)

        raise RuntimeError(
            f"Facebook API failed with HTTP {error.code}"
        )

    post_id = result.get("id")

    if not post_id:
        raise RuntimeError(
            "Facebook did not return a Post ID."
        )

    print("Facebook post published successfully.")
    print("Facebook Post ID:", post_id)

    return post_id


# ==========================================
# MAIN AUTO POST SYSTEM
# ==========================================

def main():

    print("===================================")
    print("SIPSARA AI AUTO POST STARTING")
    print("===================================")

    print("Date:", TODAY)

    posts = read_posts()

    # Find today's existing post

    post = next(
        (
            item for item in posts
            if item.get("date") == TODAY
        ),
        None
    )

    # Generate a new post if needed

    if post is None:

        print("Generating today's AI post...")

        generated = generate_post()

        post = {
            "title": generated["title"],
            "content": generated["content"],
            "date": TODAY,
            "facebook_post_id": None
        }

        posts.insert(0, post)

        # Save website post BEFORE Facebook publishing

        save_posts(posts)

        print("Website post saved successfully.")

    else:

        print("Today's website post already exists.")

        if not post.get("facebook_post_id"):
            post["facebook_post_id"] = None

    # Save today's website post

    save_posts(posts)

    # Avoid duplicate Facebook publishing

    if post.get("facebook_post_id"):

        print("Facebook post already published.")
        print("Skipping duplicate Facebook post.")

        return

    # Publish to Facebook

    print("Publishing post to Facebook...")

    try:

        post_id = publish_to_facebook(post)

        post["facebook_post_id"] = post_id

        save_posts(posts)

        print("Facebook Post ID saved successfully.")

    except Exception as error:

        print("FACEBOOK PUBLISH FAILED:")
        print(str(error))

        print(
            "Website post is saved. "
            "Facebook publishing can be retried later."
        )

        # Do not stop GitHub Actions.
        # This allows posts.json to be pushed to GitHub.

        return

    print("===================================")
    print("SIPSARA AI AUTO POST COMPLETED")
    print("===================================")


# ==========================================
# START
# ==========================================

if __name__ == "__main__":

    main()
