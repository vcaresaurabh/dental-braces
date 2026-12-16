# Braces Dental Centre — website

Static site for **Braces Dental Centre**, Dr Rakesh Verma, BDS, MDS (Orthodontics) —
Shop 24, Guru Nanak Market, Lajpat Nagar Part 4, New Delhi 110024.

Target domain: **bracesdelhi.com**

Built from the approved design canvas. No build step, no dependencies — plain HTML,
inline CSS and seven images. Upload the contents of this repository to the web root.

---

## Pages

| URL | Source artboard | Notes |
| --- | --- | --- |
| `/` | Home | LocalBusiness schema, sticky mobile call bar |
| `/treatments.html` | Treatments hub | |
| `/clear-aligners.html` | Treatment detail | **Template** — duplicate for each treatment |
| `/fees.html` | Fees | Figures are indicative, not Dr Verma's — see below |
| `/about.html` | About Dr Verma | |
| `/clinic.html` | The clinic | |
| `/international-patients.html` | International patients | |
| `/what-to-expect.html` | What to expect | |
| `/first-visit.html` | Your first visit | |
| `/faqs.html` | FAQs | |
| `/guides.html` | Guides index | |
| `/guides/aligners-or-braces.html` | Guide article | **Template** — duplicate per article |
| `/contact.html` | Book an appointment | |
| `/privacy.html` | Legal template | Needs drafting + legal review |
| `/terms.html` | Legal template | Placeholder notice in place |
| `/medical-disclaimer.html` | Legal template | Placeholder notice in place |
| `/lp/clear-aligners.html` | Ad landing page | **noindex**, no nav, one offer |
| `/404.html` | — | Configure your host to serve this |

Also included: `sitemap.xml`, `robots.txt` (disallows `/lp/`), `favicon.svg`, `.nojekyll`.

The mobile homepage artboard was not shipped as a separate page. The site is responsive,
and the sticky call bar from that artboard is built into `/` below 760px.

---

## Before launch — content placeholders

Every token below is live in the HTML and will display to visitors as written.
Search and replace across the repo.

| Token | Count | What it needs |
| --- | --- | --- |
| `[YOUR DCI NUMBER]` | 19 | Dental Council registration number — a regulatory identifier, do not guess |
| `[YOUR EMAIL]` | 6 | Clinic email address |
| `[YOUR YEARS]` | 4 | Years Dr Verma has practised in Lajpat Nagar |
| `[DATE]` | 4 | Last-reviewed date on legal and guide pages |
| `[YOUR UNIVERSITY]` | 3 | Where the BDS/MDS were taken |
| `[YOUR PERIOD]` | 3 | Retention / warranty period |
| `[YOUR ANALYTICS]` | 3 | Analytics provider named in the privacy policy |
| `[YOUR PARKING DETAIL]` | 2 | Parking situation at the clinic |
| `[YEAR]` | 2 | Copyright year |
| `[YOUR WHITENING SYSTEM]` | 1 | Whitening system used |
| `[YOUR NEW EMAIL]` | 1 | Email after the domain move |
| `[YOUR MEMBERSHIPS]` | 1 | Professional memberships |
| `[YOUR INTRAORAL SCANNER]` | 1 | Scanner make and model |

**Fees are indicative South Delhi market figures, not Dr Verma's.** They were added as
placeholders during design. Replace every figure on `/fees.html` and in the at-a-glance
blocks on treatment pages before the site goes live.

**Photography is stock.** All seven images in `/assets/` are placeholders. The doctor
portrait in particular must be replaced with a real photograph of Dr Verma before launch.

---

## Regulatory note

The page content was written against the National Dental Commission advisory of
14 October 2026 applying clauses 8.1–8.3 of the Revised Dentists (Code of Ethics)
Regulations, 2014 to online marketing. Accordingly the site carries:

- no patient testimonials and no before-and-after photographs
- no superlative claims ("best", "top", "No. 1")
- no `Review` or `AggregateRating` schema — the JSON-LD on the homepage is
  `Dentist` only, deliberately
- treatment imagery using clinical models rather than patients' mouths

Keep these constraints when adding content. A qualified legal review is still
outstanding and should happen before launch.

---

## Deploying to bracesdelhi.com

The domain is registered at GoDaddy, paid to 5 January 2028, currently pointed at
Hostinger parking nameservers (`ns1/ns2.dns-parking.com`), which is why nothing
loads there today.

1. **Lift the GoDaddy domain lock first.** All four client statuses are set, including
   `clientUpdateProhibited`, which blocks nameserver edits until removed.
2. **Record the existing DNS zone before repointing — MX records especially.** Any live
   mailbox on `info@bracesdelhi.com` dies silently if MX is not recreated on the new host.
3. Point the nameservers at the new host, or move DNS to Cloudflare.
4. Upload the repository contents to the web root.
5. Issue SSL once DNS has propagated, and force HTTPS.
6. Set `/404.html` as the error document.
7. Confirm the Google Business Profile website field still reads `bracesdelhi.com`.

`sitemap.xml` and the `canonical` tags hardcode `https://bracesdelhi.com`. If the site
is deployed anywhere else, update both.
