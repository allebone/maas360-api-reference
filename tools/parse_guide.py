#!/usr/bin/env python3
"""Parse the extracted text of the IBM MaaS360 Web Services API Reference Guide
into a structured endpoints.json.

Usage: parse_guide.py <guide.txt> <out endpoints.json>

guide.txt is produced by extract_pdf.py (one "=====PAGE n=====" marker per page).
"""
import json
import re
import sys

CHAPTERS = [
    "Authentication", "Authentication 2.0", "Device", "Cloud Extender", "Device Actions (V1)",
    "Device Actions (V2)", "Device Enrollment", "Groups", "Group Actions", "My WatchList",
    "Policy", "Compliance Rules", "Applications",
    "Application Publication Workflow (for use by App Ecosystem Partners only)", "User",
    "User Actions", "Administrator", "Account", "Reporting", "Cisco ISE Integration",
    "Messaging", "Admin Audit", "Alerts", "Platform-Specific APIs",
]
# Chapters in the TOC that have no endpoints of their own
NON_API = {"IBM MaaS360® API Reference Guide For Web Services", "What’s New in this Guide",
           "Overview", "Compressed Content", "Error Codes", "Webservice usage limits",
           "Device View to Platform Matrix", "Device Actions to Platform Matrix",
           "Change History", "Notices", "Trademarks",
           "Terms and conditions for product documentation"}
# "Messaging" is both a TOC chapter heading and a single endpoint under Cisco ISE.
SINGLE_ENDPOINT_CHAPTERS = {"Messaging": "Cisco ISE Integration"}

HDR = re.compile(r"^(© Copyright IBM|US Government Users|Contract with IBM)")
METHOD_RE = re.compile(r"^(GET|POST|PUT|DELETE|PATCH)(?:\s+|(?=/))(\S.*)$")
ACTION_CHAPTERS = {"Device Actions (V2)", "Group Actions", "User Actions"}
PARAM_RE = re.compile(r"^(\S+)\s+(Required|Optional|Conditional|Mandatory)\b[^\s]*\s*(.*)$", re.I)
SECTION_MARKERS = ("Definition", "Parameters", "Sample Request", "Sample Response",
                   "Mandatory attributes in Response", "Access Control", "Request Body",
                   "Parameters in the API Body", "Sample request", "Sample response",
                   "Sample JSON Request", "Sample XML Request", "Sample JSON Response",
                   "Sample XML Response", "Response Code Messages", "HTTP Status Codes",
                   "Sample Request Parameters", "Request Headers", "Path Parameters",
                   "Query Parameters", "Response fields", "Error codes")


CHANGE_HISTORY_PAGE = 10 ** 6
CHAPTER_PAGES = {}


def load_pages(path):
    pages, cur, n = {}, [], 0
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        m = re.match(r"=====PAGE (\d+)=====", line)
        if m:
            if n:
                pages[n] = cur
            n, cur = int(m.group(1)), []
            continue
        if HDR.match(line):
            continue
        cur.append(line.rstrip())
    pages[n] = cur
    # drop the bare page-number line that follows the header
    for k, v in pages.items():
        if v and v[0].strip() == str(k):
            v.pop(0)
    return pages


def parse_toc(pages):
    entries = []
    toc_pages = [p for p in sorted(pages) if p < 15 and sum(bool(re.search(r"\.{5,}.*\d+\s*$", l.replace(" ", ""))) for l in pages[p]) > 5]
    for p in toc_pages:
        for line in pages[p]:
            m = re.match(r"^(.*?)\s*(?:\.\s?){3,}.*?(\d+)\s*$", line)
            if not m:
                continue
            title = re.sub(r"\s+", " ", m.group(1)).strip()
            entries.append((title, int(m.group(2))))
    global CHANGE_HISTORY_PAGE, CHAPTER_PAGES
    CHAPTER_PAGES = {t: pg for t, pg in entries if t in CHAPTERS}
    CHANGE_HISTORY_PAGE = next((pg for t, pg in entries if t == "Change History"), 10 ** 6)
    out, chapter = [], None
    for title, page in entries:
        if title.startswith("Release ") or title in NON_API:
            chapter = None if title in NON_API else chapter
            continue
        if title in CHAPTERS and title not in SINGLE_ENDPOINT_CHAPTERS:
            chapter = title
            if title in ACTION_CHAPTERS:
                out.append(dict(chapter=title, title=title, page=page, kind="action_template"))
            if title == "Authentication":
                out.append(dict(chapter=title, title="Authenticate (v1)", page=page, kind="endpoint"))
            continue
        if title in SINGLE_ENDPOINT_CHAPTERS:
            out.append(dict(chapter=SINGLE_ENDPOINT_CHAPTERS[title], title="Send Message (Messaging)",
                            page=page, match_title="Messaging", kind="endpoint"))
            continue
        if chapter:
            out.append(dict(chapter=chapter, title=title, page=page,
                            kind="action" if chapter in ACTION_CHAPTERS else "endpoint"))
    return out


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def flatten(pages):
    flat = []
    for p in sorted(pages):
        for line in pages[p]:
            flat.append((p, line))
    return flat


def find_start(flat, entry, after_idx):
    want = norm(entry.get("match_title", entry["title"]))
    for i in range(after_idx, len(flat)):
        p, line = flat[i]
        if p < entry["page"] - 1:
            continue
        if p > entry["page"] + 2:
            break
        if norm(line) == want:
            return i
    # fallback: first line of the page
    for i in range(after_idx, len(flat)):
        if flat[i][0] >= entry["page"]:
            return i
    return after_idx


def join_wrapped(lines, i):
    """Join a URL/path that wraps over lines (ends with '-' or '/' or next line continues)."""
    s = lines[i].strip()
    j = i + 1
    while j < len(lines):
        nxt = lines[j].strip()
        if not nxt or nxt.startswith(SECTION_MARKERS) or nxt.startswith("Content Type") or " " in nxt.split("?")[0] and not s.endswith(("-", "/", "=", "&")):
            break
        if s.endswith(("-", "/", "=", "&", "_")) or re.match(r"^[A-Za-z0-9_\-/{}<>?=&.%]+", nxt) and " " not in nxt:
            s += nxt
            j += 1
            continue
        break
    return s, j


def collect_block(lines, start, stops):
    out = []
    for k in range(start, len(lines)):
        t = lines[k].strip()
        if any(t.startswith(x) for x in stops):
            break
        out.append(lines[k])
    return out


def parse_params(block):
    params, cur = [], None
    for raw in block:
        t = raw.strip()
        if not t or t.startswith("Parameter Name") or t in ("Optional", "Description", "Required /"):
            continue
        m = PARAM_RE.match(t)
        if m and not t.startswith(("-", "•", "o ")) and re.match(r"^[A-Za-z_][\w.\[\]\-]*$", m.group(1)):
            cur = dict(name=m.group(1), required=m.group(2).lower() in ("required", "mandatory"),
                       requirement=m.group(2), description=m.group(3).strip())
            params.append(cur)
        elif cur:
            cur["description"] = (cur["description"] + " " + t).strip()
    for p in params:
        p["description"] = re.sub(r"\s+", " ", p["description"]).replace("web- service", "web-service")
    return params


def unwrap_columns(lines):
    """Re-join table cells the PDF split mid-word, e.g. 'Require' + 'd', 'Optiona' + 'l'."""
    out = []
    for l in lines:
        t = l.strip()
        if out and t in ("d", "l", "d /") and out[-1].rstrip().endswith(("Require", "Optiona")):
            out[-1] = out[-1].rstrip() + t[0]
            continue
        out.append(l)
    return out


def parse_section(lines, entry):
    lines = unwrap_columns(lines)
    ep = dict(entry)
    ep["raw"] = "\n".join(lines)
    # Method + path
    method = path = None
    for i, l in enumerate(lines):
        m = METHOD_RE.match(l.strip())
        if m and ("/" in m.group(2) or m.group(2).rstrip().endswith("-")):
            joined, _ = join_wrapped(lines, i)
            m2 = METHOD_RE.match(joined)
            method, path = m2.group(1), m2.group(2).strip()
            break
    ep["method"], ep["path"] = method, path
    # Content type
    ct = next((re.sub(r"^Content[- ]Type Header:?\s*", "", l.strip(), flags=re.I)
               for l in lines if re.match(r"^\s*Content[- ]Type Header", l, re.I)), None)
    ep["contentType"] = ct
    stops_all = SECTION_MARKERS + ("Actions", "Possible values for", "Response code", "Response Code")

    ALIASES = {
        "Sample Request": ["Sample Request", "Sample JSON Request", "Sample XML Request"],
        "Sample Response": ["Sample Response", "Sample JSON Response", "Sample XML Response"],
        "Parameters": ["Parameters", "Parameters (table)"],
    }

    def idx(marker):
        names = [m.lower() for m in ALIASES.get(marker, [marker])]
        for i, l in enumerate(lines):
            if l.strip().rstrip(":").strip().lower() in names:
                return i
        return None

    d = idx("Definition")
    raw_def = collect_block(lines, d + 1, stops_all) if d is not None else []
    BULLET = re.compile(r"^(❖|v|•|§|o|-)\s+")
    merged = []
    for x in raw_def:
        x = x.strip()
        if not x:
            continue
        if BULLET.match(x) or not merged:
            sub = x.startswith(("o ", "§ ", "- "))
            merged.append(("  " if sub else "") + BULLET.sub("", x))
        else:
            merged[-1] += " " + x
    ep["definition"] = merged
    p = idx("Parameters")
    ep["params"] = parse_params(collect_block(lines, p + 1, SECTION_MARKERS + ("Body -", "Request payload", "The request should", "Request Body"))) if p is not None else []
    for sub in ("Path Parameters", "Query Parameters"):
        k = idx(sub)
        if k is not None:
            got = parse_params(collect_block(lines, k + 1, SECTION_MARKERS))
            for g in got:
                g["in"] = "path" if sub.startswith("Path") else "query"
            ep["params"] += got
    k = idx("Request Headers")
    ep["headers"] = parse_params(collect_block(lines, k + 1, SECTION_MARKERS)) if k is not None else []
    pb = idx("Parameters in the API Body")
    if pb is None:
        pb = idx("Sample Request Parameters")
    ep["bodyParams"] = parse_params(collect_block(lines, pb + 1, SECTION_MARKERS + ("Actions",))) if pb is not None else []
    sr = idx("Sample Request")
    sample_req_lines = collect_block(lines, sr + 1, SECTION_MARKERS) if sr is not None else []
    ep["sampleRequestText"] = "\n".join(x.rstrip() for x in sample_req_lines).strip()
    # sample URL (first http line, wrapped)
    ep["sampleUrl"] = None
    ep["sampleUrls"] = []
    for i, l in enumerate(sample_req_lines):
        if "http" in l:
            s, _ = join_wrapped(sample_req_lines, i)
            s = re.sub(r"^(GET|POST|PUT|DELETE|PATCH)\s+", "", s)
            u = s[s.find("http"):].replace(" ", "")
            u = re.split(r"['\\]", u)[0]
            ep["sampleUrls"].append(u)
            if ep["sampleUrl"] is None:
                ep["sampleUrl"] = u
    # Request body (explicit section, or payload text)
    rb = idx("Request Body")
    body = collect_block(lines, rb + 1, ("Parameters", "Sample Request", "Sample Response", "Access Control")) if rb is not None else []
    if not body:
        for marker in ("Request payload:", "Request Payload:", "Sample request body in JSON:"):
            k = next((i for i, l in enumerate(lines) if l.strip().startswith(marker)), None)
            if k is not None:
                body = collect_block(lines, k + 1, ("Sample Request", "Sample Response", "Access Control", "•"))
                break
    if not body and sample_req_lines:
        # body embedded after the sample URL
        rest = [x for x in sample_req_lines if "http" not in x]
        k = next((i for i, x in enumerate(rest) if x.strip().startswith(("{", "<", "["))), None)
        if k is not None:
            body = rest[k:]
    ep["requestBody"] = "\n".join(x.rstrip() for x in body).strip() or None
    # multipart description
    mp = next((i for i, l in enumerate(lines) if l.strip().startswith("The request should contain")), None)
    ep["multipartNote"] = "\n".join(x.rstrip() for x in collect_block(lines, mp, ("Sample Response", "Access Control"))).strip() if mp is not None else None
    sp = idx("Sample Response")
    if sp is None:
        sp = next((i for i, l in enumerate(lines) if l.strip().startswith("Sample Response")), None)
    ep["sampleResponse"] = "\n".join(x.rstrip() for x in collect_block(lines, sp + 1, ("Mandatory attributes in Response", "Access Control", "Possible values for SourceID", "Response fields", "Error codes", "Response Code Messages"))).strip() if sp is not None else None
    ac = idx("Access Control")
    ep["accessControl"] = [x.strip().lstrip("- ").strip() for x in collect_block(lines, ac + 1, SECTION_MARKERS) if x.strip()] if ac is not None else []
    rc = next((i for i, l in enumerate(lines) if l.strip().startswith(("Response Code Messages", "HTTP Status Codes", "Response code", "Response Code", "Response fields", "Error codes"))), None)
    ep["responseCodes"] = "\n".join(x.rstrip() for x in collect_block(lines, rc, ("Access Control",)) ).strip() if rc is not None else None
    ma = idx("Mandatory attributes in Response")
    attrs = []
    if ma is not None:
        for x in collect_block(lines, ma + 1, SECTION_MARKERS):
            t = x.strip().lstrip("- ").strip()
            if not t:
                continue
            if not re.fullmatch(r"[A-Za-z_][\w.\[\]/]*", t):
                break  # end of the attribute list (tables/prose follow)
            attrs.append(t)
    ep["mandatoryResponseAttributes"] = attrs
    return ep


def parse_v2_actions(lines, base):
    """Device Actions (V2) / Group Actions: one URL template, many action types."""
    acts, cur = [], None
    for i, l in enumerate(lines):
        t = l.strip()
        m = re.match(r"^•\s*Action Type:\s*(\S+)", t)
        if m:
            title = lines[i - 1].strip() if i else m.group(1)
            cur = dict(actionType=m.group(1), title=title, text=[])
            acts.append(cur)
        elif cur is not None:
            cur["text"].append(l)
    return acts


def parse_action(lines, ep):
    """One action under Device/Group/User Actions (V2-style action API)."""
    txt = [l.strip() for l in lines]
    get = lambda pfx: next((t.split(":", 1)[1].strip() for t in txt if t.startswith(pfx)), None)
    ep["actionType"] = get("• Action Type")
    ep["actionDescription"] = get("• Description")
    ep["platform"] = get("• Platform")
    # conditions: lines between "Conditions" and next "• additionalParams"/"• Sample"
    cond, on = [], False
    for t in txt:
        if t.startswith("• Conditions"):
            on = True
            continue
        if on and (t.startswith("• additionalParams") or t.startswith("• Sample")):
            break
        if on and t:
            if cond and not t.startswith("•") and not re.match(r"^[A-Z]", t):
                cond[-1] += " " + t
            else:
                cond.append(t.lstrip("• ").strip())
    ep["conditions"] = cond
    k = next((i for i, t in enumerate(txt) if t.startswith("additionalParamsKey")), None)
    ep["additionalParams"] = parse_params(collect_block(lines, k + 1, ("• Sample",))) if k is not None else []
    k = next((i for i, t in enumerate(txt) if t.lower().startswith("• sample request:")), None)
    ep["sampleUrl"] = None
    if k is not None:
        blk = [x for x in collect_block(lines, k + 1, ("• Sample request body",)) if x.strip()]
        if blk:
            s_, _ = join_wrapped(blk, 0)
            ep["sampleUrl"] = s_.replace(" ", "")
    k = next((i for i, t in enumerate(txt) if t.lower().startswith("• sample request body")), None)
    ep["requestBody"] = None
    if k is not None:
        body, depth, started = [], 0, False
        for l in lines[k + 1:]:
            body.append(l.rstrip())
            depth += l.count("{") - l.count("}")
            started = started or "{" in l
            if started and depth <= 0:
                break
        ep["requestBody"] = "\n".join(body).strip()
    ep["method"] = "POST"
    return ep


def main(src, dst):
    pages = load_pages(src)
    toc = parse_toc(pages)
    flat = flatten(pages)
    starts, idx = [], 0
    for e in toc:
        idx = find_start(flat, e, idx)
        starts.append(idx)
        idx += 1
    end_of_api = next(i for i, (p, _) in enumerate(flat) if p >= CHANGE_HISTORY_PAGE)
    endpoints = []
    for k, e in enumerate(toc):
        a = starts[k]
        b = starts[k + 1] if k + 1 < len(toc) else end_of_api
        b = min(b, end_of_api) if a < end_of_api else b
        lines = [l for _, l in flat[a + 1:b]]
        if e.get("kind") == "action":
            ep = parse_action(lines, dict(e))
        else:
            ep = parse_section(lines, e)
        endpoints.append(ep)
    # drop stray duplicate TOC entries (heading with no body, immediately followed by same title)
    endpoints = [e for i, e in enumerate(endpoints)
                 if not (not e.get("method") and i + 1 < len(endpoints) and endpoints[i + 1]["title"] == e["title"])]
    first = pages[1] if 1 in pages else []
    upd = next((re.sub(r"^Updated\s*", "", l.strip()) for l in first if l.strip().startswith("Updated")), "")
    ver = next((re.sub(r"^For\s*v", "", l.strip()) for l in first if re.match(r"^\s*For v\d", l)), "")
    json.dump(dict(source=src, guide_version=ver, guide_updated=upd, chapter_pages=CHAPTER_PAGES, toc_count=len(toc), endpoints=endpoints), open(dst, "w"), indent=1, ensure_ascii=False)
    missing = [(e["chapter"], e["title"], e["page"]) for e in endpoints if not e.get("method")]
    print(f"{len(endpoints)} sections, {len(endpoints) - len(missing)} with method/path")
    for m in missing:
        print("  NO METHOD:", m)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
