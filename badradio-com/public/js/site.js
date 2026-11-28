(function () {
  const hourInChicago = (date) => {
    const parts = new Intl.DateTimeFormat("en-US", {
      timeZone: "America/Chicago",
      hour: "2-digit",
      minute: "2-digit",
      hourCycle: "h23",
    }).formatToParts(date);
    const hour = Number(parts.find((part) => part.type === "hour").value);
    const minute = Number(parts.find((part) => part.type === "minute").value);
    return hour + minute / 60;
  };

  const onAir = hourInChicago(new Date()) >= 17 && hourInChicago(new Date()) < 19;
  document.querySelectorAll("[data-on-air]").forEach((node) => {
    node.hidden = !onAir;
  });

  const clock = document.querySelector("[data-chicago-clock]");
  if (clock) {
    clock.textContent = new Intl.DateTimeFormat("en-US", {
      timeZone: "America/Chicago",
      weekday: "short",
      hour: "numeric",
      minute: "2-digit",
      timeZoneName: "short",
    }).format(new Date());
  }

  const form = document.querySelector("#contact-form");
  if (!form) return;

  const status = document.querySelector("#form-status");
  const setStatus = (state, html) => {
    status.dataset.state = state;
    status.innerHTML = html;
  };

  const mailtoFor = (data) => {
    const subject = data.subject || `badradio note from ${data.name}`;
    const body = `${data.message}\n\n— ${data.name}\n${data.email}`;
    return `mailto:info@badradio.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
  };

  fetch("/api/contact", { headers: { accept: "application/json" } })
    .then((response) => response.json())
    .then((data) => {
      if (data.delivery === "ready") {
        setStatus("ok", `This form delivers to ${data.to}.`);
      } else {
        setStatus(
          "",
          "Preview mail isn’t connected yet. A good note still opens in your mail app, addressed to info@badradio.com.",
        );
      }
    })
    .catch(() => {
      setStatus("", "If the form can’t send, use info@badradio.com.");
    });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    form.querySelectorAll(".field-error").forEach((node) => node.remove());
    const data = Object.fromEntries(new FormData(form).entries());
    const button = form.querySelector("[type=submit]");
    button.disabled = true;
    setStatus("", "Sending…");

    try {
      const response = await fetch("/api/contact", {
        method: "POST",
        headers: {
          "content-type": "application/json",
          accept: "application/json",
        },
        body: JSON.stringify(data),
      });
      const payload = await response.json();

      if (response.ok && payload.ok) {
        form.reset();
        setStatus("ok", `Sent. It goes to ${payload.to || "info@badradio.com"}.`);
        return;
      }

      if (payload.errors) {
        Object.entries(payload.errors).forEach(([name, message]) => {
          const field = form.querySelector(`[name="${name}"]`);
          if (!field) return;
          const note = document.createElement("span");
          note.className = "field-error";
          note.textContent = message;
          field.parentElement.append(note);
        });
        setStatus("error", "Check the fields and try again.");
        return;
      }

      if (payload.code === "mail_not_configured" || payload.code === "delivery_failed") {
        const href = payload.mailto || mailtoFor(data);
        setStatus(
          "error",
          `The server didn’t deliver this one. <a href="${href}">Open it in your mail app</a> — it’s addressed to info@badradio.com.`,
        );
        return;
      }

      setStatus("error", "Something went wrong. Email info@badradio.com instead.");
    } catch {
      setStatus(
        "error",
        `The network dropped. <a href="${mailtoFor(data)}">Open this note in your mail app</a>.`,
      );
    } finally {
      button.disabled = false;
    }
  });
})();
