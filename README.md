# Braces Dental Centre — website

Static site for **Braces Dental Centre**, Dr Rakesh Verma, BDS, MDS (Orthodontics) —
Shop 24, Guru Nanak Market, Lajpat Nagar Part 4, New Delhi 110024. Phone 078360 00032.

Target domain: **bracesdelhi.com**

No build step, no dependencies — plain HTML, inline CSS and six images. Upload the
contents of this repository to the web root.

---

## Pages

| URL | Notes |
| --- | --- |
| `/` | LocalBusiness (`Dentist`) schema, sticky mobile call bar |
| `/treatments.html` | Hub. Braces and implants currently point here — no detail pages yet |
| `/clear-aligners.html` | Treatment detail **template** — duplicate per treatment |
| `/fees.html` | Figures removed; see below |
| `/about.html` | |
| `/clinic.html` | |
| `/international-patients.html` | |
| `/what-to-expect.html` | |
| `/first-visit.html` | |
| `/faqs.html` | |
| `/guides.html` | Lists a planned content set; says so on the page |
| `/guides/aligners-or-braces.html` | Guide **template** — duplicate per article |
| `/contact.html` | |
| `/privacy.html` | Real content |
| `/medical-disclaimer.html` | Real content |
| `/lp/clear-aligners.html` | **noindex**, ad landing page, no nav |
| `/404.html` | Configure your host to serve this |

Plus `sitemap.xml`, `robots.txt` (disallows `/lp/`), `favicon.svg`, `.nojekyll`.

The site is responsive; the mobile artboard's sticky call bar appears below 760px.

---

## What was removed before launch, and why

Everything that could not be substantiated was taken out rather than shipped as a
visible placeholder or an invented figure.

| Removed | Where | To restore |
| --- | --- | --- |
| **All fee figures** (52 of them) | fees, treatments, home, aligners, landing page | Replace `On assessment` with real figures |
| DCI registration number | footer of every page, About, home | See the note below — this one may be mandatory |
| Years in practice | home, About, landing page | Reinstate the sentences |
| University and graduation year | About credentials cards | |
| Professional memberships | About | |
| Clinic email address | Privacy, Contact | |
| Parking details | Clinic, FAQs | |
| Equipment names (OPG/CBCT, intraoral scanner, whitening system) | Clinic | |
| Step-free access claim | Clinic | |
| "Practical help" block (hotel, airport pickup, treatment letters, international payment) | International patients | Confirm which are actually offered |
| Analytics disclosure | Privacy — now states no analytics are set | Update **before** adding GA4 or Ads remarketing |
| Last-reviewed dates | Legal and guide pages | |
| Stock portrait presented as Dr Verma | home, About | Replace with a real photograph |
| `terms.html` | whole page + footer link | Needs drafting; cannot be invented |

**The fees were not Dr Verma's.** They were indicative South Delhi market figures
added during design, and the page framing claimed they were his published prices.
Every figure now reads "On assessment" and the copy was rewritten to match.

**The DCI registration number may be legally required.** Clause 8.2 of the Dentists
(Code of Ethics) Regulations is generally read as requiring a practice website to
carry the registration number. It was removed because inventing a regulatory
identifier is worse than omitting one, but get it from Dr Verma and put it back —
footer of every page and the About credentials block.

**Photography is still stock.** The five remaining images in `/assets/` are
placeholder clinic and treatment-model shots. They make no specific false claim,
unlike the portrait, but should be replaced with real photographs of the clinic.

---

## Regulatory position

Written against the National Dental Commission advisory of 14 October 2026 applying
clauses 8.1–8.3 of the Revised Dentists (Code of Ethics) Regulations, 2014 to online
marketing. The site carries:

- no patient testimonials and no before-and-after photographs
- no superlative claims ("best", "top", "No. 1")
- no `Review` or `AggregateRating` schema — the JSON-LD is `Dentist` only
- treatment imagery using clinical models, not patients' mouths
- the Google rating stated factually with a link out, rather than reviews reprinted

Keep these constraints when adding content. A qualified legal review is still
outstanding.

---

## Deploying to bracesdelhi.com

The domain is at GoDaddy, paid to 5 January 2028, currently on Hostinger parking
nameservers (`ns1/ns2.dns-parking.com`), which is why nothing loads there today.

1. **Lift the GoDaddy domain lock first.** All four client statuses are set, including
   `clientUpdateProhibited`, which blocks nameserver edits until removed.
2. **Record the existing DNS zone before repointing — MX records especially.** Any
   live mailbox on `info@bracesdelhi.com` dies silently if MX is not recreated.
3. Point the nameservers at the host, or move DNS to Cloudflare.
4. Upload the repository contents to the web root.
5. Issue SSL once DNS has propagated, and force HTTPS.
6. Set `/404.html` as the error document.
7. Confirm the Google Business Profile website field still reads `bracesdelhi.com`.

`sitemap.xml` and the `canonical` tags hardcode `https://bracesdelhi.com`. If the
site is deployed anywhere else, update both.

### Rebuilding from the design

The pages are generated from the design canvas, not hand-edited:

```
python3 build.py      # artboards -> HTML
python3 cleanup.py    # strip unsubstantiated content
```

Edits made directly to the HTML will be lost on the next build. Either change the
design canvas, or retire the build scripts once content is final.
