import assert from "node:assert/strict";
import test from "node:test";
import {
  deliveryMode,
  messageText,
  subjectLine,
  validateContact,
} from "../functions/api/contact.js";

test("requires name, email, and message", () => {
  const result = validateContact({ name: "", email: "nope", message: "" });
  assert.equal(result.ok, false);
  assert.ok(result.errors.name);
  assert.ok(result.errors.email);
  assert.ok(result.errors.message);
});

test("accepts a normal note and strips header breaks", () => {
  const result = validateContact({
    name: "Ada\nBcc: evil@example.com",
    email: "Ada@Example.com",
    subject: "Hello\r\nthere",
    message: "Two hours, no chatter.",
  });
  assert.equal(result.ok, true);
  assert.equal(result.value.name, "Ada Bcc: evil@example.com");
  assert.equal(result.value.email, "ada@example.com");
  assert.equal(result.value.subject, "Hello there");
  assert.equal(subjectLine(result.value), "Hello there");
  assert.match(messageText(result.value), /Two hours, no chatter/);
  assert.doesNotMatch(messageText(result.value), /\r/);
});

test("delivery mode prefers an explicit secret over the binding", () => {
  assert.equal(deliveryMode({}), "not_configured");
  assert.equal(deliveryMode({ EMAIL: { send() {} } }), "email");
  assert.equal(
    deliveryMode({ EMAIL: { send() {} }, CONTACT_WEBHOOK_URL: "https://example.com/hook" }),
    "webhook",
  );
  assert.equal(
    deliveryMode({ RESEND_API_KEY: "re_test", CONTACT_WEBHOOK_URL: "https://example.com" }),
    "resend",
  );
});
