# MaaS360 Web Services API: Postman Collection

[![Validate Collection](https://github.com/allebone/maas360-api-reference/actions/workflows/validate.yml/badge.svg)](https://github.com/allebone/maas360-api-reference/actions/workflows/validate.yml)
![Endpoints](https://img.shields.io/badge/Endpoints-225-0b7285)
![IBM Guide](https://img.shields.io/badge/IBM%20Guide-v10.91%20·%202026--10--28-1f6feb)
![Postman](https://img.shields.io/badge/Postman-v2.1-ff6c37?logo=postman&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

Every endpoint in IBM MaaS360's Web Services API as a Postman collection, with sign-in handled for you.

IBM documents the MaaS360 API in a 423-page PDF. This repo turns that PDF into a Postman collection of **225 requests in 22 folders**. Parameters are already set up, authentication keeps itself current, and every request points back to the page of the official guide that documents it. The collection is regenerated from each new guide revision.

New to Postman or the MaaS360 API? Start with the [Getting Started guide](docs/GETTING-STARTED.md).

Read more: [Every MaaS360 API Endpoint, Ready To Run In Postman](https://community.ibm.com/community/user/blogs/bryan-allebone/2026/12/20/maas360-postman-collection) on the IBM Community, and how it was built in [Turning A 400-Page API Guide Into A Postman Collection](https://allebone.medium.com/turning-a-400-page-api-guide-into-a-postman-collection-bbc1b7d48b9a) on Medium.

> Unofficial community project, not affiliated with or endorsed by IBM. See [NOTICE](NOTICE.md).

## Features

- **Automatic sign-in.** Enter your credentials once. The collection authenticates with Auth 2.0, caches the token, renews it before the 60-minute expiry and adds the `Authorization` header to every request.
- **Full coverage.** Devices, device actions (V1 and V2), enrollment, groups, apps, users, admins, partner accounts, reporting, audit, alerts, Apple DEP/VPP and Cisco ISE.
- **Parameters ready to send.** Required parameters are switched on; optional ones are listed but switched off. Path IDs default to shared variables (`{{deviceId}}`, `{{groupId}}`, `{{userIdentifier}}`).
- **Guide references.** Each request lists its method and path, the guide page number, its parameters and body fields, and the admin rights it needs.
- **Destructive calls marked.** Wipe, delete, remove, hide, expire and deactivate requests carry a ⚠️ in their name.
- **Rate-limit visibility.** The `X-Rate-Limit-*` headers are logged after each call, and a `401` clears the cached token so the next request signs in again.
- **Kept in step with IBM.** One command rebuilds, validates and versions the collection from a new guide PDF.

## Quick start

The [Getting Started guide](docs/GETTING-STARTED.md) walks through every step with screenshots: finding each credential, importing, setting up the environment, two test calls and troubleshooting. If you already know Postman:

1. **Import** both files from [`postman/`](postman/): the collection and `MaaS360-Template.postman_environment.json`.
2. **Duplicate** the template environment, fill in the **Value** of `baseUrl`, `billingId`, `adminUsername`, `adminPassword`, `appId`, `appVersion`, `platformId` (`3`) and `appAccessKey`, then save and select it.

   Set `baseUrl` to your instance (no trailing slash):

   - **M1:** `https://services.fiberlink.com`
   - **M2:** `https://services.m2.maas360.com`
   - **M3:** `https://services.m3.maas360.com`
   - **M4:** `https://services.m4.maas360.com`
   - **M6:** `https://services.m6.maas360.com`
3. **Send** *01 · Authentication → Authenticate (Auth 2.0)* to check your credentials, then *02 · Device → Basic Search (v2)*.

## How authentication works

```mermaid
sequenceDiagram
    autonumber
    participant P as Postman request
    participant S as Collection pre-request script
    participant M as MaaS360 auth-apis
    P->>S: Send any request
    alt cached token still valid
        S-->>P: Use {{authToken}}
    else token expired, refresh token on hand
        S->>M: POST /auth-apis/auth/2.0/refreshToken/customer/{billingId}
        M-->>S: new authToken (+ refreshToken)
    else no usable token (or refresh failed)
        S->>M: POST /auth-apis/auth/2.0/authenticate/customer/{billingId}
        M-->>S: authToken + refreshToken
    end
    S->>P: Authorization: MaaS token="…"
    P->>P: Call the API, log X-Rate-Limit-*, clear token on 401
```

The token is cached for 55 minutes (MaaS360 issues 60). To handle authentication yourself, set `autoAuth` to `false` and use the requests in *01 · Authentication*.

## What's inside

| Folder | Requests | | Folder | Requests |
|---|--:|---|---|--:|
| 01 · Authentication | 3 | | 12 · Applications | 47 |
| 02 · Device | 24 | | 13 · App Publication Workflow (partners) | 5 |
| 03 · Cloud Extender | 6 | | 14 · User | 13 |
| 04 · Device Actions (V1) | 28 | | 15 · User Actions | 4 |
| 05 · Device Actions (V2) | 25 | | 16 · Administrator | 3 |
| 06 · Device Enrollment | 3 | | 17 · Account | 19 |
| 07 · Groups | 9 | | 18 · Reporting | 3 |
| 08 · Group Actions | 6 | | 19 · Admin Audit | 10 |
| 09 · My WatchList | 2 | | 20 · Alerts | 1 |
| 10 · Policy | 2 | | 21 · Platform-Specific APIs | 6 |
| 11 · Compliance Rules | 1 | | 22 · Cisco ISE Integration | 5 |

The full list of methods, paths and guide pages is in **[postman/ENDPOINTS.md](postman/ENDPOINTS.md)**.

## Good to know

- **XML vs JSON.** Most v1 APIs respond in XML. The v2 search APIs respond in JSON unless you send `Accept: application/xml`. For large responses, add `Accept-Encoding: deflate`.
- **V2 actions share one endpoint.** Each action type (Lock, Wipe, Buzz, Collect Logs…) is its own request with a body ready to send, and `expiryDate` is set automatically to now + 7 days. IBM's samples use three different URL prefixes, so the collection puts the prefix in one variable, `actionApiBasePath` (default `action-apis`). Switch it to `action-mgmt-apis` if your tenant expects that.
- **Placeholders.** Request bodies follow IBM's samples. Replace any `<placeholder>` values before sending.
- **Read-only admins** get `401` on create and edit calls. That's MaaS360 behaviour, not a token problem.
- **Script Only accounts.** Open a ticket with IBM Support to convert your API admin to a Script Only account so it doesn't expire.
- **Doing this at work?** Coordinate with your change management and security coordination processes first.
- **Daily limits** (per account, by default): device-apis, application-apis, user-apis and actions 100k each; auth-apis 250k. Over the limit you get `429`.
- **Cisco ISE Integration** documents the calls that *ISE* makes to the MDM. It's included for completeness.

## Project Status And Expectations

This is a personal side project, shared in case it saves other MaaS360 admins some time. Please set your expectations accordingly:

- **Built from two guide revisions so far.** The current collection comes from guide v10.91 (updated 28 October 2026), checked against the September 2024 revision. It hasn't been through a full new release of IBM's API documentation yet, so the build may need adjusting when IBM changes the guide's layout.
- **Generated, not hand-verified.** Every request is generated from IBM's guide. Many haven't been tested against a live tenant, and the guide itself has inconsistencies. Test against a non-production tenant before relying on a request, especially anything marked ⚠️.
- **Maintained as time allows.** I'll try to rebuild when IBM publishes a new guide, but there's no schedule or guarantee. If the collection falls behind, the build is in this repo: anyone with a copy of the guide can rebuild it with one command (see [CONTRIBUTING](CONTRIBUTING.md)).
- **No support from IBM.** This isn't an IBM product. For problems with MaaS360 itself, contact IBM Support. For problems with this collection, open an issue here.

## Help Make This Official

This collection is a community workaround. I've also asked IBM to provide this natively in an IBM Idea:

**[M360PLAT-I-794 on IBM Ideas](https://ideas.ibm.com/ideas/M360PLAT-I-794)**

If it would help your team, sign in with your IBMid and vote for it. Votes are how IBM decides what to build next.

## Contributing

The most useful thing you can do is **verify requests against a live tenant** and report what works and what doesn't. See [CONTRIBUTING.md](CONTRIBUTING.md). Version history is in [CHANGELOG.md](CHANGELOG.md).

## License

Code: [MIT](LICENSE). The collection describes the interface of IBM's API and cites IBM's documentation; it doesn't reproduce that documentation. See [NOTICE.md](NOTICE.md).
