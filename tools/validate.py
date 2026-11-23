#!/usr/bin/env python3
"""Validate the published Postman files.

Usage: validate.py [postman_dir] [--schema path/to/collection-v2.1.json]

Checks
  1. Each collection validates against the official Postman Collection v2.1 JSON schema.
  2. Structure: every request has a method, a {{baseUrl}}/{{iseMdmServer}} URL and a guide-page citation;
     request names are unique within a folder; ENDPOINTS.md lists the same number of requests.
  3. Content safety: no saved example responses, no parameter prose copied from the guide,
     no e-mail addresses outside example domains, no IBM copyright lines,
     and the environment template carries no credentials.
Exit code 1 on any failure.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

SCHEMA_URL = "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
ROOT = Path(__file__).resolve().parent.parent
ALLOWED_PARAM_TEXT = {"", "From the request line in the guide."}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
SECRET_KEYS = {"adminPassword", "appAccessKey", "authToken", "refreshToken", "adminUsername", "billingId", "appId"}


def load_schema(path):
    if path:
        return json.loads(Path(path).read_text())
    cache = ROOT / ".build" / "postman-collection-v2.1.schema.json"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(SCHEMA_URL, headers={"User-Agent": "maas360-postman-validator/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            cache.write_bytes(r.read())
    return json.loads(cache.read_text())


def walk(items, trail=()):
    for it in items:
        if "item" in it:
            yield from walk(it["item"], trail + (it["name"],))
        else:
            yield trail, it


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    schema_path = sys.argv[sys.argv.index("--schema") + 1] if "--schema" in sys.argv else None
    if schema_path in args:
        args.remove(schema_path)
    pdir = Path(args[0]) if args else ROOT / "postman"
    errors = []
    err = errors.append

    import jsonschema
    validator = jsonschema.Draft4Validator(load_schema(schema_path))

    collections = sorted(pdir.glob("*.postman_collection.json"))
    if not collections:
        err(f"no collection found in {pdir}")
    for cpath in collections:
        text = cpath.read_text()
        col = json.loads(text)
        for e in list(validator.iter_errors(col))[:20]:
            err(f"{cpath.name}: schema: {list(e.path)[:6]} {e.message[:160]}")

        # Postman's import-time secret scanner swaps auth values that look like credentials for
        # vault placeholders, so the Authorization header must come from the pre-request script.
        if col.get("auth", {}).get("type") not in (None, "noauth"):
            err(f"{cpath.name}: collection-level auth must be 'noauth' (the pre-request script adds the header)")
        n = 0
        names = {}
        for trail, it in walk(col["item"]):
            n += 1
            where = " / ".join(trail + (it["name"],))
            r = it.get("request", {})
            if r.get("auth", {}).get("type") not in (None, "noauth"):
                err(f"{where}: request-level auth must be 'noauth'")
            if not r.get("method"):
                err(f"{where}: missing method")
            raw = r.get("url", {}).get("raw", "")
            if not raw.startswith(("{{baseUrl}}/", "{{iseMdmServer}}/")):
                err(f"{where}: unexpected URL {raw[:80]}")
            if re.search(r"[<>\s]", raw.split("?")[0]):
                err(f"{where}: unresolved placeholder or whitespace in URL path")
            if not re.search(r"p\.\d+", r.get("description", "")):
                err(f"{where}: no guide page citation")
            key = (trail, it["name"])
            if key in names:
                err(f"{where}: duplicate request name in folder")
            names[key] = 1
            # content safety
            m = re.search(r"### Mandatory response attributes\n(.*?)(\n\n|$)", r.get("description", ""), re.S)
            if m and not all(re.fullmatch(r"`[A-Za-z_][\w.\[\]/]*`", t.strip()) for t in m.group(1).split(",")):
                err(f"{where}: mandatory response attributes contain more than attribute names")
            if it.get("response"):
                err(f"{where}: saved example responses must not be published")
            for q in r.get("url", {}).get("query", []) + r.get("url", {}).get("variable", []) + \
                    r.get("body", {}).get("urlencoded", []) + r.get("body", {}).get("formdata", []):
                if q.get("description", "") not in ALLOWED_PARAM_TEXT:
                    err(f"{where}: parameter '{q.get('key')}' carries guide prose")
                    break

        for m in EMAIL.finditer(text):
            if not re.search(r"@(\w+\.)*example\.(com|org|net)$", m.group(0)):
                err(f"{cpath.name}: non-example e-mail address {m.group(0)}")
        if re.search(r"©\s*Copyright IBM|Restricted Rights", text):
            err(f"{cpath.name}: contains IBM copyright boilerplate")

        idx = pdir / "ENDPOINTS.md"
        if idx.exists():
            rows = sum(1 for l in idx.read_text().splitlines() if l.startswith("| `"))
            if rows != n:
                err(f"ENDPOINTS.md lists {rows} requests, collection has {n}")
        print(f"{cpath.name}: {n} requests checked")

    for epath in pdir.glob("*.postman_environment.json"):
        env = json.loads(epath.read_text())
        for v in env.get("values", []):
            if v["key"] in SECRET_KEYS and v.get("value"):
                err(f"{epath.name}: '{v['key']}' must be empty in the committed template")

    if errors:
        print(f"\nFAILED ({len(errors)} problem(s)):")
        for e in errors[:100]:
            print("  -", e)
        sys.exit(1)
    print("OK: schema valid, structure consistent, content-safety checks passed.")


if __name__ == "__main__":
    main()
