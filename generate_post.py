
import os
import json
import urllib.request
import urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
FB_PAGE_ID = os.environ["FB_PAGE_ID"]
FB_PAGE_ACCESS_TOKEN = os.environ["FB_PAGE_ACCESS_TOKEN"]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_FILE = os.path.join(ROOT, "posts.json")

today = datetime.now(ZoneInfo("Asia/Colombo")).strftime("%Y-%m-%d")

def read_posts():
    if not os.path.exists(POSTS_FILE):
        return []
    with open(POSTS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)

def save_posts(posts):
    with open(POSTS_FILE, "w", encoding="utf-8") as file:
        json.dump(posts, file, ensure_ascii=False, indent=2)

posts = read_posts()

if any(post.get("date") == today for post in posts):
    print("Today's post already exists.")
    raise SystemExit(0)

prompt = """
Create one attractive marketing post for SIPSARA BOOK SHOP.
Write in Sinhala and English.
Mention books, stationery, gifts or shop services.
Use friendly language and suitable emojis.
Return ONLY valid JSON in this format:
{"title":"Short title","content":"Sinhala and English post"}
Do not invent discounts, prices or offers.
"""

payload = {
    "model": "gpt-4o-mini",
    "messages": [
        {"role": "user", "content": prompt}
    ],
    "response_format": {"type": "json_object"}
}

request = urllib.request.Request(
    "https://api.openai.com/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    },
    method="POST"
)

with urllib.request.urlopen(request, timeout=60) as response:
    result = json.loads(response.read().decode("utf-8"))

generated = json.loads(
    result["choices"][0]["message"]["content"]
)

post = {
    "title": generated["title"],
    "content": generated["content"],
    "date": today
}

posts.insert(0, post)
save_posts(posts)

print("Website post saved successfully.")

# Facebook publishing
try:
    graph_version = os.environ.get("FACEBOOK_GRAPH_VERSION", "v23.0")
    url = (
        f"https://graph.facebook.com/{graph_version}/"
        f"{FB_PAGE_ID}/feed"
    )

    message = post["title"] + "\n\n" + post["content"]

    data = urllib.parse.urlencode({
        "message": message,
        "access_token": FB_PAGE_ACCESS_TOKEN
    }).encode("utf-8")

    fb_request = urllib.request.Request(
        url,
        data=data,
        method="POST"
    )

    with urllib.request.urlopen(fb_request, timeout=60) as response:
        fb_result = json.loads(response.read().decode("utf-8"))

    print("Facebook post published:", fb_result)

except Exception as error:
    print("Facebook publishing failed:", error)
    print("Website post is still saved.")
