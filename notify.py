import json, os, urllib.request, xml.etree.ElementTree as ET

CHANNEL_ID = "UCNgwPKk85Heqys216zY-5dA"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
WEBHOOK = os.environ["DISCORD_WEBHOOK"]
STATE = "seen.json"
TEMPLATE = "@everyone NEW VIDEO 🏐\n{title}\n{link}"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}

def get_videos():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
    out = []
    for e in root.findall("a:entry", NS):
        vid = e.find("yt:videoId", NS).text
        title = e.find("a:title", NS).text
        out.append({"id": vid, "title": title, "link": f"https://www.youtube.com/watch?v={vid}"})
    return out

def post(msg):
    body = json.dumps({"content": msg, "allowed_mentions": {"parse": ["everyone"]}}).encode()
    req = urllib.request.Request(WEBHOOK, data=body, headers={"Content-Type": "application/json", "User-Agent": "KiraBot"})
    urllib.request.urlopen(req, timeout=30)

videos = get_videos()
if not os.path.exists(STATE):
    json.dump([v["id"] for v in videos], open(STATE, "w"))
    print("first run, saved", len(videos))
else:
    seen = set(json.load(open(STATE)))
    new = [v for v in videos if v["id"] not in seen]
    for v in reversed(new):
        post(TEMPLATE.format(**v))
        print("posted", v["title"])
    json.dump(list(seen | {v["id"] for v in videos}), open(STATE, "w"))
