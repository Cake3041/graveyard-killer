from daily import library, notion, pages, metadata_fields, enrich

_, (db,) = library()
(source,) = notion("databases/" + db["id"])["data_sources"]
path = "data_sources/" + source["id"]
schema = notion(path)["properties"]
names, options = metadata_fields(schema)
title = names[0]
rows = list(pages(path + "/query", {"filter": {"property": title, "title": {"contains": "Da leggere"}}}))
for row in rows:
    props = row["properties"]
    old = "".join(t["plain_text"] for t in props[title]["title"]).strip()
    if old.casefold().removeprefix("⏳").strip() != "da leggere":
        continue
    text = "".join(t["plain_text"] for t in props["Riassunto"]["rich_text"]).strip()
    link = props["Link"]["url"]
    target = "pages/" + row["id"]
    if not text:
        blocks = notion("blocks/" + row["id"] + "/children?page_size=1")["results"]
        print(f"::notice::Senza riassunto, link {bool(link)}, blocchi {bool(blocks)}")
        continue
    if not link or (props["Stato"]["select"] or {}).get("name") != "Elaborato":
        print("::notice::Scheda non elaborata o senza link")
        continue
    new = enrich(text, names, options)[title]
    value = new["title"][0]["text"]["content"]
    assert value.casefold() != "da leggere"
    current = notion(target)
    assert current["last_edited_time"] == row["last_edited_time"] and not current["in_trash"]
    notion(target, {"properties": {title: new}}, "PATCH")
    saved = notion(target)["properties"]
    assert saved[title]["title"][0]["plain_text"] == value
    assert saved["Link"] == props["Link"] and saved["Riassunto"] == props["Riassunto"]
    print("::notice::Titolo aggiornato e verificato")
print(f"::notice::Corrispondenze {len(rows)}")
