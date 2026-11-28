/**
 * Contact delivery for badradio.com.
 *
 * Pages (git deploy): functions/api/contact.js → POST /api/contact
 * Local dev: imported by src/worker.js
 *
 * Delivery order (first match wins):
 *   1. RESEND_API_KEY     — Resend HTTPS API (secret)
 *   2. CONTACT_WEBHOOK_URL — JSON POST (secret)
 *   3. EMAIL              — Cloudflare Email Service send_email binding
 *   4. otherwise          — mail_not_configured (UI opens a mailto to info@)
 *
 * Do not enable Cloudflare Email Routing on badradio.com. Zoho already owns MX.
 * Email Sending (cf-bounce records only) is the binding path. See README.
 */

const TO_DEFAULT = "info@badradio.com";
const FROM_DEFAULT = "outpost@badradio.com";

const LIMITS = {
  name: 80,
  email: 120,
  subject: 120,
  message: 4000,
};

export function deliveryMode(env = {}) {
  if (env.RESEND_API_KEY) return "resend";
  if (env.CONTACT_WEBHOOK_URL) return "webhook";
  if (env.EMAIL && typeof env.EMAIL.send === "function") return "email";
  return "not_configured";
}

export function cleanLine(value, max) {
  const text = String(value ?? "")
    .replace(/[\u0000-\u001F\u007F]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  return text.slice(0, max);
}

export function validateContact(input) {
  const errors = {};
  const name = cleanLine(input?.name, LIMITS.name);
  const email = cleanLine(input?.email, LIMITS.email).toLowerCase();
  const subject = cleanLine(input?.subject, LIMITS.subject);
  const message = String(input?.message ?? "")
    .replace(/\u0000/g, "")
    .replace(/\r\n/g, "\n")
    .replace(/\r/g, "\n")
    .trim()
    .slice(0, LIMITS.message);

  if (!name) errors.name = "Name is required.";
  if (!email) errors.email = "Email is required.";
  else if (
    !/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/.test(email) ||
    email.includes("..")
  ) {
    errors.email = "That email doesn’t look usable.";
  }
  if (!message) errors.message = "Message is required.";
  else if (message.length < 2) errors.message = "Say a little more.";

  return {
    ok: Object.keys(errors).length === 0,
    errors,
    value: { name, email, subject, message },
  };
}

export function subjectLine(value) {
  if (value.subject) return value.subject;
  return `badradio note from ${value.name}`;
}

export function messageText(value) {
  const lines = [
    value.message,
    "",
    "—",
    value.name,
    value.email,
    value.subject ? `Subject: ${value.subject}` : "",
    "Sent from the badradio.com contact form.",
  ].filter((line, index, all) => line !== "" || all[index - 1] !== "");
  return lines.join("\n");
}

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
    },
  });
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function wantsHtml(request) {
  const accept = request.headers.get("accept") || "";
  if (accept.includes("application/json")) return false;
  return accept.includes("text/html");
}

function htmlPage({ title, body, status = 200 }) {
  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="noindex" />
  <title>${escapeHtml(title)} — badradio</title>
  <link rel="stylesheet" href="/css/site.css" />
</head>
<body>
  <main class="wrap result-page">
    <p class="eyebrow"><a href="/">badradio</a></p>
    <h1>${escapeHtml(title)}</h1>
    ${body}
    <p><a href="/contact">Back to contact</a></p>
  </main>
</body>
</html>`;
  return new Response(html, {
    status,
    headers: {
      "content-type": "text/html; charset=utf-8",
      "cache-control": "no-store",
    },
  });
}

async function readInput(request) {
  const type = request.headers.get("content-type") || "";
  if (type.includes("application/json")) {
    try {
      return await request.json();
    } catch {
      return null;
    }
  }
  if (
    type.includes("application/x-www-form-urlencoded") ||
    type.includes("multipart/form-data")
  ) {
    const form = await request.formData();
    return {
      name: form.get("name"),
      email: form.get("email"),
      subject: form.get("subject"),
      message: form.get("message"),
      company: form.get("company"),
    };
  }
  return null;
}

function sameOrigin(request) {
  const origin = request.headers.get("origin");
  if (!origin) return true;
  try {
    return new URL(origin).host === new URL(request.url).host;
  } catch {
    return false;
  }
}

function mailtoHref(value) {
  const subject = subjectLine(value);
  const body = `${value.message}\n\n— ${value.name}\n${value.email}`;
  return `mailto:${TO_DEFAULT}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
}

async function deliver(env, value) {
  const mode = deliveryMode(env);
  const to = env.CONTACT_TO || TO_DEFAULT;
  const from = env.CONTACT_FROM || FROM_DEFAULT;
  const subject = subjectLine(value);
  const text = messageText(value);

  if (mode === "resend") {
    const response = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        authorization: `Bearer ${env.RESEND_API_KEY}`,
        "content-type": "application/json",
      },
      body: JSON.stringify({
        from: `badradio <${from}>`,
        to: [to],
        reply_to: value.email,
        subject,
        text,
      }),
    });
    if (!response.ok) {
      const detail = await response.text();
      throw new Error(`Resend ${response.status}: ${detail.slice(0, 240)}`);
    }
    return { mode, to };
  }

  if (mode === "webhook") {
    const response = await fetch(env.CONTACT_WEBHOOK_URL, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        to,
        from,
        replyTo: value.email,
        subject,
        text,
        name: value.name,
        email: value.email,
        message: value.message,
        source: "badradio.com/contact",
      }),
    });
    if (!response.ok) {
      throw new Error(`Webhook ${response.status}`);
    }
    return { mode, to };
  }

  if (mode === "email") {
    const result = await env.EMAIL.send({
      to,
      from: { email: from, name: "badradio" },
      replyTo: value.email,
      subject,
      text,
    });
    return { mode, to, messageId: result?.messageId || null };
  }

  return { mode, to };
}

export function contactStatus(env = {}) {
  const mode = deliveryMode(env);
  return json({
    ok: true,
    service: "badradio-contact",
    delivery: mode === "not_configured" ? "not_configured" : "ready",
    to: env.CONTACT_TO || TO_DEFAULT,
  });
}

export async function handleContact(request, env = {}) {
  if (!sameOrigin(request)) {
    return json({ ok: false, code: "bad_origin" }, 403);
  }

  const input = await readInput(request);
  if (!input) {
    return json({ ok: false, code: "bad_body", errors: { form: "Send name, email, and a message." } }, 400);
  }

  // Honeypot. Pretend success so bots don't retry.
  if (cleanLine(input.company, 200)) {
    return json({ ok: true, delivery: "dropped" });
  }

  const parsed = validateContact(input);
  if (!parsed.ok) {
    return json({ ok: false, code: "invalid", errors: parsed.errors }, 400);
  }

  const mode = deliveryMode(env);
  if (mode === "not_configured") {
    const payload = {
      ok: false,
      code: "mail_not_configured",
      to: env.CONTACT_TO || TO_DEFAULT,
      mailto: mailtoHref(parsed.value),
    };
    if (wantsHtml(request)) {
      return htmlPage({
        title: "Mail isn’t connected on this preview",
        status: 503,
        body: `<p>The form checked out. This preview has no mail secret or Email Service binding yet, so nothing was sent from the server.</p>
        <p><a class="btn btn-amber" href="${escapeHtml(payload.mailto)}">Open this note in your mail app</a></p>
        <p>It is addressed to <a href="mailto:${TO_DEFAULT}">${TO_DEFAULT}</a>.</p>`,
      });
    }
    return json(payload, 503);
  }

  try {
    const sent = await deliver(env, parsed.value);
    if (wantsHtml(request)) {
      return htmlPage({
        title: "Got it",
        body: `<p>Your note is on its way to ${escapeHtml(sent.to)}.</p>`,
      });
    }
    return json({ ok: true, delivery: "sent", to: sent.to });
  } catch (error) {
    console.log(
      JSON.stringify({
        event: "contact_delivery_failed",
        mode,
        message: error instanceof Error ? error.message.slice(0, 300) : "error",
      }),
    );
    if (wantsHtml(request)) {
      return htmlPage({
        title: "Couldn’t send",
        status: 502,
        body: `<p>The inbox path failed. Write <a href="mailto:${TO_DEFAULT}">${TO_DEFAULT}</a> directly.</p>`,
      });
    }
    return json(
      {
        ok: false,
        code: "delivery_failed",
        to: env.CONTACT_TO || TO_DEFAULT,
        mailto: mailtoHref(parsed.value),
      },
      502,
    );
  }
}

export async function onRequestGet(context) {
  return contactStatus(context.env);
}

export async function onRequestPost(context) {
  return handleContact(context.request, context.env);
}

export async function onRequest(context) {
  if (context.request.method === "GET") return onRequestGet(context);
  if (context.request.method === "POST") return onRequestPost(context);
  return new Response("Method not allowed", {
    status: 405,
    headers: { allow: "GET, POST", "cache-control": "no-store" },
  });
}
