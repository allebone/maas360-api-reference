# Changelog

Versions follow the IBM reference guide they were generated from: `<guide version>+<guide "Updated" date>`.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [10.91+2026-10-28] - 2026-11-10

First public release, generated from *MaaS360 API Reference Guide for Web Services* v10.91, updated 28 October 2026 (423 pages).

### Added
- Postman v2.1 collection: **225 requests in 22 folders** covering every endpoint in the guide.
- Automatic authentication: Auth 2.0 login, token caching, refresh-token renewal and a fallback to full login.
- Template environment covering the M1, M2, M3, M4 and M6 instances.
- Endpoint index (`postman/ENDPOINTS.md`) with guide page references.
- One-command rebuild from a guide PDF (`build.sh`).
- CI validation: Postman schema, structural checks and content-safety checks.

### Coverage compared with the previous guide revision (v10.91, updated 30 September 2024)
- **New:** Get Inactive Device Export Status; Download Inactive Device One-Time Backup.
- **New:** Android Device Enrollment for QR Code Generation.
- **New V2 device actions:** Enable, Disable and Force app feedback; Set Device Name; Buzz Device; Enable Debug Mode; Collect Logs; Remove Profile; Send Message; Zebra custom XML.
- **New group actions:** Kiosk Enter, Kiosk Exit, Zebra XML commands, Custom Commands.
- **Changed:** Device Advanced Search moved from `/device-mgmt-apis/...` to `/device-apis/api/customer/{billingId}/1.0/devices/search`.
