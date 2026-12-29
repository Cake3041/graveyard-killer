"""Add missing gallery properties and views without replacing existing views."""
from daily import library, notion
from taxonomy import GROUPS, MACRO, SUB, PARENT

_, (db,) = library()
db_id = db["id"]
(source,) = notion("databases/" + db_id)["data_sources"]
path = "data_sources/" + source["id"]
props = notion(path)["properties"]
flags = {"⭐ Preferiti": "Preferiti", "📌 Da provare": "Da provare"}
schema = {name: {"checkbox": {}} for name in flags.values()}
colors = ["purple", "blue", "orange", "green", "pink", "yellow", "red", "gray"]
for name, options in [(MACRO, GROUPS), (SUB, PARENT)]:
    schema[name] = {"select": {"options": [
        {"name": opt, "color": colors[list(GROUPS).index(PARENT[opt] if name == SUB else opt)]}
        for opt in options]}}
cover = "Cover" if "Cover" in props else "Copertina"
schema[cover] = {"files": {}}
for key, value in schema.items():
    if key in props and props[key]["type"] != next(iter(value)):
        raise SystemExit("::error::Tipo campo incompatibile")
new = {k: v for k, v in schema.items() if k not in props}
if new:
    notion(path, {"properties": new}, "PATCH")
props = notion(path)["properties"]
for key in schema:
    assert key in props
for key, expected in [(MACRO, GROUPS), (SUB, PARENT)]:
    assert set(expected) <= {o["name"] for o in props[key]["select"]["options"]}
print("::notice::Campi e opzioni verificati")


def views():
    result = notion("views?database_id=" + db_id)
    if result["has_more"]:
        raise SystemExit("::error::Troppe viste")
    return {v["name"]: v for v in (notion("views/" + ref["id"]) for ref in result["results"])}


names = views()
for view, flag in {"Per argomento": None, **flags}.items():
    if view in names:
        continue
    config = {"type": "gallery" if flag else "board",
              "cover": {"type": "property", "property_id": props[cover]["id"]},
              "cover_size": "medium", "properties": [
                  {"property_id": p["id"], "visible": True} for k, p in props.items()
                  if p["type"] == "title" or k in (MACRO, SUB, *flags.values(), "Tag", "Tags")]}
    data = {"name": view, "database_id": db_id, "data_source_id": source["id"],
            "type": config["type"], "configuration": config}
    if flag:
        data["filter"] = {"property": flag, "checkbox": {"equals": True}}
    else:
        config["group_by"] = {"type": "select", "property_id": props[MACRO]["id"],
                              "sort": {"type": "manual"}}
    notion("views", data)
    print("::notice::Vista creata " + view)
assert {"Per argomento", *flags} <= views().keys()
print("::notice::Tre viste presenti")
