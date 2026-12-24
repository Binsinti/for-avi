# Vercel deployment copy

This copy removes the personal contact links from the full local website. It
retains the page text and photos. Review the content before deploying; the
deployment may be publicly accessible.

The XMAS section and its separate passcode-gated gift page are included.
Optional gift photos can be added as `public/photos/1.jpg` through
`public/photos/8.jpg`; otherwise the gift page shows placeholders. The
page can be previewed at `/gift?preview=1&skip=1`. The passcode check runs in
browser JavaScript and is not secure access control.

For detailed Gmail App Password setup, local testing, Vercel environment
variables, deployment, and troubleshooting, see the [project README](../README.md).

Quick deployment checklist:

1. Create a Google App Password for the account that sends notifications.
   Never use or share the account's normal password.
2. In Vercel project **Settings → Environment Variables**, set
   `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_FROM`,
   and `EMAIL_TO`. Select Production (and Preview if needed). Keep the SMTP
   password out of the repository.
3. From this folder, run `vercel login`, then `vercel` for a preview.
4. Test one response. After checking the preview, run `vercel --prod`.
5. Redeploy after changing any environment variable.

Vercel detects the Flask app in `app.py`. Static assets are in `public/`.
