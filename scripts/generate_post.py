
import os
import json
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime
from zoneinfo import ZoneInfo

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
FB_PAGE_ID = os.environ["FB_PAGE_ID"]
FB_PAGE_ACCESS_TOKEN = os.environ["FB_PAGE_ACCESS_TOKEN"]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_FILE = os.path.join(ROOT, "posts.json")

TODAY = datetime.now(ZoneInfo("Asia/Colombo")).strftime("%Y-%m-%d")


def read_posts():
    if not os.path.exists(POSTS_FILE):
        return []

    with open(POSTS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_posts(posts):
    with open(POSTS_FILE, "w", encoding="utf-8") as file:
        json.dump(posts, file, ensure_ascii=False, indent=2)


def generate_post():
    prompt = """
Create one attractive marketing post for SIPSARA BOOK SHOP.
Write in Sinhala and English.
Mention books, stationery, gifts or shop services.
Use friendly language and suitable emojis.
Return ONLY valid JSON:
{"title":"Short title","content":"Sinhala and English post"}
Do not invent discounts, prices or offers.
"""

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-2.5-flash:generateContent"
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

    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.loads(response.read().decode("utf-8"))

    content = result["candidates"][0]["content"]["parts"][0]["text"]
    post = json.loads(content)

    if not post.get("title") or not post.get("content"):
        raise Exception("Gemini returned an invalid post.")

    return post


def publish_to_facebook(post):
    graph_version = os.environ.get(
        "FACEBOOK_GRAPH_VERSION", "v23.0"
    )

    url = (
        f"https://graph.facebook.com/{graph_version}/"
        f"{FB_PAGE_ID}/feed"
    )

    message = post["title"] + "\n\n" + post["content"]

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
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8")
        print("FACEBOOK ERROR DETAILS:")
        print(error_body)
        raise

    post_id = result.get("id")

    if not post_id:
        raise Exception("Facebook did not return a Post ID.")

    print("Facebook post published successfully.")
    print("Facebook Post ID:", post_id)

    return post_id


def main():
    print("SIPSARA AI Auto Post Starting...")
    print("Date:", TODAY)

    posts = read_posts()

    post = next(
        (item for item in posts if item.get("date") == TODAY),
        None
    )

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
        save_posts(posts)

        print("Website post saved successfully.")

    else:
        print("Today's website post already exists.")

        if "facebook_post_id" not in post:
            post["facebook_post_id"] = None

    if post.get("facebook_post_id"):
        print("Facebook post already published.")
        print("Skipping duplicate Facebook post.")
        return

    print("Publishing post to Facebook...")

    post_id = publish_to_facebook(post)

    post["facebook_post_id"] = post_id
    save_posts(posts)

    print("Facebook Post ID saved successfully.")
    print("SIPSARA AI Auto Post completed successfully.")


if __name__ == "__main__":
    main()
