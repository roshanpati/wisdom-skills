---
name: stripe
description: Reusable Stripe integration playbook — Identity (KYC/age verification), Payments, webhooks, CLI-based local testing, and the recurring debug traps (test/live mode, signing secret, raw body). Invoke when the user is wiring up any Stripe surface, debugging a webhook that "isn't firing," or deciding between Stripe and a competing vendor.
---

# Stripe Skill

Practical playbook for shipping Stripe integrations and debugging the recurring traps. Optimized for Next.js / Vercel + Supabase + Expo stacks. Lessons come from a real integration, April 2026; check prices and settings again before you rely on them.

---

## When to use this skill

- Wiring up Stripe Identity (ID + selfie verification) for age/KYC gating.
- Wiring up Stripe Payments / Checkout / Subscriptions.
- Setting up a webhook endpoint and getting "0 deliveries" in Workbench.
- Local-testing a webhook handler before deploying.
- Deciding between Stripe Identity and competitors (Persona, Onfido, Veriff).
- Auditing PII storage on a verification flow.

---

## The 80/20 mental model

**Stripe is a state machine you sync with via webhooks.** You don't poll. You don't trust the redirect. You trust the webhook with a verified signature, write idempotent handlers, and use the redirect/polling path only for snappy UX.

Three things break 90% of integrations:
1. **Test vs Live mode mismatch** — your code uses one mode, your dashboard is in the other, your webhook destination is in the third.
2. **Raw body lost** — Next.js / Express middleware parses JSON, signature verification fails silently or 400s.
3. **Signing secret confusion** — three different "secrets" exist; using the wrong one returns the same opaque error as a tampered payload.

Internalize those three and you debug in minutes instead of hours.

---

## Stripe Identity — the canonical architecture

### Goal
Verify a user is real, US-based, 18+, with **minimum PII storage**.

### Flow
```
Mobile /verify screen
  → POST /api/verification/start  (Bearer auth, server-side)
    → stripe.identity.verificationSessions.create({
        type: 'document',
        options: { document: { require_live_capture: true,
                              require_matching_selfie: true } },
        metadata: { profile_id, expected_birthdate }
      })
  → returns { url } → expo-web-browser opens hosted flow
  → user submits doc + selfie
  → Stripe fires identity.verification_session.verified to /callback
  → /callback verifies HMAC sig, writes verified_at, redacts session
  → mobile polls /api/verification/status every 3s, opens the app
```

### Three-layer PII-minimization defense
Don't pick one — stack all three:

**Layer 1 — Vendor default (ops, not code):**
In modern Stripe sandboxes/accounts (verified 2026-04-29) the "Data retention" toggle has been **removed** — document non-retention is now the implicit default for consumer apps. The Identity Settings page (`Settings → Identity`) exposes only "Native Mobile SDKs" and "Synthetic Identity Protection" (both default-on; the latter is a free bonus that rejects sessions where the same selfie tries to verify with different PII). The retention toggle was a legacy opt-in for some financial-services accounts; if you're auditing a new account and don't see it, that's expected — Stripe defaults to discard. Don't waste time looking for a toggle that no longer exists. Layers 2 + 3 below are still doing the load-bearing work.

**Layer 2 — `redact()` API (code):**
After the callback succeeds, call:
```ts
await stripe.identity.verificationSessions.redact(session.id);
```
Note: `redact()` writes `[redacted]` placeholders, NOT a true delete. Lags up to 4 days. Idempotent — safe to retry.

**Layer 3 — Private DB sibling table (schema):**
Do NOT keep vendor session IDs / state codes / provider names on a public-readable `profiles` row. Move them to a `profile_verifications` table:
- PK = `profile_id` REFERENCES profiles ON DELETE CASCADE
- RLS enabled
- Owner-only SELECT policy: `auth.uid() = profile_id`
- No INSERT/UPDATE/DELETE policies → only service-role can write
- Service-role writes via webhook handler

Keep ONLY the gating bit (`verified_at TIMESTAMPTZ`) on `profiles` so RLS-RESTRICTIVE checks on dependent tables (e.g. posts) stay fast.

### What we DO NOT store
- Document image, selfie, MRZ
- Legal name (unless you have a separate legal-name use case)
- Document number
- Address

### Gating with RLS
The cleanest enforcement is a RESTRICTIVE policy on the dependent action:
```sql
CREATE POLICY "posts_insert_verified" ON public.posts
  AS RESTRICTIVE FOR INSERT TO authenticated
  WITH CHECK (
    EXISTS (SELECT 1 FROM public.profiles p
            WHERE p.id = auth.uid() AND p.verified_at IS NOT NULL)
  );
```
RESTRICTIVE means it AND's with permissive policies — bulletproof regardless of how many permissive INSERT policies coexist.

### Callback handler shape (idempotent, splits writes)
```ts
// 1. Verify signature with RAW body (see "raw body" section)
const event = stripe.webhooks.constructEvent(rawBody, sig, webhookSecret);

// 2. Branch on event type
if (event.type === 'identity.verification_session.verified') {
  const session = event.data.object;
  const profileId = session.metadata.profile_id;

  // 3. Reject non-US / DOB mismatch with 200 + reason (no retry)
  // ... validation ...

  // 4. Two service-role writes — both idempotent
  await supabaseAdmin.from('profiles')
    .update({ verified_at: new Date().toISOString() })
    .eq('id', profileId);

  await supabaseAdmin.from('profile_verifications')
    .upsert({ profile_id: profileId, ...vendorDetails },
            { onConflict: 'profile_id' });

  // 5. Redact AFTER both writes succeed
  await stripe.identity.verificationSessions.redact(session.id);
}

return new Response(null, { status: 200 });
```
If write 1 succeeds and write 2 fails, return 500 — Stripe retries the whole webhook, the upsert converges. Retries are safe because both writes are idempotent.

---

## Webhook debug playbook

When the dashboard shows "0 deliveries / 0 failures" or your handler never logs:

### Step 1 — Send a test event from Workbench
Stripe Dashboard → Workbench → Events → Send test event → pick the event type. Confirms endpoint plumbing INDEPENDENT of whether the underlying flow (Identity, Payments) is working.

### Step 2 — Check mode (test vs live)
Three places must match:
- Dashboard mode toggle (top-left of dashboard)
- API key in your env (`sk_test_...` vs `sk_live_...`)
- Webhook destination (each destination is mode-scoped — a "test" destination won't see live events)

If all three don't agree, deliveries silently drop with no error visible.

### Step 3 — Verify env vars on the deployed environment
On Vercel: Project → Settings → Environment Variables → check both Production and Preview have the right keys. **Env-var changes don't auto-redeploy** — you must click Redeploy or push a new commit.

Required for Stripe Identity:
- `STRIPE_SECRET_KEY` (starts `sk_test_` or `sk_live_`)
- `STRIPE_WEBHOOK_SECRET` (starts `whsec_`) — this is the destination's "Signing secret" in Workbench, NOT your account's webhook signing secret.

### Step 4 — Inspect Vercel logs
Vercel Dashboard → Project → Logs → filter to `/api/verification/callback` (or your endpoint). If you see no requests at all, Stripe isn't reaching you (mode/URL issue). If you see 400s, signature mismatch (raw body or wrong secret). If you see 500s, your handler is throwing — read the stacktrace.

### Step 5 — Stripe CLI for local testing
The CLI bypasses dashboard plumbing entirely:
```bash
# Auth once
stripe login

# Forward live webhooks to your local dev server
stripe listen --forward-to localhost:3000/api/verification/callback

# In another terminal, trigger a fixture event
stripe trigger payment_intent.succeeded
stripe trigger checkout.session.completed
```
`stripe listen` prints a one-off webhook signing secret (`whsec_...`) — set that as `STRIPE_WEBHOOK_SECRET` in your local `.env` and you can test signature verification end-to-end without exposing your real secret.

**CLI install on macOS without Xcode CLT:** `brew install stripe/stripe-cli/stripe` requires up-to-date Command Line Tools. If brew refuses, grab the binary directly:
```bash
curl -L -o /tmp/stripe.tar.gz "https://github.com/stripe/stripe-cli/releases/latest/download/stripe_<VERSION>_mac-os_arm64.tar.gz"
tar -xzf /tmp/stripe.tar.gz -C ~/.local/bin
~/.local/bin/stripe --version
```
(Look up the latest `<VERSION>` in the GitHub Releases API. The binary is a self-contained Mach-O — no Go runtime, no Xcode dependency.)

**`stripe trigger` does NOT support Identity events.** `stripe trigger identity.verification_session.verified` errors with "not supported by Stripe CLI." Identity sessions can only be created through the API or hosted flow, then transitioned to verified through dashboard or API calls. To test an Identity webhook handler, either run the real mobile/web `/verify` flow against a deployed test endpoint, or use Workbench's "Send test event" button on the destination (which will fire a fixture from Stripe's side, not the CLI).

**Account/sandbox pairing:** `stripe login` defaults to your most-recently-used account. If you have multiple sandboxes, the pairing prompt shows which one. Verify with `stripe config --list` — look for `display_name = '<sandbox name>'` and the matching `acct_...`. Mismatched pairing makes `stripe trigger` fire into a different account, which then never appears in the dashboard view you're staring at.

**Destination subscriptions filter what gets delivered.** A triggered event lands in the account's Workbench → Events log, but only gets delivered to destinations whose `events` filter includes that type. If you `stripe trigger payment_intent.succeeded` and your only destination subscribes to `identity.verification_session.verified`, the event fires but the destination's "Event deliveries" view stays empty. That's not a bug — it's the destination filter doing its job. Check the top-level Workbench → Events view to confirm the event reached the account.

---

## The raw-body trap

Stripe signs the **exact bytes** of the request body. Any framework that JSON-parses before you call `constructEvent` breaks signature verification.

### Next.js App Router (what works)
```ts
// app/api/.../route.ts
export async function POST(req: Request) {
  const sig = req.headers.get('stripe-signature')!;
  const rawBody = await req.text(); // critical: text(), not json()
  const event = stripe.webhooks.constructEvent(rawBody, sig, secret);
  // ...
}
```
App Router's `Request` doesn't auto-parse, so `await req.text()` gives you the original bytes.

### Next.js Pages Router (Pages API)
You must disable the body parser:
```ts
export const config = { api: { bodyParser: false } };
```
Then read the raw body with `micro`'s `buffer()` or a manual stream concat.

### Express
```ts
app.post('/webhook',
  express.raw({ type: 'application/json' }),
  handler);
```
`express.json()` middleware will eat your body — `express.raw()` is required on the webhook route only.

---

## The "three secrets" cheat sheet

| What you see | What it is | Where it goes |
|---|---|---|
| `sk_test_...` / `sk_live_...` | Secret API key | `STRIPE_SECRET_KEY` |
| `pk_test_...` / `pk_live_...` | Publishable key | client-side, never `_SECRET` |
| `whsec_...` (per-destination, in Workbench → your destination → "Signing secret") | Webhook signing secret | `STRIPE_WEBHOOK_SECRET` |
| `whsec_...` (one-off from `stripe listen`) | CLI tunnel signing secret | local `.env` only |

The big trap: copying the **API signing secret** from a different page when you wanted the **destination signing secret**. Always go: Workbench → your specific destination → Signing secret → click "Reveal."

---

## Pinning the API version

Always pin in the Stripe constructor:
```ts
new Stripe(process.env.STRIPE_SECRET_KEY!, {
  apiVersion: '2026-04-22.dahlia', // or whatever's current at integration time
});
```
Without pinning, Stripe upgrades you whenever they release a new version. Webhook payloads can change shape silently. Pin it.

---

## Identity vendor comparison (decision template)

For 18+ age-gating + ID verification at consumer-app scale:

| | Stripe Identity | Persona | Onfido | Veriff |
|---|---|---|---|---|
| Per-verification | $1.50 (US doc) | $1.00–1.80 | $1.40+ | $1.20+ |
| Free tier | none | 500/mo free | none | none |
| Hosted flow | yes | yes | yes | yes |
| True doc purge | redact() = placeholder, lags 4d | hard delete on rule | configurable | configurable |
| US-only check | metadata-side | built-in | built-in | built-in |
| Age extraction | yes (DOB from MRZ) | yes | yes | yes |
| Existing Stripe acct? | zero new vendor | new vendor | new vendor | new vendor |

**Default to Stripe Identity** if you already use Stripe for anything else (one less vendor relationship, one less SOC2 review, one shared API surface). Switch to Persona only if true purge-after-decision is a hard legal requirement and you're under 500 verifications/month (free tier covers your runway).

---

## Common shipped patterns (snippets)

### Bearer-auth a Stripe-creating endpoint
```ts
export async function POST(req: Request) {
  const auth = req.headers.get('authorization');
  if (!auth?.startsWith('Bearer ')) return new Response(null, { status: 401 });
  const token = auth.slice(7);
  const { data: { user } } = await supabaseAdmin.auth.getUser(token);
  if (!user) return new Response(null, { status: 401 });
  // ... create Stripe session with metadata.profile_id = user.id ...
}
```

### Vercel function timeout for Stripe-call routes
Stripe API calls can take 2–8 seconds. Vercel default is 10s. Bump to 60s on routes that create sessions:
```ts
export const maxDuration = 60;
```

### Mobile polling pattern after hosted flow
```ts
// In /verify.tsx after browser closes
useEffect(() => {
  const interval = setInterval(async () => {
    const { verified } = await fetch('/api/verification/status').then(r => r.json());
    if (verified) { clearInterval(interval); router.replace('/home'); }
  }, 3000);
  const ceiling = setTimeout(() => {
    clearInterval(interval);
    toast.error("verification didn't land. try again?");
    setStatus('idle');
  }, 90_000);
  return () => { clearInterval(interval); clearTimeout(ceiling); };
}, []);
```
90s ceiling is the right ballpark — Stripe verification + webhook trip + DB write averages 5–15s, p99 under 60s.

---

## Pre-launch ops checklist

Before flipping a Stripe integration to live mode:

- [ ] `STRIPE_SECRET_KEY` set in production env (live key, `sk_live_...`)
- [ ] `STRIPE_WEBHOOK_SECRET` set to the **live destination's** signing secret
- [ ] Webhook destination created in **live mode** with the right event subscriptions
- [ ] Identity-only: Dashboard → Identity → Settings → "Discard documents" toggled on
- [ ] Pinned `apiVersion` in code
- [ ] Tested end-to-end with `stripe trigger` + a real test session
- [ ] Vercel function `maxDuration` raised on any route that calls Stripe
- [ ] DB schema migrated (verification table, RLS policies)
- [ ] Mobile/web build references the production API URL, not localhost

---

## When debugging, ask in this order

1. Is the user in the same mode (test/live) as their dashboard, env vars, and webhook destination?
2. Are env vars actually deployed (Vercel redeploy after env change)?
3. Does Workbench → "Send test event" reach the endpoint? (If yes, the underlying flow is the issue, not the plumbing.)
4. Is the raw body preserved? (Stripe CLI `stripe listen` makes this testable.)
5. Is the signing secret the **destination's** signing secret, not an old account-level one?
6. Are writes idempotent so retries converge?

---

## Identity-specific traps (lessons learned)

### Sandbox verification reports don't populate document fields
In **test/sandbox mode**, the default "Verified" outcome in Stripe Identity's hosted test flow does NOT extract real document data. `verification_report.document.dob` (and `name`, `address`, `id_number`) comes back **null**. There is no real document — the verification is synthetic.

Symptom: webhook fires correctly, signature verifies, your callback fetches the report, then 502s with "missing dob" (or whatever field you're checking). Stripe auto-retries every few minutes, you see N failed deliveries, you assume the integration is broken.

Fix pattern: gate the strict cross-check on `event.livemode`:
```ts
if (dobMissing) {
  if (event.livemode) return Response.json({ error: 'missing dob' }, { status: 502 });
  console.warn('[verification] sandbox: skipping dob check', session.id);
  // fall through; persist the gating bit using metadata
}
```
Same applies to `address.state`, `issuing_country`, etc. — anything you read off the document.

The cross-check is real security in production; in sandbox it's just a dev-loop blocker. Carve out the blocker, keep the security.

### Webhook 502s trigger an exponential retry storm
Stripe retries 5xx responses with exponential backoff for up to 3 days. If your handler returns 502 because of a logic bug (not a transient infra issue), you'll see the same broken event re-delivered for days. **Return 200 + `{ ok: false, reason: '...' }` for application-level rejections** (non-US doc, dob mismatch, user already verified, etc.) so Stripe stops retrying. Reserve 5xx for genuinely transient failures (DB down, Stripe API timeout) where retry actually helps.

### `verified_outputs` vs `verification_report.document`
The verification SESSION object in the webhook event has a `verified_outputs` field, but in recent API versions this is the **redacted public-shape** — most PII is stripped. To read DOB / address / name / etc., you must call `stripe.identity.verificationReports.retrieve(session.last_verification_report)` server-side. The session object alone is insufficient.

### `redact()` is not a delete
`stripe.identity.verificationSessions.redact()` writes `[redacted]` placeholders into the document/selfie/MRZ fields. It is NOT a true deletion — Stripe's logs and audit trail keep the original metadata for up to 4 days before the actual purge. If your compliance posture requires hard deletion within minutes, don't promise that — promise "redacted within seconds, hard-deleted within 4 days." Or pick a vendor (Persona, etc.) that supports immediate hard delete on rule.
