# Notice

This is an **unofficial, community-maintained** project. It is not affiliated with, sponsored by or endorsed by IBM.

IBM, the IBM logo and MaaS360 are trademarks or registered trademarks of International Business Machines Corporation. Other names may be trademarks of their respective owners.

## What is in this repository

- **Code** (`tools/`, `build.sh`, the Postman scripts embedded in the collection) is original work, licensed under the [MIT License](LICENSE).
- **The published collection** (`postman/`) describes the *interface* of the MaaS360 Web Services API: HTTP methods, paths, parameter names, whether each parameter is required, request body structure, and the access-control properties each call needs. Each request cites the page of IBM's *MaaS360 API Reference Guide for Web Services* where the full documentation lives.
- **What is deliberately left out:** IBM's descriptive text, sample responses and response-code tables. `tools/validate.py` enforces this in CI.
- **The guide itself is never committed.** `.gitignore` and CI both block PDF files.

If you are a rights holder and have a concern about any content here, please open an issue and it will be addressed promptly.
