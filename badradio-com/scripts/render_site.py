#!/usr/bin/env python3
"""Render the flat badradio.com pages into public/."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "public"
# Canonical brand URL. Open Graph uses the same origin now that badradio.com
# serves this site.
ORIGIN = "https://badradio.com"
PUBLIC_ORIGIN = ORIGIN

NAV = [
    ("about", "/about", "About"),
    ("live", "/live-at-five", "Live at Five"),
    ("support", "/support", "Support"),
    ("contact", "/contact", "Contact"),
]

ICONS = {
    "X": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M14.23 10.16 22.1 1.5h-1.86l-6.84 7.55L7.9 1.5H1.5l8.28 11.42L1.5 22.5h1.87l7.24-8L15.7 22.5h6.4l-7.87-12.34Zm-2.56 2.83-.84-1.2-6.67-9.55h2.88l5.39 7.71.84 1.2 7 10.03h-2.88l-5.72-8.19Z"/></svg>',
    "Facebook": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M14.5 8.5V6.4c0-.7.5-1 1.2-1H17.5V3h-2.4C12.6 3 11 4.6 11 7.1v1.4H9v2.6h2V21h3.2v-9.9h2.2l.4-2.6h-2.3Z"/></svg>',
    "Instagram": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M8 3h8a5 5 0 0 1 5 5v8a5 5 0 0 1-5 5H8a5 5 0 0 1-5-5V8a5 5 0 0 1 5-5Zm8 1.8H8A3.2 3.2 0 0 0 4.8 8v8A3.2 3.2 0 0 0 8 19.2h8A3.2 3.2 0 0 0 19.2 16V8A3.2 3.2 0 0 0 16 4.8ZM12 8a4 4 0 1 1 0 8 4 4 0 0 1 0-8Zm0 1.6a2.4 2.4 0 1 0 0 4.8 2.4 2.4 0 0 0 0-4.8ZM17.15 6.4a1 1 0 1 1 0 2 1 1 0 0 1 0-2Z"/></svg>',
    "TikTok": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M14.2 3c.4 2.4 1.8 4.1 4.1 4.4v2.5c-1.4 0-2.7-.4-3.9-1.2v6.6c0 3.4-2.6 5.9-6 5.9S2.4 18.7 2.4 15.3c0-3.3 2.5-5.8 5.7-5.9v2.7c-1.6.1-2.9 1.4-2.9 3.2 0 1.8 1.4 3.2 3.2 3.2s3.1-1.4 3.1-3.2V3h2.7Z"/></svg>',
    "YouTube": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M23 12.2s0-3.2-.4-4.6a2.7 2.7 0 0 0-1.9-1.9C19 5.3 12 5.3 12 5.3s-7 0-8.7.4a2.7 2.7 0 0 0-1.9 1.9C1 9 1 12.2 1 12.2s0 3.2.4 4.6a2.7 2.7 0 0 0 1.9 1.9c1.7.4 8.7.4 8.7.4s7 0 8.7-.4a2.7 2.7 0 0 0 1.9-1.9c.4-1.4.4-4.6.4-4.6ZM9.8 15.6V8.8l6.3 3.4-6.3 3.4Z"/></svg>',
    "LinkedIn": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.4 9H3.1v11.6h3.3V9ZM4.75 3.1a1.95 1.95 0 1 0 .02 3.9 1.95 1.95 0 0 0-.02-3.9ZM20.9 13.3c0-3.5-1.87-5.13-4.36-5.13-2.01 0-2.91 1.1-3.42 1.88h-.05V9H10v11.6h3.25v-5.74c0-1.52.29-2.99 2.17-2.99 1.85 0 1.88 1.73 1.88 3.08v5.65H20.9v-6.7Z"/></svg>',
}

SOCIALS = [
    ("X", "https://x.com/badradio"),
    ("Facebook", "https://www.facebook.com/badradio"),
    ("Instagram", "https://www.instagram.com/mybadradio"),
    ("TikTok", "https://www.tiktok.com/@badradio73"),
    ("YouTube", "https://www.youtube.com/@badradio999"),
    ("LinkedIn", "https://www.linkedin.com/company/badradio-rocks/"),
]

PLAYER = "https://badradio.rocks"
STREAM = "https://stream.badradio.rocks"
STREAM_AAC = "https://stream-aac.badradio.rocks"
PATREON = "https://www.patreon.com/cw/badradiorocks"
CLIP_ID = "lbL0Huwd-r0"
CLIP = f"https://youtu.be/{CLIP_ID}"
CLIP_EMBED = f"https://www.youtube-nocookie.com/embed/{CLIP_ID}"
ALEXA_HELP = "https://help.live365.com/en/support/solutions/articles/43000533137-accessing-live365-on-amazon-alexa"


def social_items(extra_class=""):
    cls = f' class="{extra_class}"' if extra_class else ""
    items = "\n".join(
        f'          <li><a href="{url}" aria-label="{name}" rel="me noopener noreferrer">{ICONS[name]}</a></li>'
        for name, url in SOCIALS
    )
    return f'<ul class="socials{cls}">\n{items}\n        </ul>'


def join_artists(names):
    safe = [html.escape(name) for name in names]
    if len(safe) <= 1:
        return "".join(safe)
    if len(safe) == 2:
        return f"{safe[0]} and {safe[1]}"
    return ", ".join(safe[:-1]) + f", and {safe[-1]}"


def nights_markup():
    path = ROOT / "live-at-five" / "nights.json"
    nights = json.loads(path.read_text(encoding="utf-8"))
    blocks = []
    for night in nights:
        tracks = []
        for track in night.get("tracks") or []:
            tracks.append(
                "<li><span class=\"when\">"
                f"{html.escape(track['time'])}</span> "
                f"{html.escape(track['title'])} "
                f"<span class=\"by\">{html.escape(track['artist'])}</span></li>"
            )
        track_html = ""
        if tracks:
            track_html = (
                "<details><summary>Track list</summary>"
                f"<ol class=\"tracks\">{''.join(tracks)}</ol></details>"
            )
        note = ""
        if night.get("note"):
            note = f"<p class=\"night-note\">{html.escape(night['note'])}</p>"
        blocks.append(
            "<article class=\"night\">"
            f"<h3>{html.escape(night['label'])}</h3>"
            f"<p>{join_artists(night['artists'])}</p>"
            f"{note}{track_html}</article>"
        )
    return "\n        ".join(blocks)


def nav(active):
    items = []
    for key, href, label in NAV:
        current = ' aria-current="page"' if key == active else ""
        items.append(f'<a href="{href}"{current}>{label}</a>')
    return "\n        ".join(items)


def head(title, description, path, og=None):
    canonical = ORIGIN + path
    og_tags = ""
    if og:
        image = f"{PUBLIC_ORIGIN}{og}"
        og_tags = f"""
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{description}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{PUBLIC_ORIGIN}{path}" />
  <meta property="og:site_name" content="badradio" />
  <meta property="og:image" content="{image}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{description}" />
  <meta name="twitter:image" content="{image}" />"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#110e0b" />
  <meta name="color-scheme" content="dark" />
  <title>{title}</title>
  <meta name="description" content="{description}" />
  <link rel="canonical" href="{canonical}" />
  <link rel="icon" href="/favicon.png" type="image/png" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />{og_tags}
  <link rel="stylesheet" href="/css/site.css" />
</head>"""


def header(active):
    return f"""<body>
  <a class="skip" href="#content">Skip to content</a>
  <header class="site-header">
    <div class="bar">
      <a class="lockup" href="/"><img class="mark" src="/assets/live365-logo.png" width="1350" height="1350" alt="" />badradio</a>
      <a class="btn btn-amber btn-small" href="{PLAYER}">Listen</a>
      <nav class="site-nav" aria-label="Pages">
        {nav(active)}
      </nav>
      {social_items()}
    </div>
  </header>
  <main id="content">"""


def footer():
    return f"""  </main>
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div>
        <h2>Station</h2>
        <ul>
          <li><a href="/">Home</a></li>
          <li><a href="/about">About</a></li>
          <li><a href="/live-at-five">Live at Five</a></li>
          <li><a href="/support">Support</a></li>
          <li><a href="/contact">Contact</a></li>
          <li><a href="https://statickings.badradio.com">Static Kings</a></li>
        </ul>
      </div>
      <div>
        <h2>Listen · stream · support</h2>
        <ul>
          <li><a href="{PLAYER}">Player · badradio.rocks</a></li>
          <li><a href="{STREAM}">Direct stream · MP3</a></li>
          <li><a href="{PATREON}">Patreon</a></li>
        </ul>
        <p class="badge-row">
          <img src="/assets/live365-logo.png" width="1350" height="1350" alt="badradio" />
        </p>
      </div>
      <div>
        <h2>Find the outpost</h2>
        {social_items()}
        <ul>
          <li><a href="mailto:info@badradio.com">info@badradio.com</a></li>
          <li><a href="mailto:support@badradio.com">support@badradio.com</a></li>
        </ul>
      </div>
    </div>
    <div class="wrap legal-line">
      <a href="/terms">Terms</a> · <a href="/privacy">Privacy</a>
      · <a href="/terms/#dmca">DMCA / Copyright</a>
      · 18+ · explicit music · no login to listen
    </div>
  </footer>
  <script src="/js/site.js"></script>
</body>
</html>
"""


def page(filename, title, description, path, active, body, og=None):
    html = head(title, description, path, og) + "\n" + header(active) + "\n" + body + "\n" + footer()
    dest = ROOT / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    print("wrote", dest.relative_to(ROOT.parent))


HOME = f"""
    <div class="wrap hero">
      <div class="hero-name">
        <p class="eyebrow">Outpost · underground freeform</p>
        <h1 class="wordmark">badradio</h1>
        <div class="dial" aria-hidden="true"></div>
      </div>
      <div class="hero-rest">
      <div>
        <p class="lede">Underground freeform for the AI era. Deep cuts, full concerts, no corporate playlist.</p>
        <p class="sub">Listen in the player, open the direct stream, or back the outpost if it earns a place in your month.</p>
        <div class="cta-row">
          <a class="btn btn-amber" href="{PLAYER}">Listen live</a>
          <a class="btn btn-ghost" href="{STREAM}">Direct stream</a>
          <a class="btn btn-ghost" href="{PATREON}">Support on Patreon</a>
        </div>
      </div>
      <figure class="clip">
        <div class="video">
          <iframe
            src="{CLIP_EMBED}"
            title="badradio coffee-shop clip"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
            allowfullscreen
            loading="lazy"
            referrerpolicy="strict-origin-when-cross-origin"></iframe>
        </div>
        <figcaption>
          <a href="{CLIP}">Watch on YouTube</a>
        </figcaption>
      </figure>
      </div>
    </div>
    <section class="player-band" aria-label="Live player">
      <div class="wrap">
        <iframe
          class="player-widget"
          src="{PLAYER}/widget"
          title="badradio live player"
          height="580"
          loading="lazy"
          allow="autoplay"
          referrerpolicy="strict-origin-when-cross-origin"></iframe>
        <div class="install">
          <p class="kicker">Listen anywhere</p>
          <h2>Keep badradio on the device</h2>
          <p class="install-lead">Put badradio on the home screen, or keep the player on this page. Installs from the browser. No app store.</p>
          <ul class="install-steps">
            <li>
              <a href="{PLAYER}/#listen-anywhere" target="_blank" rel="noopener noreferrer">
                <h3>iPhone and iPad</h3>
                <p>Open badradio.rocks in Safari. Tap Share, then Add to Home Screen, then Add.</p>
              </a>
            </li>
            <li>
              <a href="{PLAYER}/#listen-anywhere" target="_blank" rel="noopener noreferrer">
                <h3>Android</h3>
                <p>Open badradio.rocks in Chrome. Tap the menu, then Install app or Add to Home screen.</p>
              </a>
            </li>
            <li>
              <a href="{PLAYER}/#listen-anywhere" target="_blank" rel="noopener noreferrer">
                <h3>Desktop</h3>
                <p>Open badradio.rocks in Chrome or Edge. Use the Install icon in the address bar.</p>
              </a>
            </li>
          </ul>
          <p class="install-more"><a href="{PLAYER}/#listen-anywhere" target="_blank" rel="noopener noreferrer">Full install steps</a></p>
        </div>
      </div>
    </section>
    <section class="wrap band">
      <div class="grid-2">
        <article class="card">
          <p class="kicker">Daily block</p>
          <h2>Live at Five <span class="on-air" data-on-air hidden>On air</span></h2>
          <p>Every day, 5–7pm America/Chicago. Two hours of Live Concerts. No chatter in the way.</p>
          <p><a href="/live-at-five">The block</a></p>
        </article>
        <article class="card">
          <p class="kicker">Also on the wire</p>
          <h2>Socials</h2>
          {social_items()}
        </article>
      </div>
    </section>
    <script type="application/ld+json">
    {{
      "@context": "https://schema.org",
      "@type": "RadioStation",
      "name": "badradio",
      "url": "{ORIGIN}/",
      "email": "info@badradio.com",
      "sameAs": [
        "https://x.com/badradio",
        "https://www.facebook.com/badradio",
        "https://www.instagram.com/mybadradio",
        "https://www.tiktok.com/@badradio73",
        "https://www.youtube.com/@badradio999",
        "https://www.linkedin.com/company/badradio-rocks/",
        "{PATREON}",
        "{PLAYER}"
      ]
    }}
    </script>
"""

ABOUT = f"""
    <div class="wrap page-head">
      <p class="eyebrow">The station</p>
      <h1>About</h1>
      <p class="lede">An underground freeform station that kept the weird hours and threw out the corporate playlist.</p>
    </div>
    <article class="wrap prose">
      <p>badradio is freeform radio in the AI era: deep catalog, full albums, specialty nights, and a daily concert block. AI DJs sit in the chair when a human doesn’t. The point is the music, not a format clock.</p>
      <p>You either get it, or you don’t. Listening stays open. No account, no cookie wall, no member gate between you and the stream.</p>
      <h2>How to listen</h2>
      <p>On the web, use the player at <a href="{PLAYER}">badradio.rocks</a>.</p>
      <p>Direct mounts for apps, the car, and the desktop:</p>
      <ul>
        <li>MP3 — <a href="{STREAM}">stream.badradio.rocks</a></li>
        <li>AAC — <a href="{STREAM_AAC}">stream-aac.badradio.rocks</a></li>
      </ul>
      <h3>Poweramp</h3>
      <p>Android only. Streams → Add URL → paste the MP3 or AAC address.</p>
      <h3>VLC</h3>
      <p>Desktop: Media → Open Network Stream. On iOS or Mac, VLC or any player that accepts a stream URL works the same way.</p>
      <h3>Alexa</h3>
      <p>Live365 is pronounced “Live three sixty-five.” Enable the skill once — “Alexa, enable Live three sixty-five” — or turn it on under Skills &amp; Games in the Alexa app. Then: “Alexa, play Live 365 badradio rocks.”</p>
      <p><a href="{ALEXA_HELP}">Live365’s Alexa note</a>. A single-station skill may show up later. Until it does, the Live365 skill is the path.</p>
      <h2>Socials</h2>
      {social_items()}
      <p>Support the station on <a href="{PATREON}">Patreon</a>. Station mail is <a href="mailto:info@badradio.com">info@badradio.com</a>. Patron questions that aren’t a pledge go to <a href="mailto:support@badradio.com">support@badradio.com</a>.</p>
    </article>
"""

LIVE = f"""
    <div class="wrap page-head">
      <p class="eyebrow">Program</p>
      <h1>Live at Five <span class="on-air" data-on-air hidden>On air</span></h1>
      <p class="lede">Daily, 5–7pm America/Chicago. Live Concerts only. Two hours. No chatter.</p>
      <p class="clock" data-chicago-clock>Chicago time</p>
    </div>
    <article class="wrap prose">
      <p>When the clock hits five in Chicago, the outpost stops talking and plays concerts. Not a countdown. We don't take song requests right now. That may change down the road. Two hours of live recordings, then the regular freeform shift takes the chair back.</p>
      <div class="callout">
        <p>5:00–7:00pm CT · Live Concerts · no DJ talk over the music</p>
      </div>
      <div class="cta-row">
        <a class="btn btn-amber" href="{PLAYER}">Listen live</a>
        <a class="btn btn-ghost" href="{STREAM}">Direct stream</a>
      </div>
      <p>The player is <a href="{PLAYER}">badradio.rocks</a>. The raw MP3 mount is <a href="{STREAM}">stream.badradio.rocks</a>. If you want the station to keep the block, <a href="{PATREON}">Patreon</a> is the door.</p>
      <h2>Recent Live at Five</h2>
      <p>The last few nights, artists in air order. Station IDs and ad breaks are left off. Add a night in <code>public/live-at-five/nights.json</code>.</p>
      <div class="nights">
        {nights_markup()}
      </div>
    </article>
"""

SUPPORT = f"""
    <div class="wrap page-head">
      <p class="eyebrow">Keep the outpost up</p>
      <h1>Support</h1>
      <p class="lede">Listener-first underground freeform. No corporate playlist. The stream stays free.</p>
    </div>
    <article class="wrap prose">
      <p>Patreon is the subscription engine. This page is the story, so you can see the tiers before you leave the site. Nothing here blocks Play.</p>
      <h2>Where the money goes</h2>
      <div class="money">
        <div class="card">
          <h3>On the air</h3>
          <p>Live365, royalties, and the hosting that keeps the mount up.</p>
        </div>
        <div class="card">
          <h3>The work around it</h3>
          <p>Creatives — Gene’s playbills — and the AI DJ / chat experiments when they land.</p>
        </div>
      </div>
      <h2>Tiers</h2>
      <div class="tiers">
        <article class="tier">
          <h3>Listener</h3>
          <p class="price">$5 / month</p>
          <p>Thanks, and an occasional social shout.</p>
        </article>
        <article class="tier">
          <h3>Desk</h3>
          <p class="price">$10 / month</p>
          <p>Early specialty-night notes, and your name on a supporters list.</p>
        </article>
        <article class="tier tier-outpost">
          <h3>Outpost</h3>
          <p class="price">$25 / month</p>
          <p>Everything in Desk, plus a playbill PDF pack and a vote on a specialty Event.</p>
        </article>
      </div>
      <div class="cta-row">
        <a class="btn btn-amber" href="{PATREON}">Become a patron</a>
        <a class="btn btn-ghost" href="{PLAYER}">Listen live</a>
      </div>
      <p>Pledges happen on Patreon. Station mail that isn’t a pledge: <a href="mailto:support@badradio.com">support@badradio.com</a>.</p>
      <h2>Not ready to pay</h2>
      <p>Follow the station and pass it on.</p>
      {social_items()}
    </article>
"""

CONTACT = f"""
    <div class="wrap page-head">
      <p class="eyebrow">Write the station</p>
      <h1>Contact</h1>
      <p class="lede">Notes go to <a href="mailto:info@badradio.com">info@badradio.com</a>. Patron mail that isn’t a pledge is <a href="mailto:support@badradio.com">support@badradio.com</a>.</p>
    </div>
    <div class="wrap prose">
      <form id="contact-form" class="form" method="post" action="/api/contact">
        <label>Name
          <input name="name" type="text" autocomplete="name" required maxlength="80" />
        </label>
        <label>Email
          <input name="email" type="email" autocomplete="email" required maxlength="120" />
        </label>
        <label>Subject <span>(optional)</span>
          <input name="subject" type="text" maxlength="120" />
        </label>
        <label>Message
          <textarea name="message" required maxlength="4000"></textarea>
        </label>
        <label class="hp">Company
          <input name="company" type="text" tabindex="-1" autocomplete="off" />
        </label>
        <div>
          <button class="btn btn-amber" type="submit">Send</button>
        </div>
        <p id="form-status" class="form-status" role="status"></p>
      </form>
      <p>Or write directly: <a href="mailto:info@badradio.com">info@badradio.com</a>.</p>
      <p>Listening doesn’t need this form. <a href="{PLAYER}">Open the player</a> or the <a href="{STREAM}">direct stream</a>.</p>
    </div>
"""

def render_inline(text):
    import re

    safe = html.escape(text)

    def bold(match):
        return f"<strong>{match.group(1)}</strong>"

    safe = re.sub(r"\*\*(.+?)\*\*", bold, safe)
    safe = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", safe)

    def linked(match):
        value = match.group(1)
        trail = ""
        while value and value[-1] in ".,;:)":
            trail = value[-1] + trail
            value = value[:-1]
        if "@" in value:
            return f'<a href="mailto:{value}">{value}</a>{trail}'
        return f'<a href="{value}">{value}</a>{trail}'

    safe = re.sub(
        r"(https://[^\s<]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})",
        linked,
        safe,
    )
    return safe


def _list_at(lines, index):
    import re

    line = lines[index]
    indent = len(line) - len(line.lstrip(" "))
    ordered = bool(re.match(r"\s*\d+\. ", line))
    items = []
    while index < len(lines):
        current = lines[index]
        if not current.strip() or current.startswith("#"):
            break
        current_indent = len(current) - len(current.lstrip(" "))
        if current_indent < indent:
            break
        marker = re.match(r"^(\s*)(?:- |\d+\. )(.*)$", current)
        if not marker or current_indent != indent:
            break
        text = marker.group(2).strip()
        index += 1
        children = ""
        if index < len(lines) and lines[index].strip():
            next_indent = len(lines[index]) - len(lines[index].lstrip(" "))
            if next_indent > indent and re.match(r"^\s*(?:- |\d+\. )", lines[index]):
                children, index = _list_at(lines, index)
        body = render_inline(text) + children
        items.append(f"<li>{body}</li>")
    tag = "ol" if ordered else "ul"
    return f"<{tag}>{''.join(items)}</{tag}>", index


def terms_body(markdown):
    import re

    lines = markdown.strip("\n").split("\n")
    title = "Terms of Service"
    blocks = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.startswith("# "):
            title = re.sub(r"\s*\(give this heading id=dmca\)\s*$", "", line[2:]).strip()
            index += 1
            continue
        if line.startswith("## "):
            heading = re.sub(r"\s*\(give this heading id=dmca\)\s*$", "", line[3:]).strip()
            attrs = ' id="dmca"' if heading.startswith("15.") else ""
            blocks.append(f"<h2{attrs}>{render_inline(heading)}</h2>")
            index += 1
            continue
        if re.match(r"^\s*(?:- |\d+\. )", line):
            rendered, index = _list_at(lines, index)
            blocks.append(rendered)
            continue
        paragraph = [line.strip()]
        index += 1
        while index < len(lines) and lines[index].strip() and not lines[index].startswith("#") and not re.match(r"^\s*(?:- |\d+\. )", lines[index]):
            paragraph.append(lines[index].strip())
            index += 1
        blocks.append("<p>" + "<br />\n".join(render_inline(part) for part in paragraph) + "</p>")
    article = "\n      ".join(blocks)
    return f"""
    <div class="wrap page-head">
      <p class="eyebrow">Legal</p>
      <h1 class="doc-title">{html.escape(title)}</h1>
    </div>
    <article class="wrap prose">
      {article}
    </article>
"""


TERMS_MD = """
# badradio Terms of Service (v3)

**Applies to:** badradio.com (information site), badradio.rocks (player/stream site), the badradio player, stream.badradio.rocks, and the TYGER AI DJ chat (together, "badradio").
**Effective:** November 22, 2026
**badradio has been live since September 1, 2026.**
**These terms:** https://badradio.com/terms/
**Privacy Policy:** https://badradio.com/privacy/

**Operated by:** tfishgear LLC (DBA badradio)

## 1. Accepting these terms
By listening, chatting, or using badradio, you agree to these terms and to our Privacy Policy. If you don't agree, please don't use badradio. You must be **18 or older** because the catalog includes explicit music.

## 2. Personal, non-commercial listening
You may listen for your own personal, non-commercial enjoyment, and you're welcome to share links to our sites. Playing badradio in a business or public venue (bar, gym, store, restaurant) is not allowed without our written permission.

## 3. No recording, ripping or rebroadcasting
You may not:
- record, rip, download or capture the stream or any track
- rebroadcast, re-stream, redistribute, resell or publicly perform the stream or any track
- get around any feature that limits copying or use

## 4. No third-party players or services
Listen only through badradio's own player and sites, or through Live365's apps and sites. You may not pipe, embed, frame or relay the stream into any other streaming service, app, player or site without our written permission. That includes using the stream URL in another service.

## 5. TYGER AI DJ chat
- TYGER is an AI. Its answers can be wrong, so don't rely on them for anything important.
- Be decent. The following are not allowed:
  - harassment, hate or threats
  - sexual content involving minors (zero tolerance; we report it)
  - spam
  - attempts to jailbreak, manipulate or break TYGER
  - posting other people's private information
- Don't share your own sensitive information in chat. badradio does not retain user information from TYGER chat. See the Privacy Policy.
- We may filter, remove or limit chat at any time.

## 6. AI-generated content
Some voices, DJ segments, station IDs, images and videos on badradio are made or assisted by AI, and we label that content where we can. AI voices don't represent real people's views unless we say they do.

## 7. Music and metadata
Music is streamed under licenses provided through our broadcast partner Live365 for listeners in the United States, Canada and Mexico. All songs, recordings and artwork belong to their owners. Song and artist information is shown for identification only. Our own content (the badradio name and logos, art, IDs and AI DJ segments) belongs to tfishgear LLC and may not be reused without permission.

Copyright and DMCA concerns: see Section 15 below, or email legal@tfishgear.io.

## 8. Prohibited conduct
- breaking the law or using badradio to do so
- hacking, overloading or disrupting the service
- scraping, crawling or bulk-collecting data
- impersonating badradio, its staff or anyone else
- building a competing service from our content
- reverse engineering the player or chat

## 9. Suspension and bans
We may suspend, restrict or ban anyone who breaks these terms, without notice. That can include blocking IP addresses or devices and removing chat access. We may also report illegal activity. Listeners who violate Live365's terms may also be banned there. We may suspend or terminate access for users who repeatedly infringe copyright.

## 10. Privacy
See our Privacy Policy at https://badradio.com/privacy/. The same policy covers badradio.com, badradio.rocks and related services. These terms are at https://badradio.com/terms/.

## 11. Disclaimers and limits
badradio is free, you don't need an account to listen, and no one is required to use it. It is provided "as is" and "as available." Streams can drop. Live365, Cloudflare, Patreon and other third parties run parts of the service. To the fullest extent the law allows, tfishgear LLC makes no warranties and assumes no liability for any loss or damage arising from your use of badradio. We also don't agree to indemnify anyone.

## 12. Changes
We may update these terms at any time and will post the new date here. Continuing to use badradio after a change means you accept it. If we start selling products, we may add a separate sales terms and privacy policy or amend these terms.

## 13. Governing law
Wyoming law applies, and disputes go to the state or federal courts located in Wyoming. These terms do not include arbitration.

## 14. Contact
tfishgear LLC (DBA badradio)
109 E. 17th St., Suite #5704
Cheyenne, WY 82001
Email: legal@tfishgear.io

Legal process may be served on tfishgear LLC's registered agent in Wyoming.

## 15. Copyright and DMCA notices  (give this heading id=dmca)
tfishgear LLC respects the intellectual property rights of others. Music on badradio is streamed under licenses provided through our broadcast partner Live365. If you believe material available on badradio.com, badradio.rocks or any related service (including listener chat) infringes your copyright, send a written notice to our designated agent:

Legal, tfishgear LLC (DBA badradio)
109 E. 17th St., Suite #5704
Cheyenne, WY 82001
Phone: +1 (307) 773-0826
Fax: +1 (307) 773-0825
Email: legal@tfishgear.io

This designated agent is registered with the U.S. Copyright Office Designated Agent Directory, registration number DMCA-1087141.

Your notice must include:
1. Your physical or electronic signature, as the owner or a person authorized to act for the owner;
2. Identification of the copyrighted work you claim is infringed (or a representative list if several works are involved);
3. Identification of the material you claim is infringing and enough information for us to locate it (such as a URL or timestamp);
4. Your name, address, telephone number and email address;
5. A statement that you have a good-faith belief that the use is not authorized by the copyright owner, its agent or the law; and
6. A statement that the information in your notice is accurate and, under penalty of perjury, that you are authorized to act on behalf of the owner.

We will respond promptly by removing or disabling access to material identified in a valid notice. If your material was removed and you believe it was a mistake or misidentification, you may send a counter-notice to the same agent, including your contact information, identification of the removed material and its former location, a statement under penalty of perjury that you have a good-faith belief it was removed by mistake or misidentification, your consent to the jurisdiction of the federal district court for your address (or, if outside the U.S., any judicial district where tfishgear LLC may be found), and your agreement to accept service of process from the person who filed the original notice. Under 17 U.S.C. section 512(g), we may restore the material in 10 to 14 business days unless the complaining party notifies us that it has filed a court action.
"""

TERMS = terms_body(TERMS_MD)

PRIVACY_MD = """
# badradio Privacy Policy (v2)

**Site / service:** badradio.com (information site), badradio.rocks (player/stream site), and related badradio streams and services
**Effective:** November 22, 2026
**badradio has been live since September 1, 2026.**
**Operated by:** tfishgear LLC (DBA badradio)

## The short version

**We're not logging you in to listen.** Public listening is meant to stay light. **We keep only what you choose to send us, like an Outpost signup.** If you become a **Patreon supporter**, that path may use credentials and Patreon's systems; their privacy policy applies there too.

## 1. Who we are

badradio.com, badradio.rocks and the associated audio stream are operated by tfishgear LLC (DBA badradio), currently via Live365 and related infrastructure.

**Contact:**
tfishgear LLC (DBA badradio)
109 E. 17th St., Suite #5704
Cheyenne, WY 82001
Email: legal@tfishgear.io

## 2. What we collect (by default)

**Public listen / browse (no account):**

- We do **not** require a badradio login to listen.
- We don't keep personal information from listening or browsing the sites. We keep only what you choose to send us, like an Outpost signup or a listener note. We don't run a member database of listeners, and we are **not** building listener profiles or selling your listening history.
- Standard technical data may still reach our hosts and partners in the normal way websites and streams work (for example IP address, browser/user-agent, timestamps, pages requested, stream connection metadata). That happens on infrastructure we use (for example Cloudflare, Live365, hosting providers) and is governed by those parties' own policies.
- We use Cloudflare zone analytics and Cloudflare Web Analytics (RUM) for aggregate site traffic (visits, pageviews, paths, countries, browsers). These are operational stats, not a badradio listener database.
- If we deliberately add a new analytics tool, we will list it here before turning it on.

## 3. Patreon supporters

If you support badradio through Patreon and we later gate a **supporter page** (credentialed and paywalled by Patreon subscription):

- Patreon collects and processes payment and membership data under **Patreon's** terms and privacy policy.
- We may receive limited membership status needed to unlock supporter access (for example that you're an active patron).
- That supporter experience is separate from anonymous public listening.

## 4. Outpost / email signup

If you sign up for Outpost transmissions on badradio.rocks, we keep the email address you give us, plus any optional name or social handles you choose to add, for potential social interaction with the station, such as a shout-out if you ask for one. It isn't a marketing list, and we don't sell those addresses. You can unsubscribe any time with the link in our emails (https://badradio.rocks/outpost/unsubscribe) or by emailing legal@tfishgear.io, and we will remove your address.

## 4a. Listener notes

The badradio.rocks listen page has an optional "Send note" form for telling us where you're listening from or sending a dedication. If you send a note, we keep the note you wrote, along with a random session ID and the approximate country and city of the connection, so the DJs can read it and react on air. We don't ask for your name or email in that form. Don't put sensitive personal information in a note.

## 5. TYGER AI DJ chat and voice

- **Text chat with TYGER:** messages you send may be processed in the moment to run the chat and produce a reply. **badradio does not retain user information** from TYGER text chat, including the messages you send. Don't share sensitive personal information in chat.
- **Voice / caller sessions:** we do not record conversation transcripts, and **badradio does not retain user information** from voice sessions.

## 6. Email / contact

If you email us (for example legal@tfishgear.io) or use the contact form on badradio.com, we use your name, email and message to respond. We don't sell those addresses.

## 7. What we don't do

- No badradio account required to listen.
- We keep only what you choose to send us, like an Outpost signup or a listener note.
- No selling personal listener lists.
- No porn business; no collection of data for that purpose.
- No knowingly collecting personal information from children under 18. The service is 18+ only.

## 8. Third parties

Streaming, DNS, hosting, email, analytics and Patreon are third parties with their own policies. Using the stream, the sites or Patreon means those services process data as described in their documents. Current partners include Live365 (stream), Cloudflare (DNS, hosting, analytics) and Patreon (optional support).

## 9. Retention and security

**We keep only what you choose to send us, like an Outpost signup.** That covers an Outpost signup, a listener note, or an email or contact-form message. We don't keep anything from listening, browsing or TYGER chat.

Third-party hosts and partners (including Cloudflare and Live365) may process technical data or keep logs and analytics under their own policies and retention defaults. We don't control those systems. We take reasonable care; no method is perfect.

## 10. Your choices

- Listen without creating a badradio account.
- Use Patreon only if you choose to support.
- Skip signup and note forms if you don't want us to keep anything you send.
- Contact us at legal@tfishgear.io if you have a question about this policy, or to request that we remove an address you gave us.

## 11. Changes and contact

We may update this policy; the effective date at the top will change when we do. Continued use means you accept the posted version.

**Contact:**
tfishgear LLC (DBA badradio)
109 E. 17th St., Suite #5704
Cheyenne, WY 82001
Email: legal@tfishgear.io

Legal process may be served on tfishgear LLC's registered agent in Wyoming.

**Public URLs:** https://badradio.com/privacy/ (this policy) and https://badradio.com/terms/ (Terms of Service).

*Listen free. Support optional. Login only for Patreon-gated supporter stuff.*
"""

PRIVACY = terms_body(PRIVACY_MD).replace(
    "</article>",
    '      <p><a href="/privacy/app">badradio app privacy policy</a></p>\n    </article>',
    1,
)

APP_PRIVACY_MD = """
# badradio app Privacy Policy

**App:** the badradio player for Android and iPhone ("the app")
**Effective:** November 28, 2026
**Operated by:** tfishgear LLC (DBA badradio)

## The short version

The badradio app plays the badradio stream and shows what's playing. That's it. There are no accounts, no sign-up, no in-app advertising, no analytics and no tracking in the app. (The live stream itself may include on-air station breaks, like any radio station.) We don't collect personal information through the app.

## 1. Who we are

The app is published by tfishgear LLC (DBA badradio). The stream and now-playing information come from badradio's own servers.

Contact: support@badradio.com (email only)

## 2. What the app does on the network

When you open the app or press play, your device makes ordinary web requests to **azstream.badradio.com**:

- the stream itself (audio);
- the "now playing" information (artist, title, and recently played tracks);
- album or cover art for the current track.

The app sends nothing else. It doesn't send your name, email, device identifiers, advertising IDs, location, contacts or listening history to us or to anyone else.

## 3. What we collect

**Nothing personal.** The app has no accounts and no sign-in. It contains no analytics, advertising, crash-reporting or tracking software, and no third-party SDKs that collect data. Settings you choose in the app (if any) stay on your device.

Like any web request, the connection to azstream.badradio.com passes through Cloudflare, which provides our DNS, security and delivery. Cloudflare can see technical information such as your IP address, the time of the request, and the type of request, the same as for any website or stream, and handles it under its own policies. We don't log or store IP addresses or listening activity from the app, and we don't build listener profiles or sell listener data.

## 4. Song requests, chat and sign-ups

The app doesn't have song requests, chat, voice, listener notes, or sign-up forms. If you want to contact us, email support@badradio.com (see section 7).

## 5. Features handled by your phone

Lock-screen and notification controls, headphone and Bluetooth controls, and background playback are provided by Android or iOS (including AirPlay on iPhone). Your device's operating system and its maker handle information related to those features under their own policies. The app doesn't receive or store it.

## 6. Children

badradio is intended for adults. The service is 18+ only, and we don't knowingly collect personal information from anyone, including children under 18. Because the app collects no personal information, there is nothing to delete, but if you believe a child has sent us information by email, contact support@badradio.com and we'll remove it.

## 7. Contact

Questions about this policy: **support@badradio.com**
tfishgear LLC (DBA badradio)

## 8. Changes

We may update this policy. When we do, the effective date above will change, and we'll post the new version at the same address. If a future version of the app adds any data collection (for example analytics), we will list it here before it goes live.
"""

APP_PRIVACY = terms_body(APP_PRIVACY_MD)

NOT_FOUND = """
    <div class="wrap page-head">
      <p class="eyebrow">Dead air</p>
      <h1>404</h1>
      <p class="lede">That page isn’t on this station.</p>
      <div class="cta-row">
        <a class="btn btn-amber" href="/">Home</a>
        <a class="btn btn-ghost" href="https://badradio.rocks">Listen live</a>
      </div>
    </div>
"""


def main():
    page(
        "index.html",
        "badradio — underground freeform",
        "Underground freeform radio for the AI era. Listen live, open the direct stream, or support the outpost.",
        "/",
        "",
        HOME,
        "/og/home.jpg",
    )
    page(
        "about/index.html",
        "About — badradio",
        "What badradio is, and how to listen in the browser, on the direct stream, or in Poweramp, VLC, and Alexa.",
        "/about",
        "about",
        ABOUT,
    )
    page(
        "live-at-five/index.html",
        "Live at Five — badradio",
        "Daily 5–7pm America/Chicago. Two hours of Live Concerts. No chatter.",
        "/live-at-five",
        "live",
        LIVE,
        "/og/live-at-five.jpg",
    )
    page(
        "support/index.html",
        "Support — badradio",
        "Keep the outpost on the air. Listener $5, Desk $10, Outpost $25 on Patreon.",
        "/support",
        "support",
        SUPPORT,
        "/og/support.jpg",
    )
    page(
        "contact/index.html",
        "Contact — badradio",
        "Write the station at info@badradio.com.",
        "/contact",
        "contact",
        CONTACT,
    )
    page(
        "terms/index.html",
        "Terms of Service — badradio",
        "Terms of Service for badradio.com, badradio.rocks, the player, the stream, and TYGER. Effective November 22, 2026. 18+.",
        "/terms",
        "",
        TERMS,
    )
    page(
        "privacy/index.html",
        "Privacy Policy — badradio",
        "Privacy Policy for badradio.com, badradio.rocks, and related services. Effective November 22, 2026. No login to listen.",
        "/privacy",
        "",
        PRIVACY,
    )
    page(
        "privacy/app/index.html",
        "badradio app Privacy Policy — badradio",
        "Privacy Policy for the badradio player on Android and iPhone. Effective November 28, 2026. No accounts, no tracking.",
        "/privacy/app",
        "",
        APP_PRIVACY,
    )
    page(
        "404.html",
        "Not found — badradio",
        "That page isn’t on this station.",
        "/404",
        "",
        NOT_FOUND,
    )


if __name__ == "__main__":
    main()
