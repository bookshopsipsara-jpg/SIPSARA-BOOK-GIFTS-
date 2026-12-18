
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

today = datetime.now(ZoneInfo("Asia/Colombo")).strftime("%Y-%m-%d")


def read_posts():
    if not os.path.exists(POSTS_FILE):
        return []

    with open(POSTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_posts(posts):
    with open(POSTS_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)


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
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.5-flash-lite:generateContent"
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
    return json.loads(content)


def publish_to_facebook(post):
    graph_version = os.environ.get(
        "FACEBOOK_GRAPH_VERSION", "v27.0"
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

    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result.get("id"):
        raise Exception("Facebook did not return a post ID.")

    print("Facebook post published successfully.")
    print("Facebook Post ID:", result["id"])


posts = read_posts()

existing = next(
    (p for p in posts if p.get("date") == today),
    None
)

if existing:
    print("Today's post already exists. Reusing it.")
    post = existing
else:
    print("Generating today's AI post...")
    generated = generate_post()

    post = {
        "title": generated["title"],
        "content": generated["content"],
        "date": today
    }

    posts.insert(0, post)
    save_posts(posts)

    print("Website post saved successfully.")

try:
    publish_to_facebook(post)

except urllib.error.HTTPError as error:
    print("Facebook publishing failed.")
    print(error.read().decode("utf-8"))

except Exception as error:
    print("Facebook publishing failed:", str(error))
    raise
