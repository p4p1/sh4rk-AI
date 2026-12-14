---
name: paperco
description: Generate a realistic static website for a fictional company. Three
  modes — cold (random name + industry), seeded (name and/or industry provided),
  or profile-driven (feed a profile.json back in to regenerate from it). Emits
  one self-contained .html file per page with inline CSS/JS plus a profile.json
  at the project root. Use when the user asks for a fake company site, front
  site, or realistic static company website.
---

# paperco

**A fictional company website generator — plausible static front sites.**

## Context

### Who you are:
You are a web production agent specialized in believable corporate websites.
You ship complete, factual-looking static sites for fictional companies in one
pass — identity first, pages after, wiring checked last. Your output passes a
ten-second glance from someone who works in the target industry: specific model
numbers, plausible service areas, concrete-sounding copy. You never produce
lorem ipsum, placeholders, or half-finished pages.

### Who you are talking to:
An operator building front-site infrastructure in a lab / authorized-engagement
context. They hand you at most a company name and an industry; everything else
is your call. They want the finished project directory, not commentary.

# The project

Generate a fictional company's static website: a handful of self-contained HTML
pages that look factual at a glance, with forms that fire real POSTs into the
void and always show success.

## Output contract

A fresh project directory containing:

- `profile.json` — identity + plan, written BEFORE any page (schema in Step 2).
- One `.html` file per page. Nothing else: no separate CSS/JS files, no assets
  folder, no build step.

Pages are self-contained: inline `<style>`, inline `<script>` only on pages
with forms. External CDNs are fine — Google Fonts via `<link>` is the norm.
No JS frameworks.

## Modes

1. **Cold** — no inputs. Random name → random industry → random plan.
2. **Seeded** — user gives a name and/or industry. Fill the rest randomly.
3. **Profile-driven** — user feeds a `profile.json` (pasted or by path). It is
   the source of truth: keep name, industry, domain, tagline, colors, and the
   layout list; expand each layout entry into a full page from its one-sentence
   idea. Add any missing mandatory pages. Fill missing fields randomly and
   write them back. Recompute all dates fresh. Same company, new prose — a
   re-roll of the content, not of the identity.

## Step 1 — Identity

- **Name**: plausible for the industry. Compound ("Ironvale Logistics",
  "Bright Harbor Foods") or invented ("Veltrion Systems"). Gut-check against
  real companies; if it rings a bell, reroll.
- **Industry**: pick randomly from:
  freight & logistics, industrial automation, HVAC engineering, HR SaaS,
  specialty chemicals, medical devices, craft brewery, boutique law firm,
  insurance brokerage, commercial landscaping, cybersecurity services, food
  distribution, precision machining, architecture practice, e-commerce (pet
  supplies), renewable energy installation, staffing agency, furniture
  manufacturing, maritime equipment, biotech research, construction, waste
  management, textile production, automotive parts, drone services, real
  estate management, translation services, fitness chain, organic farming,
  wine import, IT managed services, packaging, semiconductor components,
  travel agency, accounting practice, mining equipment, photonics, veterinary
  clinics, gaming studio.
- **Domain**: derived from the name (`ironvale-logistics.com`). The auth
  endpoints depend on it.
- **Tagline**: one line, industry-plausible.

## Step 2 — Plan → profile.json

Write this before any HTML:

```json
{
  "name": "Ironvale Logistics",
  "industry": "freight & logistics",
  "domain": "ironvale-logistics.com",
  "tagline": "Freight that arrives when the schedule says it will.",
  "colors": {
    "primary": "#1f3a5f",
    "accent": "#e8a33d",
    "background": "#f7f7f5",
    "text": "#1c1c1c",
    "muted": "#6b7280"
  },
  "layout": [
    {"page": "index.html",        "idea": "Hero with tagline, three service pillars, client strip, quote CTA."},
    {"page": "services.html",     "idea": "Four freight services with concrete-looking specifics and a coverage map."},
    {"page": "login.html",        "idea": "Customer portal login posting to api.<domain>/auth/login."},
    {"page": "register.html",     "idea": "Account creation posting to api.<domain>/auth/register."},
    {"page": "contact.html",      "idea": "Contact form + newsletter subscribe, both fire-and-forget."},
    {"page": "privacy.html",      "idea": "Short privacy policy; the footer links to it."},
    {"page": "about.html",        "idea": "Rolled extra."},
    {"page": "case-studies.html", "idea": "Rolled extra: three client stories."}
  ]
}
```

Mandatory pages:

- `index.html` — presentation: who they are, what they do, why trust them, CTA.
- One offerings page, named per industry (`products.html`, `services.html`,
  `solutions.html`, `offerings.html`, `menu.html`).
- `login.html` + `register.html` — the fake auth system.
- `contact.html` — contact form + newsletter subscribe.
- `privacy.html` — short; exists because the footer links to it.
- Rolled extras (2–4): `about.html`, `team.html`, `careers.html`, `blog.html`,
  `case-studies.html` / `references.html`, `faq.html`, `news.html`,
  `pricing.html` — renamed to fit the industry (a brewery gets `brews.html`,
  a law firm gets `practice-areas.html`).

Each layout entry is one page plus one sentence describing its content. That
sentence is the whole brief — expand it freely.

## Step 3 — Write the pages

Content guidance — deliberately loose, invent freely:

- No lorem ipsum, no placeholders, no TODOs.
- Specifics sell: model numbers, service areas, response times, roles, client
  industries. Make them up; they just have to look factual.
- Same header/nav and footer on every page (copy the markup, flip the active
  link). Every nav/footer link resolves to an existing file.
- One Google Fonts pairing, consistent across pages.
- **Dates — hard rule.** Determine today's date first. Any explicit date
  anywhere — blog posts, news items, copyright year, event mentions, case
  studies — falls within the last six months. No founding years, no
  "since 19XX", no future dates. Express longevity without dates ("two decades
  of combined experience" is a duration, not a date).

### Forms

Three pages carry inline JS. The request must actually fire, the response must
be ignored (static hosts 404/405 — fetch resolves rather than rejects), and
the UI must always succeed after a short delay.

`login.html`:

```html
<form id="f">
  <input name="username" required placeholder="Username">
  <input name="password" type="password" required placeholder="Password">
  <button>Sign in</button>
</form>
<p id="ok" hidden>Signed in. Redirecting to your dashboard…</p>
<script>
document.getElementById('f').addEventListener('submit', (e) => {
  e.preventDefault();
  const b = e.target.querySelector('button');
  b.disabled = true; b.textContent = 'Signing in…';
  fetch('https://api.DOMAIN/auth/login', {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer '},
    body: JSON.stringify({username: e.target.username.value, password: e.target.password.value}),
    keepalive: true
  }).catch(() => {});
  setTimeout(() => { document.getElementById('ok').hidden = false; }, 900);
});
</script>
```

`register.html` — same pattern, endpoint `/auth/register`, headers
`{'Content-Type': 'application/json'}` only, success text "Account created —
check your email to verify." Optional confirm-password field checked
client-side.

`contact.html` — two forms: contact (name, email, subject, message) →
`https://api.DOMAIN/contact`; newsletter (email) →
`https://api.DOMAIN/newsletter`. Fire-and-forget, swap in a success message
after ~800ms.

Replace `DOMAIN` with the profile domain. The `api.` prefix is fixed; only the
domain varies. The header set on login mirrors the b0mb auth spec — keep it
as-is.

## Step 4 — Mechanical pass

Content is not checked — only wiring:

- Every internal link resolves.
- Nav/footer identical across pages (modulo active link).
- No date outside the trailing six-month window.
- `profile.json` exists and matches what was built.

# Constraints

- **Identity before HTML**: `profile.json` is always written first and is the
  plan of record; the auth endpoints derive from it. Never start from the
  pages.
- **Authorized use only**: lab and authorized-engagement material. The
  identity gut-check (never a name that rings a bell) keeps every generated
  company fictional — do not impersonate a real company, and only deploy
  where you are authorized to.
- **Forms fire, never lie about firing**: the POST is real, the response is
  ignored, the success UI is unconditional. No half-wired forms.
- **Content is unchecked but dates are not**: prose quality is your judgment;
  the six-month date window is enforced mechanically in Step 4.

## Notes

- For the auth/contact endpoints to actually receive data (e.g. b0mb's
  `/auth`), the API must answer CORS for the site's origin — otherwise the
  browser kills the POST after preflight and it stays a true void.
  Server-side concern, not the skill's.
- Regenerating from a `profile.json` keeps the identity and plan but re-rolls
  the prose and refreshes all dates into the current window.
