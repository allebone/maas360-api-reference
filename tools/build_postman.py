#!/usr/bin/env python3
"""Build a Postman v2.1 collection + environment + endpoint index from endpoints.json.

Usage: build_postman.py <endpoints.json> <out_dir> --guide-version 10.91 --guide-date 2024-09-30
"""
import argparse
import json
import re
import uuid
from collections import OrderedDict, Counter
from pathlib import Path

ORDER = [
    "Authentication", "Device", "Cloud Extender", "Device Actions (V1)", "Device Actions (V2)",
    "Device Enrollment", "Groups", "Group Actions", "My WatchList", "Policy", "Compliance Rules",
    "Applications", "Application Publication Workflow (for use by App Ecosystem Partners only)",
    "User", "User Actions", "Administrator", "Account", "Reporting", "Admin Audit", "Alerts",
    "Platform-Specific APIs", "Cisco ISE Integration",
]
FOLDER_NOTES = {
    "Device Actions (V2)": "All V2 device actions share one endpoint; the action is chosen by the `{actionType}` path segment. "
                            "The guide's sample URLs use several prefixes (`action-apis/`, `action-mgmt-apis/`, `action-apis/action-mgmt-apis/`); "
                            "this collection uses `{{actionApiBasePath}}` (default `action-apis`) so you can switch all of them in one place.",
    "Group Actions": "Same action endpoint as Device Actions (V2), targeting a device group (`/group/{groupId}`).",
    "User Actions": "Same action endpoint as Device Actions (V2), targeting a user (`/user/{userId}`).",
    "Cisco ISE Integration": "These are the APIs that **Cisco ISE calls on the MDM** (MaaS360). They are included for completeness. "
                              "`MDM Server Info` uses a fixed URL on the MDM host (`{{iseMdmServer}}`).",
    "Application Publication Workflow (for use by App Ecosystem Partners only)": "Only for IBM App Ecosystem partners (app-vetting vendors).",
    "Admin Audit": "APIs intended for IBM QRadar / SIEM integrations.",
    "Account": "Most of these are partner-level APIs (provisioning and managing customer accounts).",
}
BILLING_NAMES = {"billingid", "billing_id", "loggedinbillingid", "loggedinuserbillingid", "partnerbillingid", "billingId".lower()}
PATH_VAR_DEFAULTS = {
    "deviceid": "{{deviceId}}", "devicecsn": "{{deviceId}}",
    "userid": "{{userIdentifier}}", "useridentifier": "{{userIdentifier}}", "user_identifier": "{{userIdentifier}}", "user": "{{userIdentifier}}",
    "groupid": "{{groupId}}", "groupidentifier": "{{groupId}}", "group_identifier": "{{groupId}}",
}
DESTRUCTIVE = re.compile(r"\b(wipe|delete|remove|expire|deactivate|hide)\b", re.I)
FILE_HINT = re.compile(r"(file to be uploaded|to be uploaded|\.ipa|\.apk|\.msi|\.exe|\.appx|binary|screenshot file|certificate file|upload(ed)? the|image file|icon file|\.p12|\.pem|\.zip)", re.I)


def uid():
    return str(uuid.uuid4())


def clean_path(path):
    """Normalise the guide's path text to a clean relative path + extra query names."""
    from urllib.parse import unquote
    p = unquote(path.strip())
    p = re.sub(r"/Authorization Header$", "", p)
    p = p.split("<appDetails>")[0]
    p = re.sub(r"^https?://(<[^>]+>|\$\{[^}]+\}|\{[^}]+\}|services\.fiberlink\.com|services(\.m\d)?\.maas360\.com|mdm-server)", "", p)
    p = p.replace(" ", "")
    if not p.startswith("/"):
        p = "/" + p
    extra_q = []
    if "?" in p:
        p, q = p.split("?", 1)
        for part in q.split("&"):
            name = re.sub(r"[<>{}\s]", "", part.split("=")[0])
            if name and name != "parameters" and not re.match(r"^\d+$", name):
                val = part.split("=", 1)[1] if "=" in part else ""
                extra_q.append((name, "" if re.search(r"[<{]", val) else val))
    # hard-coded billing ids in the guide's request lines
    p = re.sub(r"/customer/\d{6,}", "/customer/<billingId>", p)
    p = re.sub(r"/custome/\d+", "/customer/<billingId>", p)
    # {dashboardCode}{reportCode} -> reportCode is really a query param (see sample request)
    if p.endswith("{dashboardCode}{reportCode}"):
        p = p.replace("{dashboardCode}{reportCode}", "{dashboardCode}")
        extra_q.append(("reportCode", ""))
    return p.rstrip("/") if p != "/" else p, extra_q


def templatize(path):
    """Replace <x> / {x} placeholders. Returns (postman path string, [path variables])."""
    pvars = []

    def rep(m):
        raw = m.group(1).strip()
        key = raw.lower().replace(" ", "")
        if key in BILLING_NAMES:
            return "{{billingId}}"
        name = re.sub(r"[^A-Za-z0-9_]", "", raw) or "value"
        if name not in [v["key"] for v in pvars]:
            pvars.append({"key": name, "value": PATH_VAR_DEFAULTS.get(name.lower(), "")})
        return ":" + name
    out = re.sub(r"<\s*([^>]+?)\s*>|(?<!\{)\{(?!\{)([^}]+)\}(?!\})", lambda m: rep(type("M", (), {"group": lambda s, i: m.group(1) or m.group(2)})()), path)
    return out, pvars


VAR_FOR_PARAM = {"deviceid": "{{deviceId}}", "csn": "{{deviceId}}", "devicecsn": "{{deviceId}}"}


def sample_query(url):
    out = {}
    if url and "?" in url:
        out = _sample_query(url)
    return _Defaults(out)


class _Defaults(dict):
    def get(self, k, default=""):
        if k.lower() in VAR_FOR_PARAM:
            return VAR_FOR_PARAM[k.lower()]
        return super().get(k, default)


def _sample_query(url):
    q = url.split("?", 1)[1]
    out = {}
    for part in q.split("&"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip().strip("'")
    return out


def md_table(params):
    if not params:
        return ""
    if not any(p["description"] for p in params):
        rows = ["| Parameter | Required |", "|---|---|"]
        rows += [f"| `{p['name']}` | {'**Yes**' if p['required'] else p.get('requirement', 'Optional')} |" for p in params]
        return "\n".join(rows)
    rows = ["| Parameter | Required | Description |", "|---|---|---|"]
    for p in params:
        d = p["description"].replace("|", "\\|") or "—"
        rows.append(f"| `{p['name']}` | {'**Yes**' if p['required'] else p.get('requirement', 'Optional')} | {d} |")
    return "\n".join(rows)


def code(txt, lang="text"):
    if not txt:
        return ""
    return f"```{lang}\n{txt.strip()}\n```"


def guess_lang(txt):
    t = (txt or "").lstrip().lstrip('"')
    if t.startswith(("{", "[")):
        return "json"
    if t.startswith("<"):
        return "xml"
    return "text"


def describe(ep, method, raw_path):
    parts = [f"**`{method} {raw_path}`**  ·  *Reference guide p.{ep['page']}*", ""]
    if ep.get("definition"):
        parts += [(f"  - {d.strip()}" if d.startswith("  ") else f"- {d}") for d in ep["definition"]] + [""]
    if ep.get("actionType"):
        parts += [f"- **Action type:** `{ep['actionType']}`"]
        if ep.get("actionDescription"):
            parts += [f"- **Description:** {ep['actionDescription']}"]
        if ep.get("platform"):
            parts += [f"- **Platform:** {ep['platform']}"]
        parts.append("")
        if ep.get("conditions"):
            parts += ["### Conditions for the action to work"] + [f"- {c}" for c in ep["conditions"]] + [""]
    if ep.get("params"):
        parts += ["### Parameters", md_table(ep["params"]), ""]
    if ep.get("bodyParams"):
        parts += ["### Body fields", md_table(ep["bodyParams"]), ""]
    if ep.get("additionalParams"):
        parts += ["### `additionalParams`", md_table(ep["additionalParams"]), ""]
    if ep.get("multipartNote"):
        parts += ["### Multipart request format", code(ep["multipartNote"]), ""]
    if ep.get("accessControl"):
        parts += ["### Access control"] + [f"- {a}" for a in ep["accessControl"]] + [""]
    if ep.get("mandatoryResponseAttributes"):
        attrs = [a for a in ep["mandatoryResponseAttributes"] if a and a != "-"]
        if attrs:
            parts += ["### Mandatory response attributes", ", ".join(f"`{a}`" for a in attrs), ""]
    if ep.get("responseCodes"):
        parts += ["### Response codes", code(ep["responseCodes"]), ""]
    if ep.get("sampleRequestText") and not ep.get("actionType"):
        parts += ["### Sample request (from guide)", code(ep["sampleRequestText"]), ""]
    elif ep.get("sampleUrl"):
        parts += ["### Sample request (from guide)", code(ep["sampleUrl"]), ""]
    return "\n".join(parts).strip()


def file_param(p):
    if "isFile" in p:
        return p["isFile"]
    return bool(FILE_HINT.search(p["description"])) or p["name"].lower() in {
        "appsource", "file", "screenshots", "screenshot", "icon", "appicon", "certificate", "certfile",
        "csrfile", "sendmessage", "binary", "provisioningprofile", "dependencyfile", "scriptfile"}


def multipart_parts(note):
    """Parse '- Part N: Name = X; Value = ...' lines from the guide's multipart note."""
    parts = []
    for m in re.finditer(r"Part\s*\d+:\s*Name\s*=\s*([\w\-]+)\s*;\s*Value\s*=\s*([^\n]*)", note or ""):
        parts.append((m.group(1), m.group(2)))
    xml = None
    if note and "<" in note:
        lines = note.splitlines()
        start = next((i for i, l in enumerate(lines) if l.strip().startswith("<") and not l.strip().startswith("</")), None)
        if start is not None:
            root = re.match(r"\s*<([\w]+)", lines[start])
            end = next((i for i in range(start, len(lines)) if root and f"</{root.group(1)}>" in lines[i]), len(lines) - 1)
            xml = "\n".join(lines[start:end + 1]).strip()
    return parts, xml


def infer_ct(ep):
    ct = (ep.get("contentType") or "").lower()
    if ct:
        return ct
    for d in ep.get("definition", []):
        m = re.search(r"content[- ]?type(?: header)?\s*:?\s*(application/[\w\-]+|multipart/form-data)", d, re.I)
        if m:
            return m.group(1).lower()
        if re.fullmatch(r"\s*(application/x-www-form-urlencoded|multipart/form-data)\s*", d, re.I):
            return d.strip().lower()
    return ""


def build_body(ep, method, path_var_names, sample_q):
    ct = infer_ct(ep)
    rb = ep.get("requestBody")
    params = [p for p in ep.get("params", []) if p["name"].lower() not in BILLING_NAMES and p["name"] not in path_var_names]
    headers = []
    body = None
    if "multipart" in ct or ep.get("multipartNote"):
        parts, xml = multipart_parts(ep.get("multipartNote"))
        fd = []
        if parts:
            for name, val in parts:
                if "xml" in val.lower() and xml:
                    fd.append({"key": name, "value": xml, "type": "text", "contentType": "application/xml", "description": val.strip()})
                elif "xml" in val.lower() or "json" in val.lower():
                    fd.append({"key": name, "value": rb or "", "type": "text", "description": val.strip()})
                else:
                    fd.append({"key": name, "type": "file", "src": [], "description": val.strip()})
        else:
            if rb and guess_lang(rb) == "xml" and not params:
                fd.append({"key": "app_details", "value": rb, "type": "text", "contentType": "application/xml"})
            for p in params:
                if file_param(p):
                    fd.append({"key": p["name"], "type": "file", "src": [], "description": p["description"], "disabled": not p["required"]})
                else:
                    fd.append({"key": p["name"], "value": sample_q.get(p["name"], ""), "type": "text",
                               "description": p["description"], "disabled": not p["required"]})
        body = {"mode": "formdata", "formdata": fd}
        return body, headers, []
    if rb:
        lang = guess_lang(rb)
        txt = rb
        if ep.get("actionType"):
            txt = re.sub(r'("expiryDate"\s*:\s*)\d+', r'\1{{actionExpiryEpochMs}}', txt)
        body = {"mode": "raw", "raw": txt, "options": {"raw": {"language": lang if lang != "text" else "text"}}}
        headers.append({"key": "Content-Type", "value": "application/json" if lang == "json" else "application/xml"})
        # params not in path still go in the query for GET-like semantics
        return body, headers, []
    if method in ("POST", "PUT", "PATCH") and params and "json" not in ct:
        body = {"mode": "urlencoded", "urlencoded": [
            {"key": p["name"], "value": sample_q.get(p["name"], ""), "description": p["description"], "disabled": not p["required"]}
            for p in params]}
        return body, headers, []
    if "json" in ct and method in ("POST", "PUT"):
        obj = OrderedDict((p["name"], "") for p in params)
        body = {"mode": "raw", "raw": json.dumps(obj, indent=2), "options": {"raw": {"language": "json"}}}
        headers.append({"key": "Content-Type", "value": "application/json"})
        return body, headers, []
    # GET/DELETE: everything goes in the query string
    return None, headers, params


def example(ep, name, req):
    sr = ep.get("sampleResponse")
    if not sr or len(sr.strip()) < 2:
        return []
    lang = guess_lang(sr)
    txt = sr.strip()
    if txt.startswith('"{') and txt.endswith('}"'):
        txt = txt[1:-1].replace('""', '"')
        lang = "json"
    return [{
        "name": "Sample response (from reference guide)",
        "originalRequest": req,
        "status": "OK", "code": 200,
        "_postman_previewlanguage": lang if lang != "text" else "text",
        "header": [{"key": "Content-Type", "value": {"json": "application/json", "xml": "application/xml"}.get(lang, "text/plain")}],
        "body": txt,
    }]


def make_request(ep, action_tpl=None, prefix_counter=None):
    method = ep.get("method") or "GET"
    if action_tpl is not None:
        target = action_tpl["path"].rsplit("/", 2)  # .../device/{deviceCsn}
        raw_path = re.sub(r"\{actionType\}", ep["actionType"], action_tpl["path"])
        cleaned, extra_q = clean_path(raw_path)
        cleaned = "/{{actionApiBasePath}}" + cleaned
        display_path = raw_path
        params_src = dict(ep)
        params_src["params"] = action_tpl.get("params", [])
        params_src["bodyParams"] = action_tpl.get("bodyParams", [])
        params_src["accessControl"] = action_tpl.get("accessControl", [])
        params_src["definition"] = action_tpl.get("definition", [])
        params_src["sampleResponse"] = action_tpl.get("sampleResponse")
        ep_for_desc = params_src
        if not ep.get("requestBody"):
            ep = dict(ep)
            ep["requestBody"] = json.dumps(OrderedDict([("name", ep["actionType"]), ("description", ep["actionType"]),
                                                        ("expiryDate", 0), ("requestorWorkflow", "POSTMAN")]), indent=2)
        ep = dict(ep, contentType="application/json", sampleResponse=action_tpl.get("sampleResponse"))
        extra_q = []
    else:
        raw_path = ep["path"]
        cleaned, extra_q = clean_path(raw_path)
        for su in ep.get("sampleUrls", []):
            sp_, _ = clean_path(su)
            if len(sp_) > len(cleaned) and sp_.endswith(cleaned) and not sp_.startswith("/customer"):
                raw_path, cleaned = sp_, sp_
                break
        display_path = cleaned
        ep_for_desc = ep
    templ, pvars = templatize(cleaned)
    host_var = "{{iseMdmServer}}" if raw_path.startswith("https://mdm-server") else "{{baseUrl}}"
    path_names = {v["key"] for v in pvars}
    # describe path variables from the param table
    pdesc = {p["name"].lower(): p["description"] for p in ep_for_desc.get("params", [])}
    for v in pvars:
        v["description"] = pdesc.get(v["key"].lower(), "")
        if v["key"] == "actionType":
            v["value"] = ep.get("actionType", "")
    sample_q = sample_query(ep.get("sampleUrl"))
    body, headers, qparams = build_body(ep, method, path_names | {n.lower() for n in path_names}, sample_q)
    query = []
    seen = set()
    for p in qparams:
        if p["name"].lower() in BILLING_NAMES or p["name"] in path_names or p["name"] in seen:
            continue
        seen.add(p["name"])
        query.append({"key": p["name"], "value": sample_q.get(p["name"], ""), "description": p["description"],
                      "disabled": not p["required"]})
    for k, v in extra_q:
        if k not in seen and k.lower() not in BILLING_NAMES:
            seen.add(k)
            query.append({"key": k, "value": v or sample_q.get(k, ""), "description": "From the request line in the guide."})
    segs = [s for s in templ.split("/") if s]
    raw = host_var + "/" + "/".join(segs)
    enabled_q = [q for q in query if not q.get("disabled")]
    if query:
        raw += "?" + "&".join(f"{q['key']}={q['value']}" for q in enabled_q)
        if not enabled_q:
            raw = raw.rstrip("?")
    url = {"raw": raw, "host": [host_var], "path": segs}
    if query:
        url["query"] = query
    if pvars:
        url["variable"] = [{"key": v["key"], "value": v["value"], "description": v.get("description", "")} for v in pvars]
    for h in ep.get("headers", []):
        if h["name"].lower() != "authorization":
            headers.append({"key": h["name"], "value": "", "description": h["description"], "disabled": not h["required"]})
    req = {"method": method, "header": headers, "url": url,
           "description": describe(ep_for_desc, method, display_path)}
    if body:
        req["body"] = body
    if host_var == "{{iseMdmServer}}":
        req["auth"] = {"type": "noauth"}
    name = ep["title"]
    if DESTRUCTIVE.search(name) and not re.search(r"revoke|cancel|status|audit", name, re.I):
        name = "⚠️ " + name
    item = {"id": uid(), "name": name, "request": req, "response": example(ep, name, req)}
    return item


AUTH_DESC = """MaaS360 web services authenticate with an **app** that IBM Support provisions for your account (App ID, App Version, Platform ID and App Access Key) plus a **local admin** username/password.

**You normally never need to run these by hand.** The collection-level pre-request script authenticates automatically (Auth 2.0), caches `authToken` + `refreshToken`, refreshes before the 60-minute expiry, and adds the MaaS360 `Authorization` header to every request.

Tips from the guide:
- Use a **local** admin account (passwords for local admins don't expire). A Read-Only admin can only call read APIs; create/edit calls will return `401`.
- `401` with `errorCode` `1007` = token expired → regenerate. `1008` = invalid account.
- Instance root URLs: M1 `https://services.fiberlink.com`, M2 `https://services.m2.maas360.com`, M3 `https://services.m3.maas360.com`, M4 `https://services.m4.maas360.com`, M6 `https://services.m6.maas360.com`.
"""

AUTH_TEST = r"""
const body = pm.response.text();
const pick = (tag) => { const m = body.match(new RegExp('<\\s*' + tag + '>([^<]+)</\\s*' + tag + '>')); return m ? m[1].trim() : null; };
const store = (k, v) => (pm.environment.name && pm.environment.has(k)) ? pm.environment.set(k, v) : pm.collectionVariables.set(k, v);
pm.test('HTTP 200', () => pm.response.to.have.status(200));
pm.test('errorCode is 0', () => pm.expect(pick('errorCode')).to.eql('0'));
const tok = pick('authToken');
if (tok) {
  store('authToken', tok);
  store('authTokenExpiresAt', String(Date.now() + 55 * 60 * 1000));
  const rt = pick('refreshToken');
  if (rt) store('refreshToken', rt);
  console.log('MaaS360 auth token stored.');
}
""".strip()


def xml_auth_body(fields):
    inner = "\n".join(f"    <{k}>{{{{{v}}}}}</{k}>" for k, v in fields)
    return f"<authRequest>\n  <maaS360AdminAuth>\n{inner}\n  </maaS360AdminAuth>\n</authRequest>"


def auth_folder(v1, examples=True, pages=None):
    pages = pages or {}
    p1 = pages.get("Authentication", (v1 or {}).get("page", 0))
    p2 = pages.get("Authentication 2.0", p1)
    common = [("billingID", "billingId"), ("platformID", "platformId"), ("appID", "appId"), ("appVersion", "appVersion")]
    items = []
    reqs = [
        ("Authenticate (Auth 2.0) — get auth + refresh token", "/auth-apis/auth/2.0/authenticate/customer/{{billingId}}",
         common + [("appAccessKey", "appAccessKey"), ("userName", "adminUsername"), ("password", "adminPassword")],
         "Returns `authToken` (valid 60 min) **and** a `refreshToken`. Tests store both in variables.",
         '<authResponse>\n  <authToken>xxxx</authToken>\n  <errorCode>0</errorCode>\n  <refreshToken>xxxx</refreshToken>\n</authResponse>', p2),
        ("Refresh Token (Auth 2.0)", "/auth-apis/auth/2.0/refreshToken/customer/{{billingId}}",
         common + [("userName", "adminUsername"), ("refreshToken", "refreshToken")],
         "Exchanges the stored `refreshToken` for a new `authToken`. Use the **same local username** that generated the refresh token. "
         "Refresh tokens can also expire. If that happens, call Authenticate (Auth 2.0) again.",
         '<authResponse>\n  <authToken>xxxxx</authToken>\n  <errorCode>0</errorCode>\n  <refreshToken>xxxxx</refreshToken>\n</authResponse>', p2),
        ("Authenticate (v1, legacy)", "/auth-apis/auth/1.0/authenticate/{{billingId}}",
         common + [("appAccessKey", "appAccessKey"), ("userName", "adminUsername"), ("password", "adminPassword")],
         "Original authentication call. Returns an `authToken` valid for 60 minutes (no refresh token).",
         (v1 or {}).get("sampleResponse") or "", p1),
    ]
    for name, path, fields, desc, sample, page in reqs:
        segs = [s for s in path.split("/") if s]
        req = {"method": "POST", "auth": {"type": "noauth"},
               "header": [{"key": "Content-Type", "value": "application/xml"}, {"key": "Accept", "value": "application/xml"}],
               "url": {"raw": "{{baseUrl}}" + path, "host": ["{{baseUrl}}"], "path": segs},
               "body": {"mode": "raw", "raw": xml_auth_body(fields), "options": {"raw": {"language": "xml"}}},
               "description": f"**`POST {path.replace('{{billingId}}', '<billingId>')}`**  ·  *Reference guide p.{page}*\n\n{desc}"}
        items.append({"id": uid(), "name": name, "request": req,
                      "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": AUTH_TEST.splitlines()}}],
                      "response": [{"name": "Sample response (from reference guide)", "originalRequest": req, "status": "OK", "code": 200,
                                    "_postman_previewlanguage": "xml", "header": [{"key": "Content-Type", "value": "application/xml"}],
                                    "body": sample}] if (sample and examples) else []})
    return {"id": uid(), "name": "01 · Authentication", "description": AUTH_DESC, "item": items,
            "auth": {"type": "noauth"}}


PRE_REQUEST = r"""
// MaaS360 auto-auth
// Keeps {{authToken}} valid: uses the cached token, refreshes it with the refresh token,
// or authenticates from scratch (Auth 2.0), then adds the Authorization header to the request.
// Requests inside "01 · Authentication" skip this.
const v = (k) => pm.variables.get(k);
const store = (k, val) => (pm.environment.name && pm.environment.has(k)) ? pm.environment.set(k, val) : pm.collectionVariables.set(k, val);

// Fresh expiry for V2 action bodies: now + 7 days (epoch ms)
pm.variables.set('actionExpiryEpochMs', String(Date.now() + 7 * 24 * 3600 * 1000));

const url = pm.request.url.toString();
if (url.includes('/auth-apis/')) return;
if (url.includes('{{iseMdmServer}}') || url.includes('/ciscoise/mdminfo')) return;

const setAuth = (tok) => pm.request.headers.upsert({ key: 'Authorization', value: 'MaaS token="' + tok + '"' });
const token = v('authToken');
const exp = parseInt(v('authTokenExpiresAt') || '0', 10);
if (v('autoAuth') === 'false') { if (token) setAuth(token); return; }
if (token && Date.now() < exp) { setAuth(token); return; }

const pick = (body, tag) => { const m = body.match(new RegExp('<\\s*' + tag + '>([^<]+)</\\s*' + tag + '>')); return m ? m[1].trim() : null; };
const xml = (fields) => '<authRequest><maaS360AdminAuth>' +
  Object.entries(fields).map(([k, val]) => `<${k}>${val}</${k}>`).join('') + '</maaS360AdminAuth></authRequest>';
const base = { billingID: v('billingId'), platformID: v('platformId'), appID: v('appId'), appVersion: v('appVersion') };

const missing = ['baseUrl', 'billingId', 'appId', 'appVersion', 'platformId', 'adminUsername']
  .filter((k) => !v(k));
if (missing.length) { console.warn('MaaS360 auto-auth skipped; set these variables: ' + missing.join(', ')); return; }

const send = (path, fields, label, onFail) => pm.sendRequest({
  url: v('baseUrl') + path, method: 'POST',
  header: { 'Content-Type': 'application/xml', 'Accept': 'application/xml' },
  body: { mode: 'raw', raw: xml(fields) }
}, (err, res) => {
  const body = res ? res.text() : '';
  const tok = !err && res.code === 200 ? pick(body, 'authToken') : null;
  if (tok) {
    store('authToken', tok);
    store('authTokenExpiresAt', String(Date.now() + 55 * 60 * 1000));
    const rt = pick(body, 'refreshToken'); if (rt) store('refreshToken', rt);
    setAuth(tok);
    console.log('MaaS360 ' + label + ' OK');
  } else if (onFail) { onFail(); }
  else { console.error('MaaS360 ' + label + ' failed', err || (res && res.code), body); }
});

const fullAuth = () => send(`/auth-apis/auth/2.0/authenticate/customer/${v('billingId')}`,
  Object.assign({}, base, { appAccessKey: v('appAccessKey'), userName: v('adminUsername'), password: v('adminPassword') }),
  'authenticate (2.0)');

if (v('refreshToken')) {
  send(`/auth-apis/auth/2.0/refreshToken/customer/${v('billingId')}`,
    Object.assign({}, base, { userName: v('adminUsername'), refreshToken: v('refreshToken') }), 'refresh token', fullAuth);
} else {
  fullAuth();
}
""".strip()

TESTS = r"""
// Shared checks run after every response
const store = (k, val) => (pm.environment.name && pm.environment.has(k)) ? pm.environment.set(k, val) : pm.collectionVariables.set(k, val);
if (pm.response.code === 401) {
  store('authTokenExpiresAt', '0');   // force re-auth on the next request
  console.warn('401 from MaaS360: token cleared, send the request again. Read-only admins also get 401 on write APIs.');
}
const rem = pm.response.headers.get('X-Rate-Limit-Remaining');
if (rem) console.log(`MaaS360 rate limit: ${rem}/${pm.response.headers.get('X-Rate-Limit-Max')} left (resets in ${pm.response.headers.get('X-Rate-Limit-ResetWindow')}s)`);
pm.test('No server error', () => pm.expect(pm.response.code).to.be.below(500));
""".strip()


def collection_description(version, date, counts, source_name, action_prefix_note):
    rows = "\n".join(f"| {n} | {c} |" for n, c in counts)
    ed = ("Interface facts only: methods, paths, parameter names, required flags, body structure "
          "and access-control properties. Each request cites the page of IBM's guide that has the full description.\n\n"
          "*Unofficial community project. Not affiliated with or endorsed by IBM. IBM and MaaS360 are trademarks of IBM Corp.*")
    params_line = "Each parameter is listed with whether it is required; see the cited guide page for its meaning."
    example_line = "Requests cite the guide page for definitions, response samples and response codes."
    return f"""# IBM MaaS360 Web Services API — v{version}

Every endpoint in the **IBM MaaS360 API Reference Guide for Web Services, v{version}** (updated {date}), as a ready-to-run Postman collection.

{ed}

## Quick start
1. Import this collection **and** the `MaaS360 – Template` environment; select the environment.
2. Fill in `baseUrl` (your instance), `billingId`, `adminUsername`, `adminPassword`, `appId`, `appVersion`, `platformId` (3), `appAccessKey`.
3. Send any request. The collection's pre-request script authenticates (Auth 2.0), caches the token for 55 min, refreshes it with the refresh token, and adds the MaaS360 `Authorization` header to every request.

## Conventions
- **Required** parameters are enabled; **optional** ones are present but disabled; tick them to use them. {params_line}
- Path variables (`:deviceId`, `:groupId`, …) appear in the request's *Params* tab. Common ones default to `{{{{deviceId}}}}`, `{{{{userIdentifier}}}}`, `{{{{groupId}}}}`.
- {example_line}
- ⚠️ marks destructive calls (wipe, delete, remove, hide, expire, deactivate).
- Many v1 APIs answer in XML. v2 search APIs answer JSON unless you send `Accept: application/xml`.
- Large responses: add `Accept-Encoding: deflate` to receive compressed content.
- Request bodies follow the guide's samples (with `<placeholders>`); replace placeholders before sending.
- {action_prefix_note}

## Limits & errors (from the guide)
Daily default limits per account: device-apis 100,000 · auth-apis 250,000 · application-apis 100,000 · user-apis 100,000 · actions 100,000.
Responses carry `X-Rate-Limit-Max`, `X-Rate-Limit-Remaining`, `X-Rate-Limit-ResetWindow` (logged to the Postman console). Over the limit → `429` (sometimes `500`).
`500` = report a bug, don't retry · `502`/`503` = retry after 10 min.

## Coverage
| Folder | Requests |
|---|---|
{rows}
"""


EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}")


def scrub_emails(text):
    """Replace every e-mail address that isn't on an example domain (sample data in the guide
    contains real-looking addresses)."""
    return EMAIL.sub(lambda m: m.group(0) if re.search(r"@(\w+\.)*example\.(com|org|net)$", m.group(0)) else "user@example.com", text)


def redact(ep):
    """Keep only the interface facts (method, path, parameter names, required flags,
    body structure, access-control properties) and drop the guide's prose and sample payloads."""
    ep = json.loads(json.dumps(ep))
    for key in ("params", "bodyParams", "additionalParams", "headers"):
        for p in ep.get(key, []):
            p["isFile"] = file_param(p)
            p["description"] = ""
    for key in ("definition", "conditions"):
        ep[key] = []
    for key in ("sampleResponse", "responseCodes", "multipartNote", "sampleRequestText", "sampleUrl", "actionDescription", "raw"):
        ep[key] = None
    return ep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("endpoints")
    ap.add_argument("out_dir")
    ap.add_argument("--guide-version", required=True)
    ap.add_argument("--guide-date", required=True)
    ap.add_argument("--source-name", default="MaaS360 Webservices - Reference Guide")
    a = ap.parse_args()
    from datetime import datetime
    try:
        iso = datetime.strptime(a.guide_date.strip(), "%d %B %Y").strftime("%Y-%m-%d")
    except ValueError:
        iso = re.sub(r"\W+", "-", a.guide_date.strip())
    data = json.load(open(a.endpoints))
    eps = data["endpoints"]
    # drop stray TOC duplicates with no body
    titles = Counter(e["title"] for e in eps)
    eps = [e for e in eps if e.get("method") or e.get("kind") == "action" or titles[e["title"]] == 1]
    eps = [e for e in eps if e.get("method") or e.get("kind") == "action"]

    prefixes = Counter()
    for e in eps:
        if e.get("kind") == "action" and e.get("sampleUrl"):
            m = re.match(r"https?://[^/]+/(.*?)/?actions/1\.0/", e["sampleUrl"])
            if m:
                prefixes[m.group(1)] += 1
    top_prefix = prefixes.most_common(1)[0][0] if prefixes else "action-apis"
    eps = [redact(e) for e in eps]
    templates = {e["chapter"]: e for e in eps if e.get("kind") == "action_template"}

    folders = OrderedDict((c, []) for c in ORDER)
    v1_auth = None
    for e in eps:
        if e["chapter"] == "Authentication":
            v1_auth = e
            continue
        if e.get("kind") == "action_template":
            continue
        if e.get("kind") == "action":
            item = make_request(e, action_tpl=templates[e["chapter"]])
        else:
            item = make_request(e)
        folders.setdefault(e["chapter"], []).append(item)

    out_items = [auth_folder(v1_auth, examples=False, pages=data.get("chapter_pages"))]
    counts = [("01 · Authentication", 3)]
    for i, (chapter, items) in enumerate(((c, it) for c, it in folders.items() if c != "Authentication" and it), start=2):
        label = chapter.replace(" (for use by App Ecosystem Partners only)", " (partners)")
        fname = f"{i:02d} · {label}"
        f = {"id": uid(), "name": fname, "item": items}
        if chapter in FOLDER_NOTES:
            f["description"] = FOLDER_NOTES[chapter]
        if chapter in templates:
            t = templates[chapter]
            f["description"] = (f.get("description", "") + "\n\n" + describe(t, "POST", t["path"])).strip()
        out_items.append(f)
        counts.append((fname, len(items)))

    total = sum(c for _, c in counts)
    note = (f"V2 action APIs (device/group/user actions) use `{{{{actionApiBasePath}}}}` = `{top_prefix}` "
            f"(most common prefix in the guide's samples: {dict(prefixes)}).")
    variables = [
        ("baseUrl", "https://services.m3.maas360.com", "Instance root. M1 https://services.fiberlink.com · M2 https://services.m2.maas360.com · M3 https://services.m3.maas360.com · M4 https://services.m4.maas360.com · M6 https://services.m6.maas360.com"),
        ("billingId", "", "Customer billing ID"),
        ("adminUsername", "", "Local MaaS360 admin username"),
        ("adminPassword", "", "Local MaaS360 admin password"),
        ("appId", "", "App ID provisioned by IBM Support"),
        ("appVersion", "", "App version provisioned by IBM Support"),
        ("platformId", "3", "Platform ID (guide: use 3)"),
        ("appAccessKey", "", "App access key (Setup > Web Services API > Manage Access Keys)"),
        ("authToken", "", "Set automatically"),
        ("refreshToken", "", "Set automatically"),
        ("authTokenExpiresAt", "0", "Set automatically (epoch ms)"),
        ("autoAuth", "true", "Set to false to disable the automatic authentication script"),
        ("deviceId", "", "Default device CSN / MaaS360 device ID for device requests"),
        ("userIdentifier", "", "Default user identifier for user requests"),
        ("groupId", "", "Default group identifier for group requests"),
        ("actionApiBasePath", top_prefix, "Path prefix for V2 action APIs"),
        ("iseMdmServer", "https://mdm-server", "Only for Cisco ISE 'MDM Server Info'"),
    ]
    collection = {
        "info": {
            "_postman_id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"maas360-webservices-{a.guide_version}")),
            "name": f"IBM MaaS360 Web Services API — v{a.guide_version} ({a.guide_date})",
            "description": collection_description(a.guide_version, a.guide_date, counts, a.source_name, note),
            "version": f"{a.guide_version}+{iso}",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        # No collection-level auth: Postman's import-time secret scanner replaces an auth value
        # like 'MaaS token="{{authToken}}"' with a vault placeholder, which breaks every request.
        # The pre-request script adds the Authorization header instead.
        "auth": {"type": "noauth"},
        "event": [
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": PRE_REQUEST.splitlines()}},
            {"listen": "test", "script": {"type": "text/javascript", "exec": TESTS.splitlines()}},
        ],
        "variable": [{"key": k, "value": val, "description": d} for k, val, d in variables],
        "item": out_items,
    }
    env = {
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"maas360-env-{a.guide_version}")),
        "name": "MaaS360 – Template",
        "values": [{"key": k, "value": val, "type": "secret" if k in ("adminPassword", "appAccessKey", "authToken", "refreshToken") else "default",
                    "enabled": True} for k, val, _ in variables],
        "_postman_variable_scope": "environment",
    }
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cpath = out / f"MaaS360-WebServices-v{a.guide_version}_{iso}.postman_collection.json"
    epath = out / "MaaS360-Template.postman_environment.json"
    cpath.write_text(scrub_emails(json.dumps(collection, indent=2, ensure_ascii=False)))
    epath.write_text(json.dumps(env, indent=2, ensure_ascii=False))

    # Markdown endpoint index
    lines = [f"# MaaS360 Web Services endpoint index (guide v{a.guide_version}, {a.guide_date})", "",
             f"{total} requests. ⚠️ = destructive. Page numbers refer to the reference guide.", ""]
    for f in out_items:
        lines += [f"## {f['name']}", "", "| Method | Path | Name | Page |", "|---|---|---|---|"]
        for it in f["item"]:
            r = it["request"]
            path = "/" + "/".join(r["url"]["path"])
            pg = re.search(r"p\.(\d+)", r["description"])
            lines.append(f"| `{r['method']}` | `{path}` | {it['name']} | {pg.group(1) if pg else ''} |")
        lines.append("")
    (out / "ENDPOINTS.md").write_text("\n".join(lines))
    print(f"wrote {cpath}: {total} requests in {len(out_items)} folders; action prefixes {dict(prefixes)}")


if __name__ == "__main__":
    main()
