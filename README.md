# for you.txt

A Flask website with a follow-up question form and email notifications.

## What happens when she answers

1. The ANSWER tab shows four optional text questions first.
2. After continuing, the final prompt asks, “Will you be my mockingjay?”
3. Choosing **Yes**, **Maybe**, or **Not now** emails that choice together
   with any answers provided.
4. The choice buttons lock after a choice and become available again after a
   page refresh.
5. The **XMAS** tab has a countdown, a lit pixel tree, and a gift that opens
   the separate, passcode-gated gift page on December 25.

The page explains that responses will be emailed. The app does not save
responses in a database or log their contents. Email delivery is not active
until valid SMTP settings are configured.

The gift page plays one YouTube video: set `youtubeUrl` in the `CONFIG` object
in `templates/gift.html` (empty shows a placeholder; the video must be Public or
Unlisted with embedding allowed). Its last page is a present that opens to
reveal `presentText`. Its songs are in the
`songs` array at the top of `CONFIG`; each has a Spotify song link and opens
Spotify's own player when tapped. Preview it before
Christmas at `/gift?preview=1&skip=1`. The gift passcode is checked in browser
JavaScript, so it is not secure access control and can be found by someone
inspecting the page source.

## Run the full local site on Windows

Open PowerShell in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open <http://127.0.0.1:5000>. To open it from a phone on the same Wi-Fi, use
`http://<computer-ip>:5000`. Keep the computer and server running. Press
`Ctrl+C` in the server's PowerShell window to stop it.

## Configure Gmail SMTP for local testing

Use an account that is allowed to send email through Gmail SMTP. You can use
the same account for the sender and inbox, or use a separate sender account.
The app password is a credential: do not paste it into chat, commit it, or put
it in a source file.

### 1. Create a Google App Password

1. Sign in to the Google account that will send the notifications.
2. In Google Account settings, open **Security** and enable **2-Step
   Verification** if it is not already enabled.
3. Open [Google App Passwords](https://myaccount.google.com/apppasswords).
4. Create an app password for this website and copy it somewhere private. Use
   the generated app password, **not** your normal Google password. If Google
   displays spaces between groups, remove the spaces when entering it.
5. If the App Passwords page is unavailable, the account may be managed by a
   school/work organization, use Advanced Protection, or have a 2-Step
   Verification setup that does not support app passwords. Ask the account
   administrator or use a mail provider that supplies SMTP credentials.

Google notes that App Passwords require 2-Step Verification and recommends
using “Sign in with Google” when an app supports it. This project currently
uses authenticated SMTP.

### 2. Set the SMTP variables in PowerShell

Stop any already-running copy of the site with `Ctrl+C`. In the same PowerShell
window, set these values. Replace the example sender and recipient with the
appropriate email addresses. The App Password is entered through a masked
prompt so it is not part of the command text:

```powershell
$env:SMTP_HOST = "smtp.gmail.com"
$env:SMTP_PORT = "587"
$env:SMTP_USERNAME = "sender-account@gmail.com"
$env:EMAIL_FROM = "sender-account@gmail.com"
$env:EMAIL_TO = "inbox-that-receives-the-responses@gmail.com"
$securePassword = Read-Host "Gmail App Password" -AsSecureString
$pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($securePassword)
try {
    $env:SMTP_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
}
Remove-Variable securePassword, pointer
.\.venv\Scripts\python.exe app.py
```

- `SMTP_USERNAME` is the full Google address used to sign in and send.
- `SMTP_PASSWORD` is that account's App Password, not its normal password.
- `EMAIL_FROM` must be a sender address accepted by that SMTP account. For
  Gmail, start by using the same address as `SMTP_USERNAME`.
- `EMAIL_TO` is the inbox where you want the responses delivered.
- Port `587` uses STARTTLS. Port `465` uses SSL; if using it, set
  `SMTP_PORT` to `465`.

PowerShell environment variables are inherited by programs launched from that
window. They do not automatically carry over to another terminal window or
persist after it closes. Do not type the App Password directly into a command,
the Python source, or a committed file.

### 3. Test the flow

1. Open the local site and choose the ANSWER tab.
2. Fill in any of the four questions (they are optional), then choose
   **Continue to the last question**.
3. Choose **Yes**, **Maybe**, or **Not now** to email your choice and any
   answers you provided.
4. The page should confirm the email was sent. Check the recipient inbox,
   including Spam, for a message from the configured sender.
5. Refresh the page to try again.

The automated tests use a mocked SMTP server and do not send real email. Run
them with:

```powershell
python -m unittest discover -s tests -v
```

### Troubleshooting local email

- **“Email delivery is unavailable right now”**: one or more of the six
  variables is missing, the port is invalid, or the sender/recipient address
  is malformed. Set the variables in the same window that starts Flask.
- **“Your response could not be emailed right now”**: check the server
  terminal for the SMTP exception type. For Gmail, confirm the username is
  correct, use an App Password, and pair port `587` with STARTTLS (or `465`
  with SSL).
- **The page says sent, but no email arrives**: check Spam, verify `EMAIL_TO`,
  and confirm the sender is allowed by the mail provider.
- If an App Password is exposed accidentally, revoke it in Google Account
  settings and create a replacement.

## Configure email and deploy the contact-free copy to Vercel

The full local site includes personal contact links. The separate
[`vercel-safe/`](./vercel-safe/) copy removes those links and retains the
question form and images. Review the remaining page text and images before
publishing; a public deployment can be opened by anyone with its URL.

### 1. Configure Vercel environment variables

In the Vercel dashboard:

1. Open the project for the `vercel-safe` deployment (create/link it from that
   folder if this is the first deployment).
2. Open **Settings → Environment Variables**.
3. Add each variable below with the same name and value used for local
   testing. Use `smtp.gmail.com`, port `587`, the sender account's full email
   address, its App Password, a permitted sender address, and the receiving
   inbox.
4. Select **Production** for the public deployment. Also select **Preview**
   if you want to test preview deployments.
5. Save the variables. Keep `SMTP_PASSWORD` secret; never add it to
   `vercel.json`, source code, or a commit.

Required variable names:

| Name | Value |
| --- | --- |
| `SMTP_HOST` | `smtp.gmail.com` |
| `   ` | `587` (STARTTLS) or `465` (SSL) |
| `SMTP_USERNAME` | Full address of the sending account |
| `SMTP_PASSWORD` | App Password for the sending account |
| `EMAIL_FROM` | Address allowed to send through that account |
| `EMAIL_TO` | Inbox that receives responses |

### 2. Deploy from the correct folder

Install Node.js if needed. In PowerShell, from the project root:

```powershell
npm install --global vercel
vercel login
Set-Location .\vercel-safe
vercel
```

`vercel` creates a preview deployment. After checking it, run `vercel --prod`
from `vercel-safe` to make the production deployment.

Vercel environment-variable changes do not update deployments that already
exist. After adding or changing variables, redeploy so the new deployment
receives them. Then submit a test response and check the inbox and Vercel
runtime logs.

Google references: [App Passwords](https://support.google.com/accounts/answer/185833)
and [2-Step Verification](https://support.google.com/accounts/answer/185839).
Vercel reference: [Managing Environment Variables](https://vercel.com/docs/environment-variables/managing-environment-variables).
