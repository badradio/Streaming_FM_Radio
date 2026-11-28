This GitHub repo is a secret-free backup of the badradio site Workers. Source of truth for each tree is its Cursor Origin repo. No secrets are included.

## badradio.rocks (repo root)

This is a backup mirror of the badradio.rocks Worker.

Origin repo: streaming-fm-radio/tmp-9a2e7e639e1125dd
Commit of main: 6ace44ecc3fa148abc333af98219636806115022

Deploy steps:
1. npm ci
2. Apply the migrations folder to the D1 database (badradio-master / MASTER).
3. Set the RESEND_API_KEY, ADMIN_PASSWORD, and FEEDBACK_ADMIN_KEY secrets with wrangler secret put.
4. wrangler deploy --keep-vars

## badradio.com (`badradio-com/`)

`badradio-com/` mirrors the badradio.com flat-site Worker (Worker name `badradio-com`).

Origin repo: streaming-fm-radio/tmp-710f34f7515845e6
Commit of main: 7517d665bf022bc524ef81e50891492030ad1489

Deploy steps (from `badradio-com/`):
1. npm ci
2. Set Worker secrets with `npx wrangler secret put RESEND_API_KEY -c wrangler.worker.jsonc` (no secret values are in this backup).
3. `npx wrangler deploy -c wrangler.worker.jsonc --keep-vars`

Do not deploy this tree over the Worker named `badradio` (the player). Do not change badradio.rocks DNS from this folder.
