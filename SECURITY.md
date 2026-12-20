# Security Policy

## Protect Your Credentials

This collection talks to live MaaS360 tenants, which can lock, wipe and remove devices. Please:

- **Never post** tokens, passwords, app access keys, billing IDs, device IDs, usernames or API responses in issues, pull requests or discussions. Redact them first.
- **Never commit** a filled-in Postman environment. Exported environments are git-ignored by default. Keep it that way.
- **Use a dedicated, read-only local admin** for exploring the API. Give it write roles only when you need them, and ask IBM Support to convert it to a Script Only account so it doesn't expire.
- **Follow your organization's process.** If this is for work, coordinate with your change management and security coordination processes before connecting to a production tenant.
- If you've accidentally exposed an app access key or admin password, **rotate it immediately** in the MaaS360 portal (Setup → Web Services API → Manage Access Keys, and the admin's password).

## Reporting a Vulnerability

If you find a security problem in this project, such as a script that could leak a token, or a check that lets credentials or IBM content slip into the repo, **report it privately** using GitHub's [private vulnerability reporting](https://github.com/allebone/maas360-api-reference/security/advisories/new). Please don't open a public issue.

You can expect an acknowledgement within a few days.

Vulnerabilities in **MaaS360 itself** should go to IBM through [IBM PSIRT](https://www.ibm.com/trust/security-psirt), not to this project.
