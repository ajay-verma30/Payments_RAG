import json
import re
from urllib.parse import urlparse, parse_qs

import requests

from config import (RAW_DIR, RAW_DOCS_DIR, LLMS_URL, KEYWORDS, MIN_WORDS,
                    EXTRA_URLS)


def run():
    RAW_DOCS_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: download llms.txt
    resp = requests.get(LLMS_URL, timeout=30)
    resp.raise_for_status()
    (RAW_DIR / "context.txt").write_text(resp.text, encoding="utf-8")

    # Step 2: all .md urls
    pattern = r'https?://[^\s\'"<>]+\.md'
    urls = []
    for line in resp.text.splitlines():
        urls.extend(re.findall(pattern, line))

    # Step 3: keep payments / refunds / disputes urls
    wanted = [u for u in urls if any(k in u.lower() for k in KEYWORDS)]
    wanted = list(dict.fromkeys(wanted + EXTRA_URLS))  # dedupe, keep order
    print(f"{len(wanted)} urls to fetch")

    # Step 4: fetch each doc
    for url in wanted:
        # name from the full path so different pages never overwrite each other
        name = urlparse(url).path.strip("/").removesuffix(".md").replace("/", "__")
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
        except requests.RequestException as e:
            print(f"[SKIP] {url} -> {e}")
            continue
        data = {"title": name, "url": url, "content": r.text}
        (RAW_DOCS_DIR / f"{name}.json").write_text(
            json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8"
        )

    # Step 5: pages that only index multiple UI variants -> fetch each variant
    for f in sorted(RAW_DOCS_DIR.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        content = doc["content"]
        if "## Index" in content and "multiple variants" in content.lower():
            for v_url in re.findall(r"\[[^\]]+\]\((https?://[^\)]+)\)", content):
                variant = parse_qs(urlparse(v_url).query).get("ui", ["variant"])[0]
                r = requests.get(v_url, timeout=30)
                r.raise_for_status()
                vdata = {
                    "title": f"{doc['title']} - {variant}",
                    "url": v_url,
                    "content": r.text,
                }
                out = RAW_DOCS_DIR / f"{f.stem}--{variant}.json"
                out.write_text(json.dumps(vdata, indent=4, ensure_ascii=False),
                               encoding="utf-8")
                print("Fetched variant:", out.name)

    # Step 6: drop tiny docs
    removed = 0
    for f in sorted(RAW_DOCS_DIR.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        if len(doc["content"].split()) < MIN_WORDS:
            f.unlink()
            removed += 1
    print(f"Removed {removed} short docs, "
          f"{len(list(RAW_DOCS_DIR.glob('*.json')))} remaining")


if __name__ == "__main__":
    run()
