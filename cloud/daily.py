"""Daily Notion inbox. Never log page content, URLs or API error bodies."""
import json
import os
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError


def notion(path, payload=None, method=None):
    time.sleep(0.36)
    req = Request("https://api.notion.com/v1/" + path,
                  data=json.dumps(payload).encode() if payload is not None else None,
                  method=method, headers={
                      "Authorization": "Bearer " + os.environ["NOTION_TOKEN"],
                      "Notion-Version": "2025-09-03", "Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise SystemExit(f"::error::Notion HTTP {exc.code}") from None


def pages(path, query=None):
    cursor = None
    while True:
        params = {"start_cursor": cursor} if cursor else {}
        if query is None:
            result = notion(path + ("?start_cursor=" + cursor if cursor else ""))
        else:
            result = notion(path, {**query, **params})
        yield from result["results"]
        if not result["has_more"]:
            break
        cursor = result["next_cursor"]


def library():
    results = pages("search", {"query": "Graveyard Killer",
                               "filter": {"property": "object", "value": "page"}})
    roots = [p["id"] for p in results if "".join(
        t["plain_text"] for prop in p["properties"].values()
        for t in prop.get("title", [])).strip().lower() == "graveyard killer"]
    if len(roots) != 1:
        raise SystemExit("::error::Pagina Graveyard Killer non univoca")
    blocks = list(pages(f"blocks/{roots[0]}/children"))
    dbs = [b for b in blocks if b["type"] == "child_database"]
    return roots[0], dbs


if __name__ == "__main__":
    root, dbs = library()
    print(f"::warning::Database presenti {len(dbs)}")
    for db in dbs:
        for source in notion("databases/" + db["id"])["data_sources"]:
            props = notion("data_sources/" + source["id"])["properties"]
            print("::warning::Tipi " + " ".join(p["type"] for p in props.values()))
