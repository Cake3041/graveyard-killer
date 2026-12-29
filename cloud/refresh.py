"""Replace only the initial three placeholder actions and their titles."""
from daily import inbox, notion, enrich


def plain(prop):
    return "".join(part["plain_text"] for part in prop[prop["type"]])


def protected(props):
    return (props["Link"]["url"], plain(props[summary]),
            [f.get("file", {}).get("url", "").split("?")[0] for f in props[cover]["files"]])


fields, rows, (names, options) = inbox(True)
summary = fields[3]
title, action = names[0], names[3]
cover = "Copertina" if "Copertina" in rows[0]["properties"] else "Cover"
count = 0
for row in rows:
    props = row["properties"]
    if not plain(props[action]).strip().lower().startswith("aprire il reel"):
        continue
    text = plain(props[summary])
    assert text and props[cover]["files"]
    generated = enrich(text, names, options)
    update = {k: generated[k] for k in (title, action)}
    expected = [update[k][props[k]["type"]][0]["text"]["content"] for k in update]
    if any(len(s) < 10 or "trascrizion" in s.lower() for s in expected):
        raise SystemExit("::error::Testo generico")
    path = "pages/" + row["id"]
    current = notion(path)
    if current["last_edited_time"] != row["last_edited_time"] or current["in_trash"]:
        raise SystemExit("::error::Scheda modificata durante la verifica")
    notion(path, {"properties": update}, "PATCH")
    saved = notion(path)["properties"]
    assert [plain(saved[k]) for k in update] == expected
    assert protected(saved) == protected(props)
    count += 1
    print(f"::notice::Schede aggiornate e verificate {count}")
print(f"::notice::Schede senza segnaposto {3-count}")
