#!/usr/bin/env python3
"""Convert the approved design-canvas artboards into a deployable static site."""
import json, os, re, shutil, sys

SRC = "/home/claude/build-src"
OUT = "/home/claude/dental-braces"

SITE = "https://bracesdelhi.com"
BRAND = "Braces Dental Centre"
PHONE_E164 = "+917836000032"
ADDR_STREET = "Shop 24, Guru Nanak Market, Lajpat Nagar Part 4"
ADDR_CITY = "New Delhi"
ADDR_ZIP = "110024"

# blob id -> local image file
ASSETS = {
    "f0cb689e33712f20417d99e13200c8e5": "reception.jpg",
    "ba3a368247c5ec70bab1a228b602c4ba": "clear-aligners.jpg",
    "cf67eba5990dd9ef23436700aba988a3": "cosmetic-dentistry.jpg",
    "7e64acf3674b6d006ec0c612553bd777": "braces.jpg",
    "c0b7682e8283c58159ba0abcbbea8e5f": "treatment-room.jpg",
    # mapped so the block can be found and removed; deliberately not copied
    "617267e219a7452d7bbdb53369519a31": "dentist-portrait.jpg",
    "6f5b56017d9d77894b6bfc217b40638f": "dental-implants.jpg",
}
ASSET_SRC = {
    "reception.jpg": "/home/claude/imgs/hero.jpg",
    "clear-aligners.jpg": "/home/claude/imgs/aligners2.jpg",
    "cosmetic-dentistry.jpg": "/home/claude/imgs/cosmetic2.jpg",
    "braces.jpg": "/home/claude/imgs/braces2.jpg",
    "treatment-room.jpg": "/home/claude/imgs/room.jpg",
    "dental-implants.jpg": "/home/claude/imgs/implants2.jpg",
}

# source artboard -> output file
ROUTES = {
    "Main.dc.html": "index.html",
    "Treatments.dc.html": "treatments.html",
    "Aligners.dc.html": "clear-aligners.html",
    "Fees.dc.html": "fees.html",
    "About.dc.html": "about.html",
    "Clinic.dc.html": "clinic.html",
    "International.dc.html": "international-patients.html",
    "Expect.dc.html": "what-to-expect.html",
    "FirstVisit.dc.html": "first-visit.html",
    "Faqs.dc.html": "faqs.html",
    "Blog.dc.html": "guides.html",
    "BlogPost.dc.html": "guides/aligners-or-braces.html",
    "Contact.dc.html": "contact.html",
    "Legal.dc.html": "privacy.html",
    "Landing.dc.html": "lp/clear-aligners.html",
}

# output file -> (title, meta description, indexable)
META = {
    "index.html": (
        f"{BRAND} — Orthodontics &amp; Implant Dentistry in Lajpat Nagar, New Delhi",
        "Braces, clear aligners and dental implants in Lajpat Nagar, New Delhi. "
        "Dr Rakesh Verma, BDS, MDS (Orthodontics). Every treatment starts with a diagnosis "
        "you understand and a written plan you agree to.", True),
    "treatments.html": (
        f"Treatments — {BRAND}",
        "Treatments at Braces Dental Centre, Lajpat Nagar: fixed braces, clear aligners, "
        "dental implants, and general and cosmetic dentistry.", True),
    "clear-aligners.html": (
        f"Clear aligners — {BRAND}",
        "Clear aligner treatment in Lajpat Nagar, New Delhi: how it works, who it suits, "
        "how long it takes and what it costs.", True),
    "fees.html": (
        f"Treatment fees — {BRAND}",
        "Indicative fee ranges for braces, clear aligners and implants at Braces Dental "
        "Centre, Lajpat Nagar, New Delhi.", True),
    "about.html": (
        f"About Dr Rakesh Verma — {BRAND}",
        "Dr Rakesh Verma, BDS, MDS (Orthodontics), practising in Lajpat Nagar, New Delhi.", True),
    "clinic.html": (
        f"The clinic — {BRAND}",
        "The Braces Dental Centre clinic at Guru Nanak Market, Lajpat Nagar Part 4 — "
        "facilities, equipment, and how to find us from Moolchand Metro.", True),
    "international-patients.html": (
        f"International patients — {BRAND}",
        "Information for patients travelling to Braces Dental Centre in New Delhi from "
        "outside India: planning, scheduling and what to expect.", True),
    "what-to-expect.html": (
        f"What to expect — {BRAND}",
        "Each stage of orthodontic treatment at Braces Dental Centre, from first "
        "consultation through to retention.", True),
    "first-visit.html": (
        f"Your first visit — {BRAND}",
        "What happens at your first appointment at Braces Dental Centre, Lajpat Nagar — "
        "what to bring and how long it takes.", True),
    "faqs.html": (
        f"FAQs — {BRAND}",
        "Common questions about braces, clear aligners, implants, fees, appointments "
        "and getting to the clinic.", True),
    "guides.html": (
        f"Guides — {BRAND}",
        "Guides on braces, clear aligners and dental treatment, written and reviewed "
        "by Dr Rakesh Verma.", True),
    "guides/aligners-or-braces.html": (
        f"Aligners or braces? An honest comparison — {BRAND}",
        "How clear aligners and fixed braces compare on cost, treatment time, "
        "appearance and the kinds of case each one suits.", True),
    "contact.html": (
        f"Book an appointment — {BRAND}",
        "Book an appointment at Braces Dental Centre, Lajpat Nagar, New Delhi. "
        "Call, WhatsApp or request a callback.", True),
    "privacy.html": (f"Privacy policy — {BRAND}",
                     "How Braces Dental Centre handles personal information.", True),
    "terms.html": (f"Terms of use — {BRAND}",
                   "Terms of use for the Braces Dental Centre website.", True),
    "medical-disclaimer.html": (f"Medical disclaimer — {BRAND}",
                                "Medical disclaimer for information published on this site.", True),
    "lp/clear-aligners.html": (
        f"Clear aligners in South Delhi — {BRAND}",
        "Clear aligner consultations in Lajpat Nagar, South Delhi.", False),
}

# footer links in the design all point at the homepage; remap them by their label
LABEL_MAP = {
    "braces": "treatments.html",
    "clear aligners": "clear-aligners.html",
    "dental implants": "treatments.html",
    "general & cosmetic": "treatments.html",
    "general and cosmetic": "treatments.html",
    "treatments": "treatments.html",
    "about dr verma": "about.html",
    "about": "about.html",
    "fees": "fees.html",
    "what to expect": "what-to-expect.html",
    "your first visit": "first-visit.html",
    "first visit": "first-visit.html",
    "visit us": "clinic.html",
    "the clinic": "clinic.html",
    "faqs": "faqs.html",
    "guides": "guides.html",
    "international patients": "international-patients.html",
    "book an appointment": "contact.html",
    "contact": "contact.html",
    "privacy policy": "privacy.html",
    "terms": "terms.html",
    "medical disclaimer": "medical-disclaimer.html",
}


def rel(from_page, target):
    """Relative href from one output page to another output path."""
    depth = from_page.count("/")
    return ("../" * depth) + target


def extract(src_name):
    raw = open(os.path.join(SRC, src_name), encoding="utf-8").read()
    helmet = raw.split("<helmet>")[1].split("</helmet>")[0]
    body = raw.split("</helmet>")[1].split("</x-dc>")[0]
    styles = "\n".join(
        m.group(0) for m in re.finditer(r"<style>.*?</style>", helmet, re.S))
    return styles, body


def remap_footer(body, page):
    """Inside <footer>, rewrite the placeholder homepage links using their text."""
    def fix_footer(fm):
        chunk = fm.group(0)

        def fix_a(am):
            whole, label = am.group(0), re.sub(r"<[^>]+>", "", am.group(2))
            label = label.replace("&amp;", "&").strip().lower()
            target = LABEL_MAP.get(label)
            if not target:
                return whole
            return re.sub(r'href="[A-Za-z]+\.dc\.html"',
                          'href="%s"' % rel(page, target), whole, count=1)

        return re.sub(r'(<a href="[A-Za-z]+\.dc\.html"[^>]*>)(.*?)</a>',
                      fix_a, chunk, flags=re.S)

    return re.sub(r"<footer\b.*?</footer>", fix_footer, body, flags=re.S)


def rewrite_links(body, page):
    body = remap_footer(body, page)
    for src_name, target in ROUTES.items():
        if target.startswith("lp/"):
            continue  # ad landing page is never linked from the site
        body = body.replace('href="%s"' % src_name,
                            'href="%s"' % rel(page, target))
    for blob, fname in ASSETS.items():
        body = body.replace("/_blob/%s" % blob,
                            rel(page, "assets/%s" % fname))
    return body


SCHEMA = json.dumps({
    "@context": "https://schema.org",
    "@type": "Dentist",
    "name": BRAND,
    "url": SITE + "/",
    "telephone": PHONE_E164,
    "address": {"@type": "PostalAddress", "streetAddress": ADDR_STREET,
                "addressLocality": ADDR_CITY, "postalCode": ADDR_ZIP,
                "addressRegion": "Delhi", "addressCountry": "IN"},
    "openingHoursSpecification": [{
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday",
                      "Friday", "Saturday", "Sunday"],
        "opens": "10:00", "closes": "20:00"}],
    "medicalSpecialty": "Orthodontic",
}, indent=2)

# The artboards are fixed-width, so headline sizes are tuned for 1440px. These are the
# type sizes from the approved mobile artboard, applied below 760px. !important is
# needed because the design sets font-size inline on each heading.
RESPONSIVE = """
<style>
@media (max-width:760px){
  h1{font-size:34px !important;line-height:1.12 !important}
  h2{font-size:26px !important;line-height:1.18 !important}
  h3{font-size:19px !important}
  header nav{padding:14px 20px !important;gap:10px 18px !important}
  header nav a{font-size:14px !important}
  header nav a[href$="contact.html"],header nav a[href="#book"]{padding:10px 18px !important}
  img{max-width:100%}
}
@media (max-width:440px){
  h1{font-size:30px !important}
  h2{font-size:23px !important}
}
</style>
"""

STICKY_BAR = """
<style>
#m-callbar{display:none}
@media (max-width:760px){
  #m-callbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:60;gap:10px;
    background:#FAF7F2;border-top:1px solid #E4DCCE;padding:10px 14px;
    box-shadow:0 -2px 12px rgba(34,33,30,.06)}
  #m-callbar a{flex:1 1 0;text-align:center;font-size:15px;font-weight:600;
    padding:14px 10px;border-radius:999px}
  body{padding-bottom:78px}
}
</style>
<div id="m-callbar">
  <a href="tel:+917836000032" style="background:#A2552C;color:#fff">Call the clinic</a>
  <a href="https://wa.me/917836000032" rel="noopener"
     style="border:1.5px solid #CFC4B2;color:#22211E">WhatsApp</a>
</div>
"""


def build_page(page, styles, body, title, desc, indexable, schema=False, sticky=False):
    canonical = SITE + "/" + ("" if page == "index.html" else page)
    robots = ("index,follow" if indexable
              else "noindex,nofollow")
    head = [
        '<!doctype html>', '<html lang="en">', '<head>',
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<title>%s</title>' % title,
        '<meta name="description" content="%s">' % desc,
        '<meta name="robots" content="%s">' % robots,
        '<link rel="canonical" href="%s">' % canonical,
        '<link rel="icon" href="%s" type="image/svg+xml">' % rel(page, "favicon.svg"),
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="%s">' % BRAND,
        '<meta property="og:title" content="%s">' % title,
        '<meta property="og:description" content="%s">' % desc,
        '<meta property="og:url" content="%s">' % canonical,
        '<meta property="og:image" content="%s/assets/reception.jpg">' % SITE,
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="theme-color" content="#FAF7F2">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;'
        '9..144,500;9..144,600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">',
        styles,
        RESPONSIVE,
    ]
    if schema:
        head.append('<script type="application/ld+json">%s</script>' % SCHEMA)
    head += ['</head>', '<body>']
    tail = [STICKY_BAR if sticky else "", '</body>', '</html>']
    dest = os.path.join(OUT, page)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write("\n".join(head) + "\n" + body + "\n".join(tail) + "\n")
    return dest


def replace_div_contents(html, marker, new_inner):
    """Swap the inner HTML of the first <div ...marker...>, matching nested divs."""
    m = re.search(r"<div[^>]*%s[^>]*>" % re.escape(marker), html)
    if not m:
        raise SystemExit("legal template: no div matching %s" % marker)
    start = m.end()
    depth, i = 1, start
    tag = re.compile(r"<(/?)div\b", re.I)
    while depth and i < len(html):
        t = tag.search(html, i)
        if not t:
            raise SystemExit("legal template: unbalanced divs")
        depth += -1 if t.group(1) else 1
        i = t.end()
    end = html.rfind("<", 0, i)
    return html[:start] + new_inner + html[end:]


def legal_variant(page, heading, intro):
    """Terms and Medical disclaimer reuse the Legal chrome; content awaits review."""
    styles, body = extract("Legal.dc.html")
    body = rewrite_links(body, page)
    # Rename the page above the footer only — the footer carries a real
    # "Privacy policy" link whose label must survive.
    head_part, sep, foot_part = body.partition("<footer")
    head_part = head_part.replace("Privacy policy", heading)
    body = head_part + sep + foot_part
    notice = (
        '<div style="background:#F6EBE2;border-left:3px solid #A2552C;'
        'border-radius:0 14px 14px 0;padding:24px 26px;margin-bottom:8px">'
        '<p style="font-size:15px;line-height:1.7;color:#514C44">'
        '<strong>This page still needs drafting and a lawyer&rsquo;s review.</strong> '
        + intro + '</p></div>')
    body = replace_div_contents(body, 'class="doc"', notice)
    t, d, i = META[page]
    return build_page(page, styles, body, t, d, i)


def main():
    if os.path.isdir(OUT):
        for entry in os.listdir(OUT):
            if entry == ".git":
                continue
            p = os.path.join(OUT, entry)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    for name, source in ASSET_SRC.items():
        shutil.copy2(source, os.path.join(OUT, "assets", name))

    built = []
    for src_name, page in ROUTES.items():
        styles, body = extract(src_name)
        body = rewrite_links(body, page)
        t, d, i = META[page]
        built.append(build_page(page, styles, body, t, d, i,
                                schema=(page == "index.html"),
                                sticky=(page == "index.html")))
    built.append(legal_variant(
        "terms.html", "Terms of use",
        "The terms governing use of this website have not been published yet."))
    built.append(legal_variant(
        "medical-disclaimer.html", "Medical disclaimer",
        "The full medical disclaimer has not been published yet. Information on this "
        "site is general and factual; it is not a diagnosis and does not replace a "
        "consultation."))
    print("built %d pages" % len(built))
    for p in sorted(built):
        print("  ", os.path.relpath(p, OUT))


if __name__ == "__main__":
    main()
