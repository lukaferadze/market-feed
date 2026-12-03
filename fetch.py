"""Reads the public Telegram preview pages, sorts posts into sections, saves posts.json."""
import json, re, sys
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

CHANNELS = [("ninjanewstr", "Ninja News"), ("bricsnews", "BRICS News"), ("cointelegraph", "Cointelegraph")]
FIXED = {"bricsnews": "geopolitical", "cointelegraph": "crypto"}  # Ninja News is sorted by keywords
KEEP_DAYS, MAX_POSTS = 7, 500

KW = {
    "crypto": r"bitcoin|btc|ethereum|eth|crypto|etf|solana|xrp|stablecoin|binance|coinbase|token|blockchain|defi|altcoin|doge",
    "geopolitical": r"war|russia|ukraine|iran|israel|gaza|china|taiwan|sanction|nato|missile|ceasefire|troops|brics|kremlin|putin|zelensky|hormuz|strike|drone",
    "economic": r"fed|fomc|inflation|cpi|pce|gdp|jobs|payroll|unemployment|rate hike|rate cut|yield|treasury|dollar|dxy|oil|opec|gold|ecb|boj|tariff|bond",
    "fundamental": r"earnings|stock|shares|nasdaq|s&p|dow|nvidia|apple|tesla|revenue|ipo|guidance|profit|analyst|upgrade|downgrade",
}
ORDER = ["economic", "geopolitical", "crypto", "fundamental"]  # tie-break order


def classify(channel, text):
    if channel in FIXED:
        return FIXED[channel]
    low = text.lower()
    score = {k: len(re.findall(r"\b(?:%s)\b" % p, low)) for k, p in KW.items()}
    best = max(ORDER, key=lambda k: (score[k], -ORDER.index(k)))
    return best if score[best] else "fundamental"


def split_title(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    first = re.sub(r"^[^\w“\"‘'(\[$€£]+", "", lines[0]) if lines else ""
    rest = "\n".join(lines[1:])
    if len(first) > 140:
        m = re.search(r"[.!?](\s|$)", first[:140])
        cut = first[: m.end()].strip() if m else first[:137].rstrip() + "…"
        rest = (first[len(cut):].strip() + ("\n" + rest if rest else "")).strip() if m else (first + ("\n" + rest if rest else ""))
        first = cut
    return first, rest


def parse(html, channel, name):
    out = []
    for w in BeautifulSoup(html, "html.parser").select(".tgme_widget_message_wrap"):
        msg = w.select_one(".tgme_widget_message")
        el = w.select_one(".tgme_widget_message_text")
        t = w.select_one("a.tgme_widget_message_date time")
        if not (msg and el and t and msg.get("data-post")):
            continue
        for br in el.find_all("br"):
            br.replace_with("\n")
        text = re.sub(r"\n{3,}", "\n\n", el.get_text()).strip()
        if not text:
            continue
        title, body = split_title(text)
        pid = msg["data-post"]
        out.append({"id": pid, "channel": channel, "source": name, "time": t.get("datetime", ""),
                    "url": "https://t.me/" + pid, "section": classify(channel, text), "title": title, "body": body})
    return out


def main():
    try:
        old = json.load(open("posts.json", encoding="utf-8")).get("posts", [])
    except Exception:
        old = []
    posts = {p["id"]: p for p in old}
    for ch, name in CHANNELS:
        try:
            r = requests.get("https://t.me/s/" + ch, timeout=30, headers={"User-Agent": "Mozilla/5.0 (market-feed)"})
            r.raise_for_status()
            for p in parse(r.text, ch, name):
                posts[p["id"]] = p
        except Exception as e:
            print("failed", ch, e, file=sys.stderr)
    cutoff = (datetime.now(timezone.utc) - timedelta(days=KEEP_DAYS)).isoformat()
    keep = sorted((p for p in posts.values() if p["time"] >= cutoff), key=lambda p: p["time"], reverse=True)[:MAX_POSTS]
    new = json.dumps({"posts": keep}, ensure_ascii=False, indent=1)
    if not old or json.dumps({"posts": old}, ensure_ascii=False, indent=1) != new:
        open("posts.json", "w", encoding="utf-8").write(new)  # updated time lives in the newest post
        print("saved", len(keep))
    else:
        print("no changes")


if __name__ == "__main__":
    main()
