# badradio.com

Flat HTML/CSS/JS brand home for **badradio**. The player stays at [badradio.rocks](https://badradio.rocks). The direct MP3 mount stays at [stream.badradio.rocks](https://stream.badradio.rocks).

## Content is git

This repo is the only source of truth. There is no CMS and no WordPress admin.

1. Edit HTML, CSS, JS, and assets in git (`public/`, plus originals in `assets/`).
2. Push, then publish the same `public/` tree with `npx wrangler deploy -c wrangler.worker.jsonc`. That updates the Worker named `badradio-com` only.
3. `https://badradio.com` serves that Worker. `www` GET and HEAD return 301 to the apex.

There is no CMS and no WordPress admin in this repo. See [Retire WordPress](#retire-wordpress) before cancelling Hostinger.

## Pages project

| Setting | Value |
| --- | --- |
| Project | `badradio-com` |
| Production branch | `main` |
| Build command | none — Pages serves the committed `public/` tree |
| Functions | `functions/api/contact.js` (Pages picks this up next to `public/`) |
| Custom domains | `badradio.com` and `www` are on the Worker `badradio-com`, not Pages |

`npm run build` is optional and local. It restamps shared layout from `scripts/render_site.py` into `public/`. If you run it, commit the files it writes. Do not set that script as the Pages build command; a build step would overwrite HTML edited in git.

Pages config: `wrangler.jsonc` (`pages_build_output_dir` is `./public`).

Cloudflare’s git connector is GitHub or GitLab. This token cannot create Pages projects (`GET /accounts/…/pages/projects` returns 403). The live host is the Worker in `wrangler.worker.jsonc`. A push does not rebuild the live site by itself. Deploy with:

```bash
npx wrangler deploy -c wrangler.worker.jsonc
```

That command must keep `"name": "badradio-com"`. Do not deploy over the existing Worker named `badradio` (player / stream). Do not change `badradio.rocks`, `stream.badradio.rocks`, or `stream-aac.badradio.rocks`.

The same tree is also at [https://badradio-com.mweiss.workers.dev](https://badradio-com.mweiss.workers.dev). Open Graph and canonical URLs are `https://badradio.com`.

## Local preview

```bash
npm install
npm test
npm run dev
```

Open http://127.0.0.1:38471

`npm run dev:pages` runs the same `public/` tree through the Pages local runtime.

Originals scraped from the live site and the brand clip live in `assets/originals/`:

- `badradio_logo.png` — wide wordmark
- `badradio_logo_02.png` — station badge
- `coffee-shop-still.jpg` — still used for the home Open Graph photo

Theme-demo photos in the old media library (stock broadcasters, news cards, featured-program tiles) were not reused.

Home puts the lowercase wordmark on its own row, then a 16:9 YouTube player for the coffee-shop clip (take 2, `https://youtu.be/lbL0Huwd-r0`) plus a Watch on YouTube link. The player does not cover the name. The still is not the on-page player. Rerun `scripts/make_assets.py` only if the home Open Graph photo should change, and commit the result.

Site copy uses lowercase **badradio**. The show name stays **Live at Five**.

## Marks

Do not draw a new logo. Do not use `outpost_trawler_v4` for profiles.

The canonical Live365 and X profile mark is the ship-and-Jupiter square, the 1350 file:

`assets/originals/ship-jupiter-live365-logo-1350.png`

That is the same file as `playbills/live365-logo/ship-jupiter-live365-logo-1350.png` on the shared box. Other files in that folder are variants. This 1350 square is the one for Live365, X, Patreon, LinkedIn, TikTok, Facebook, and Instagram.

The site uses a smaller copy of that same square in the header, footer, favicon, and Open Graph cards: `public/assets/live365-logo.png`. The lettering inside the square is part of the artwork. Everywhere else, write badradio in lowercase.

## Recent Live at Five

v1 is a static list: date plus the bands in air order. No Live365 API.

Source for a night is `laf-YYYY-MM-DD-air-order.md` and/or `laf-YYYY-MM-DD-thank-you.txt`. Skip station IDs and ad breaks. September 24–26 are already in the file.

Nights live in `public/live-at-five/nights.json`. Newest first. Keep roughly the last 3–7.

```json
{
  "date": "2026-09-27",
  "label": "Sunday, September 27, 2026",
  "artists": ["Artist One", "Artist Two"]
}
```

`artists` is the band list in air order. `tracks` is optional and can be omitted. Add `"note"` when the thank-you wrap is all you have.

Then run `python3 scripts/render_site.py`, commit the JSON and the regenerated `public/live-at-five/index.html`, and push.

## What’s on the site

| Path | Role |
| --- | --- |
| `/` | Brand line, live player widget, Listen anywhere, Listen → rocks, Direct stream, Support → Patreon, Live at Five, socials |
| `/about` | Freeform / AI-era station, how to listen (player, MP3, AAC, Poweramp, VLC, Alexa) |
| `/live-at-five` | Daily 5–7pm America/Chicago, Live Concerts only, two hours, no chatter |
| `/support` | Why support; Listener $5 / Desk $10 / Outpost $25; Become a patron → Patreon |
| `/contact` | Name, email, message, optional subject → `info@badradio.com` |
| `/terms` | Terms of Service v3, effective November 22, 2026. DMCA is `/terms/#dmca` |
| `/privacy` | Privacy Policy v2, effective November 22, 2026 |

Every page’s footer links the triangle: player, direct stream, Patreon (`https://www.patreon.com/cw/badradiorocks`). Header Listen goes to the player. Home and Support also link Patreon directly. No cookie wall. No login to listen.

Open Graph images: `/og/home.jpg`, `/og/live-at-five.jpg`, `/og/support.jpg`.

## Contact mail

`POST /api/contact` checks the fields, refuses a cross-origin post, and drops a filled honeypot (`company`).

Delivery, first match:

1. Secret `RESEND_API_KEY` — HTTPS to Resend. `from` is `outpost@badradio.com`, `reply_to` is the visitor, `to` is `info@badradio.com`.
2. Secret `CONTACT_WEBHOOK_URL` — JSON POST of the note.
3. Binding `EMAIL` — Cloudflare Email Service `send()` (`replyTo` = visitor).
4. Otherwise `503` with `code: "mail_not_configured"`. The page then opens a `mailto:info@badradio.com` with the note filled in. A normal form submit without JavaScript gets the same explanation as HTML.

**The current preview is on step 4.** `badradio.com` mail already uses Zoho (`mx.zoho.com`, `mx2`, `mx3`). Do not turn on Cloudflare Email Routing — that would replace those MX records and break existing mailboxes.

### Mark: connect the inbox

Secrets belong on the Pages project, not in git. After the project exists:

```bash
npx wrangler pages secret put RESEND_API_KEY --project-name badradio-com
```

Until Pages exists, put the same secret on the live Worker instead:

```bash
npx wrangler secret put RESEND_API_KEY -c wrangler.worker.jsonc
```

The next deploy of `badradio-com` picks it up. Same for `CONTACT_WEBHOOK_URL` if you use a webhook instead of Resend.

**A. Resend (or any webhook) — no MX change**

1. Verify a sender on `badradio.com` at the provider (their DNS records only; leave Zoho MX in place).
2. Put the API key or webhook URL on the Pages project, as above.
3. Push. Pages rebuilds.

`CONTACT_WEBHOOK_URL` can point at AgentMail, Zapier, or anything that accepts the JSON body and delivers to `info@badradio.com`. Mark’s alias plan already includes `badradio@agentmail.to` on the info/support targets — that is inbound routing, separate from this form’s outbound send.

**B. Cloudflare Email Sending — not Email Routing**

1. Onboard **Email Sending** only. That adds records on `cf-bounce.badradio.com` (and DKIM). Do not onboard Email Routing.
2. Confirm the root MX records are still Zoho before and after.
3. Add this to `wrangler.jsonc`, commit, and push:

```jsonc
"send_email": [
  {
    "name": "EMAIL",
    "destination_address": "info@badradio.com",
    "allowed_sender_addresses": ["outpost@badradio.com"]
  }
]
```

`GET /api/contact` reports `"delivery": "ready"` once a path is configured, and `"not_configured"` until then.

## Production host

`badradio.com` and `www.badradio.com` are custom domains on the Worker `badradio-com`. Cloudflare created the hostname records. TTL on those answers is 300 seconds. MX stays Zoho (`mx.zoho.com`, `mx2.zoho.com`, `mx3.zoho.com`). Do not turn on Cloudflare Email Routing.

`www` GET and HEAD return 301 to `https://badradio.com`. The Worker runs before static assets so that redirect is applied. The player Worker `badradio` and the rocks / stream hostnames were not changed.

The workers.dev URL is a second copy of the same assets. It is not a separate site.

## Retire WordPress

This environment has no Hostinger login, so the WordPress plan was not cancelled. After `https://badradio.com` has been the flat site long enough to trust, Mark can retire it:

1. In Hostinger hPanel, download a full backup (files + database) if any old post should be kept. This repo did not migrate the CMS.
2. Confirm Cloudflare nameservers are still `jule.ns.cloudflare.com` and `ruben.ns.cloudflare.com`, and that MX is still Zoho.
3. Cancel or suspend the WordPress hosting plan. Leave the domain registration alone if the domain is registered at Hostinger.
4. Do not delete the Cloudflare zone, and do not change `badradio.rocks` or the stream hosts.
5. Update bios and link-in-bio that still expect old WordPress URLs.
6. Off this repo, when convenient: Patreon about/links should mention badradio.com and badradio.rocks. The rocks footer should link back to .com and Patreon.

Terms of Service v3 and Privacy Policy v2 are the published text on `/terms` and `/privacy`. Neither page is a substitute for counsel.
