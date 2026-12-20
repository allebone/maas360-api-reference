# Getting Started: From Zero to Your First MaaS360 API Call

This walkthrough takes about 10 minutes. By the end you'll have the collection in Postman, signed in to your MaaS360 account, and run a safe, read-only device search.

**What you'll do**

1. [Gather your MaaS360 details](#step-1-gather-your-maas360-details)
2. [Install Postman](#step-2-install-postman)
3. [Download the collection](#step-3-download-the-collection)
4. [Import it into Postman](#step-4-import-into-postman)
5. [Set up your environment](#step-5-set-up-your-environment)
6. [Sign in (test call #1)](#step-6-sign-in-test-call-1)
7. [Search your devices (test call #2)](#step-7-search-your-devices-test-call-2)

If something goes wrong, see [Troubleshooting](#troubleshooting).

---

## Step 1: Gather Your MaaS360 Details

You need eight values. Collect them before opening Postman.

| What | Where to find it | Example |
|---|---|---|
| **Instance URL** | Look at the address bar when you're signed in to the MaaS360 portal. The host tells you your instance: `m3.maas360.com` → M3, and so on. `portal.fiberlink.com` → M1. | `https://services.m3.maas360.com` |
| **Billing ID** | Your MaaS360 account number. It's shown in the portal; IBM Support can confirm it. | `30012345` |
| **Admin username** | A **local** MaaS360 administrator, not an SSO or directory account. | `api-reader` |
| **Admin password** | That admin's password. | |
| **App ID** | Provided when IBM provisions web-services access for your account. | `com.example.api` |
| **App version** | Provided with the App ID. | `1.0` |
| **Platform ID** | Always `3`. | `3` |
| **App access key** | Portal: **Setup → Web Services API → Manage Access Keys**. Generate a key of type *MaaS360 Web Services*. | `a1b2c3…` |

Use these instance URLs. Note there's **no trailing slash**:

| Instance | `baseUrl` |
|---|---|
| M1 | `https://services.fiberlink.com` |
| M2 | `https://services.m2.maas360.com` |
| M3 | `https://services.m3.maas360.com` |
| M4 | `https://services.m4.maas360.com` |
| M6 | `https://services.m6.maas360.com` |

> **Tip: create a dedicated API admin.** Make a local admin with a **read-only** role just for the API, so your first experiments can't change anything. (Read-only admins get `401` on create and edit calls; that's expected.)

> **Keep it from expiring.** Open a ticket with IBM Support and ask them to convert your API admin to a **Script Only** account, so it doesn't expire in the middle of an automation.

> **Doing this at work?** Coordinate with your change management and security coordination processes before you connect the collection to a production tenant.

> **No "Web Services API" menu, or no App ID?** Web-services access has to be enabled for your account. Ask IBM Support to provision it.

---

## Step 2: Install Postman

Download the desktop app from [postman.com/downloads](https://www.postman.com/downloads/) and sign in or create a free account. The web version works too, but the desktop app is simpler.

---

## Step 3: Download the Collection

You need two files from the [`postman/`](../postman/) folder of this repo:

- `MaaS360-WebServices-v10.91_2026-10-28.postman_collection.json`: the requests
- `MaaS360-Template.postman_environment.json`: the settings template

The easiest way to get them is the repo's **[Releases page](https://github.com/allebone/maas360-api-reference/releases/latest)**: download both `.json` files from the latest release. Alternatively, use the green **Code** button → **Download ZIP**, unzip it, and open the `postman` folder.

---

## Step 4: Import into Postman

1. In Postman, click the **import icon** at the top of the left sidebar, next to **+**. Its tooltip says *Use resources or import*. In the desktop app you can also press **Ctrl+O** / **⌘O**.
2. On the **Import** tab, drag **both** JSON files into the dialog, or click **files** to pick them.

![Postman's Import dialog](images/01-import.png)

When the import finishes you should see:
- A collection called **IBM MaaS360 Web Services API — v10.91 (28 October 2026)** under **Collections**, with 22 folders.
- An environment called **MaaS360 – Template** under **Environments**.

![The collection's 22 folders in the Postman sidebar](images/02-after-import.png)

---

## Step 5: Set Up Your Environment

1. In the sidebar, expand **Environments**.
2. Right-click **MaaS360 – Template** → **Duplicate**. Double-click the copy's name and rename it, for example **MaaS360 – Production**. Keeping the template blank makes it easy to add more tenants later.
3. In your copy, type your values into the **Value** column:

   | Variable | Your value from Step 1 |
   |---|---|
   | `baseUrl` | Instance URL |
   | `billingId` | Billing ID |
   | `adminUsername` | Admin username |
   | `adminPassword` | Admin password |
   | `appId` | App ID |
   | `appVersion` | App version |
   | `platformId` | `3` (already filled in) |
   | `appAccessKey` | App access key |

   Leave everything else alone. `authToken`, `refreshToken` and `authTokenExpiresAt` fill themselves in.

   ![The environment filled in with example values](images/03-environment.png)

4. Press **Ctrl+S** (Windows) or **⌘S** (Mac) to save.
5. **Select the environment.** Use the dropdown at the **top right** of Postman, which shows *No Environment* until you pick one. Choose **MaaS360 – Production**.

   ![Choosing the environment from the top-right dropdown](images/04-select-env.png)

> **Keep credentials private.** In the environment editor, a **lock icon** marks a secret (masked on screen: `adminPassword`, `appAccessKey` and the tokens). A **cloud icon** means the value is **shared** with everyone in the workspace. Values you type yourself stay on your computer, with no cloud icon. If a credential ever shows a cloud icon, open its menu and choose **Unshare**. *(Older Postman versions show separate Initial value and Current value columns instead. Put your values in **Current value**.)*

---

## Step 6: Sign In (Test Call #1)

This step checks your credentials on their own, so any problem shows up clearly.

1. Open **Collections → 01 · Authentication → Authenticate (Auth 2.0) — get auth + refresh token**. The **Body** tab shows how your environment variables are used. You don't need to change anything.

   ![The Authenticate request, with environment variables in the body](images/05-auth-request.png)

2. Click **Send**.
3. Check the result:
   - The response panel shows `200 OK` and XML containing `<authToken>…</authToken>` and `<errorCode>0</errorCode>`.
   - The **Test Results** tab shows **3/3 passed**.

Your token is now stored, and every other request in the collection will use it automatically. From here on you never need to sign in by hand: the collection renews the token before it expires.

If you don't get `200` with `errorCode` `0`, go to [Troubleshooting](#troubleshooting).

---

## Step 7: Search Your Devices (Test Call #2)

A safe, read-only call that shows real data:

1. Open **02 · Device → Basic Search (v2)**.
2. Optional: on the **Params** tab, tick `pageSize` and set it to `25`.

   ![Basic Search (v2) with pageSize set to 25](images/06-basic-search.png)

3. Click **Send**.

You should get `200 OK` and JSON listing your devices, each with fields such as `maas360DeviceID`, `deviceName`, `username`, `platformName` and `lastReported`.

**You're set up.** Every other request works the same way: open it, check the **Params** or **Body** tab, and send.

---

## Next Steps

- **Set default IDs.** Copy a `maas360DeviceID` from the search into the `deviceId` environment variable. All the device requests pick it up automatically. `userIdentifier` and `groupId` work the same way.
- **Read before you run.** Each request's **Docs** tab shows its path, parameters, required admin rights and the IBM guide page to read.

  ![A request's Docs tab](images/07-docs.png)

- **Respect the ⚠️.** Requests marked ⚠️ wipe, delete, remove, hide, expire or deactivate things. Double-check `deviceId` before sending one.
- **Watch the Console.** Open **Console** (bottom-left of Postman) to see sign-in messages and how much of your daily API limit is left after each call.

---

## Troubleshooting

| What you see | What it means | Fix |
|---|---|---|
| **Could not get response** or **ENOTFOUND** | Postman can't reach the server. | Check `baseUrl`: it needs `https://`, no trailing slash, and the right instance. |
| `404 Not Found` | Wrong instance, or a typo in `baseUrl`. | Compare `baseUrl` with the table in Step 1. |
| `200 OK`, but `errorCode` isn't `0` | MaaS360 rejected the sign-in details. | Re-check username, password, App ID, App version, access key and Billing ID. Make sure the admin is a **local** account. |
| `401`, `errorCode` `1007` | The token expired. | Just send again; the collection signs in again by itself. |
| `401`, `errorCode` `1008` | MaaS360 doesn't recognise the account. | Check `billingId` and `baseUrl` (wrong instance). |
| `401` on a create, edit or action call only | The admin's role is read-only. | Use an admin with the right role for that call. Each request's documentation lists the rights it needs. |
| Every request returns `401`, and the Console says *"auto-auth skipped; set these variables: …"* | Some environment values are empty, or no environment is selected. | Fill in the variables it lists, save, and check the top-right dropdown shows your environment. |
| `429 Too Many Requests` | You've hit the daily API limit. | Wait until the limit resets. The Console shows when. |
| Values "disappear" | The environment wasn't saved. | Save with Ctrl+S / ⌘S. In older Postman versions, make sure you typed into **Current value**. |
| A credential shows a cloud icon | That value is shared with everyone in the workspace. | Open the icon's menu and choose **Unshare**. |

Still stuck? Open an issue on this repo with the request name, your instance (M1–M6) and the response. **Remove** billing IDs, tokens, device IDs and any user data first.
