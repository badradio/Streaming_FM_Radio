/**
 * Static-asset Worker for badradio.com. Script name stays "badradio-com".
 * Do not deploy this over the existing "badradio" Worker (player / stream).
 * www GET/HEAD requests redirect to the apex. Other hostnames serve the site.
 */
import { contactStatus, handleContact } from "../functions/api/contact.js";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (
      url.hostname === "www.badradio.com" &&
      (request.method === "GET" || request.method === "HEAD")
    ) {
      url.hostname = "badradio.com";
      return Response.redirect(url.toString(), 301);
    }

    const path = url.pathname.replace(/\/$/, "") || "/";

    if (path === "/privacy/app" && (request.method === "GET" || request.method === "HEAD")) {
      const assetUrl = new URL(request.url);
      assetUrl.pathname = "/privacy/app/index.html";
      const asset = await env.ASSETS.fetch(new Request(assetUrl, { method: "GET" }));
      return new Response(request.method === "HEAD" ? null : asset.body, {
        status: asset.ok ? 200 : asset.status,
        headers: asset.headers,
      });
    }

    if (path === "/api/contact") {
      if (request.method === "GET") return contactStatus(env);
      if (request.method === "POST") return handleContact(request, env);
      return new Response("Method not allowed", {
        status: 405,
        headers: { allow: "GET, POST", "cache-control": "no-store" },
      });
    }

    return env.ASSETS.fetch(request);
  },
};
