# Contributing

Contributions are welcome, especially **real-world verification**. The collection is generated from IBM's guide, and the guide has its own inconsistencies.

## Most valuable contributions

1. **"Verified on a live tenant" reports.** Open an issue with the request name, your instance (M1/M2/M3/M4/M6), and whether it worked as generated. Redact billing IDs, device IDs, tokens and user data.
2. **Fixes for guide inconsistencies.** For example, the V2 action prefix: the guide's samples use `action-apis/`, `action-mgmt-apis/` and `action-apis/action-mgmt-apis/`.
3. **Parser improvements** for a new guide revision.

## Ground rules

- **Never commit IBM's PDF** or text copied from it. The collection carries interface facts only, and CI enforces this.
- **Never commit credentials.** Keep your filled-in environment as `*.local.postman_environment.json`, which git ignores.
- **Don't hand-edit `postman/`.** Change the generator in `tools/` and rebuild, so the fix survives the next guide revision.

## Development

Requires Python 3.10 or later (on macOS: `brew install python@3.13`). `build.sh` picks the newest Python it finds and installs its dependencies into a private virtual environment under `.build/`.

```bash
./build.sh "/path/to/MaaS360 Webservices - Reference Guide - <version>.pdf"   # rebuild postman/ and validate
python3 tools/validate.py postman                                            # what CI runs
```

Pipeline:

| Step | Script | Output |
|---|---|---|
| Extract | `tools/extract_pdf.py` | `.build/guide.txt`, one marker per page |
| Parse | `tools/parse_guide.py` | `.build/endpoints.json`, structured endpoints |
| Generate | `tools/build_postman.py` | collection, environment, `ENDPOINTS.md` |
| Validate | `tools/validate.py` | schema, structure and content-safety checks |

When a new guide revision comes out, rebuild, review the `git diff` of `postman/ENDPOINTS.md` (it shows exactly which endpoints changed), and add a `CHANGELOG.md` entry.

## Releasing

Each release matches one IBM guide revision. After rebuilding and updating `CHANGELOG.md`:

```bash
git tag v10.91-2026-10-28      # guide version + guide "Updated" date
git push origin v10.91-2026-10-28
```

The **Publish Release** workflow validates the collection, then creates a GitHub Release with the collection, environment template and `ENDPOINTS.md` attached. The release notes come from the newest `CHANGELOG.md` section.
