#!/usr/bin/env python3
"""Strip everything we cannot substantiate from the built site.

Run after build.py. Three classes of removal:
  1. bracket placeholder tokens  -> rewrite the sentence, or drop the card/row
  2. invented rupee fee figures  -> "On assessment"
  3. stock portrait presented as Dr Verma, and pages announcing they are unfinished
"""
import os, re, sys, glob

OUT = "/home/claude/dental-braces"
TOKEN = re.compile(r"\[(?:YOUR|CONFIRM|DATE|YEAR|TODO|TBD|ADD|INSERT)\b[^\]]{0,400}\]"
                   r"|\[[A-Z][A-Za-z0-9 ._/-]{2,40}\]")
MONEY = re.compile(r"₹\s*[\d,]+(?:\s*[–—-]\s*(?:₹\s*)?[\d,]+)?")


def drop_enclosing(html, needle, tag="div"):
    """Remove the innermost balanced <tag> that contains `needle`."""
    idx = html.find(needle)
    if idx == -1:
        return html, False
    opens = [m.start() for m in re.finditer(r"<%s\b" % tag, html) if m.start() < idx]
    for start in reversed(opens):                      # innermost first
        depth, i = 0, start
        step = re.compile(r"<(/?)%s\b" % tag, re.I)
        while i < len(html):
            m = step.search(html, i)
            if not m:
                break
            depth += -1 if m.group(1) else 1
            i = m.end()
            if depth == 0:
                end = html.find(">", i) + 1
                if start < idx < end:
                    return html[:start] + html[end:], True
                break
    return html, False


# (page or None for all, find, replace)  -- applied in order, before any dropping
REWRITES = [
    # --- registration / credentials we do not hold -------------------------
    (None, " · DCI Reg. [YOUR DCI NUMBER]", ""),
    (None, " &middot; DCI Reg. [YOUR DCI NUMBER]", ""),
    # --- years in practice --------------------------------------------------
    (None, "has practised in Lajpat Nagar for [YOUR YEARS] years",
           "practises in Lajpat Nagar"),
    (None, "In practice in Lajpat Nagar for [YOUR YEARS] years, treating the same "
           "families across generations.",
           "In practice in Lajpat Nagar, treating whole families."),
    # --- dates we cannot assert --------------------------------------------
    (None, " · Reviewed [DATE]", ""),
    (None, " &middot; Reviewed [DATE]", ""),
    (None, "Last updated [DATE]", ""),
    # --- university / graduation year: drop the line, keep the degree ------
    ("about.html", "[YOUR UNIVERSITY], [YEAR]", ""),
    # --- email we do not have ----------------------------------------------
    ("privacy.html",
     "Write to [YOUR EMAIL] or call the clinic and it will be actioned, not argued about.",
     "Call the clinic and it will be actioned, not argued about."),
    ("privacy.html", " Email [YOUR EMAIL].", ""),
    ("privacy.html", "Email [YOUR EMAIL].", ""),
    # --- retention period ----------------------------------------------------
    ("privacy.html",
     "Enquiries that do not become appointments are deleted after [YOUR PERIOD].",
     "Enquiries that do not become appointments are deleted once they are no "
     "longer needed."),
    # --- analytics: none is installed, so say that ---------------------------
    ("privacy.html",
     "This site uses [YOUR ANALYTICS] to count visits and understand which pages "
     "are useful. [CONFIRM whether advertising cookies are used — if Google Ads "
     "remarketing is enabled, it must be disclosed here and a consent banner is "
     "required.]",
     "This site does not currently set analytics or advertising cookies. If that "
     "changes, this page will be updated before the change goes live, and any "
     "consent required will be asked for at that point."),
    # --- parking --------------------------------------------------------------
    ("faqs.html",
     "[YOUR PARKING DETAIL]. Most patients come by metro",
     "Most patients come by metro"),
    # --- medical disclaimer inherited the privacy page's standfirst ----------
    ("medical-disclaimer.html",
     "How this clinic handles the personal information you give us, written to be "
     "read rather than to be skipped.",
     "What the information on this website is, and what it is not."),
]

# Copy that the price removal turned into a false statement. Applied after
# MONEY substitution, so these match the post-substitution text.
AFTER_MONEY = [
    ("fees.html", "Every price, published", "What treatment costs"),
    ("fees.html",
     "Most Delhi clinics will not quote until you are in the chair. These are "
     "honest ranges, published so you can plan before you visit. Your exact figure "
     "is confirmed in writing after the consultation and does not change afterwards.",
     "What a treatment costs depends on what your teeth actually need, so it is "
     "quoted after an examination rather than guessed at beforehand. You leave the "
     "consultation with the figure in writing."),
    ("fees.html",
     "Prices shown are indicative ranges for planning and are not a quotation.",
     "Figures are given in writing after an examination."),
    (None, "From On assessment", "On assessment"),
    (None, "from On assessment", "on assessment"),
    (None, "On assessment+", "On assessment"),
    ("index.html", "Prices published, not quoted on the phone",
     "Quoted in writing after an examination"),
    ("index.html", "Ranges, because the right number depends on your teeth.",
     "The right number depends on your teeth, so it follows the diagnosis."),
    ("guides/aligners-or-braces.html",
     "In Delhi, metal braces start around On assessment and aligners around "
     "On assessment for a comparable case.",
     "In Delhi, aligners generally cost appreciably more than metal braces for a "
     "comparable case."),
    # registration card was removed, so this claim no longer holds
    ("about.html",
     "Registration details are published so that any patient can verify them "
     "independently with the state dental council",
     "Qualifications can be verified with the state dental council"),
]

# Real, factual disclaimer text — no invented commitments.
DISCLAIMER = """<h2>General information, not advice for your case</h2>
<p>Everything on this website describes dental treatment in general terms. It is
not a diagnosis, not a treatment plan, and not a substitute for being examined.
Two people with what looks like the same problem often need different treatment,
and that can only be established in person.</p>
<h2>No clinical relationship is created by reading this</h2>
<p>Reading these pages, or sending an enquiry through them, does not make you a
patient of this clinic. A clinical relationship begins at a consultation, once
Dr Verma has examined you and you have agreed a plan.</p>
<h2>Treatment outcomes vary</h2>
<p>Where this site describes how a treatment usually works or roughly how long it
takes, those are general ranges. Your own result depends on your teeth, your
bone, your age, your oral hygiene and how closely the plan is followed. Nothing
here is a promise of a particular outcome.</p>
<h2>If something is urgent</h2>
<p>Do not wait on an online enquiry if you have severe pain, swelling that is
spreading, bleeding that will not stop, or an injury to the face or jaw. Call the
clinic on 078360 00032, and if it is out of hours go to a hospital emergency
department.</p>
<h2>Keeping this site accurate</h2>
<p>These pages are reviewed as treatments and practice change. If you spot
something that looks wrong or out of date, please tell us and it will be
corrected.</p>"""


# The forms have no action and no backend. On a static host they silently do
# nothing, which on a lead-generation site means paid clicks that cannot convert.
# Until there is a mail handler and an address to send to, hand off to WhatsApp.
FORM_SCRIPT = """
<script>
(function(){
  var WA = "917836000032";
  document.querySelectorAll("form").forEach(function(f){
    f.addEventListener("submit", function(e){
      e.preventDefault();
      var parts = [], lastLabel = "";
      f.querySelectorAll("label,input,select,textarea").forEach(function(el){
        var tag = el.tagName.toLowerCase();
        if (tag === "label"){ lastLabel = (el.textContent||"").trim(); return; }
        var name = "";
        if (el.id){
          var l = f.querySelector('label[for="' + el.id + '"]');
          if (l) name = (l.textContent||"").trim();
        }
        if (!name) name = lastLabel || el.getAttribute("placeholder") || "";
        var v = (el.value||"").trim();
        if (v) parts.push(name.replace(/\\s+/g," ") + ": " + v);
      });
      if (!parts.length){
        var first = f.querySelector("input");
        if (first) first.focus();
        return;
      }
      var text = "Appointment request from the website\\n\\n" + parts.join("\\n");
      window.open("https://wa.me/" + WA + "?text=" + encodeURIComponent(text),
                  "_blank", "noopener");
    });
  });
})();
</script>
"""

FORM_NOTE = ('<span style="font-size:13px;line-height:1.6;color:#6B6358">'
             'Opens WhatsApp with your details filled in, so you can send them to '
             'the clinic. Prefer to talk? Call 078360&nbsp;00032.</span>')

# Guide titles listed on the site that have not been written.
UNWRITTEN_GUIDES = [
    "What orthodontic treatment really costs in Delhi",
    "What orthodontic treatment costs in Delhi",
    "When should a child first see an orthodontist",
    "Caring for retainers so you never need braces",
    "Caring for retainers after treatment",
    "What you can and cannot eat with braces",
    "Implant, bridge or denture: how the choice is made",
    "Are adults too old for braces?",
]


def unlink_card(html, title):
    """Make a card for an unwritten guide non-clickable and label it honestly."""
    changed = False
    while True:
        i = html.find(title)
        if i == -1:
            return html, changed
        a = html.rfind("<a ", 0, i)
        if a == -1:
            return html, changed
        end = html.find("</a>", i)
        if end == -1:
            return html, changed
        end += 4
        chunk = html[a:end]
        if 'href=' not in chunk:
            return html, changed            # already unlinked
        new = re.sub(r'\shref="[^"]*"', "", chunk, count=1)
        new = new.replace("Read →", "Coming soon").replace("Read&nbsp;→", "Coming soon")
        new = new.replace("Read the guide →", "Coming soon")
        html = html[:a] + new + html[end:]
        changed = True


def clean(path):
    rel = os.path.relpath(path, OUT)
    t = open(path, encoding="utf-8").read()
    notes = []

    for page, find, repl in REWRITES:
        if page in (None, rel) and find in t:
            t = t.replace(find, repl)

    # medical disclaimer: replace the placeholder notice with real content
    if rel == "medical-disclaimer.html":
        m = re.search(r'<div class="doc"[^>]*>', t)
        if m:
            start = m.end()
            end = t.find("</div>", t.find("</div>", start) + 1)
            t = t[:start] + DISCLAIMER + t[t.find("</div>", start):]
            notes.append("wrote real disclaimer content")

    # any token still standing: drop the card/row that holds it
    guard = 0
    while TOKEN.search(t) and guard < 60:
        tok = TOKEN.search(t).group(0)
        t2, done = drop_enclosing(t, tok, "div")
        if not done:
            t2, done = drop_enclosing(t, tok, "li")
        if not done:
            t2 = t.replace(tok, "")
            notes.append("stripped bare token %s" % tok)
        else:
            notes.append("dropped block holding %s" % tok)
        t, guard = t2, guard + 1

    # invented prices -> honest framing
    n_money = len(MONEY.findall(t))
    if n_money:
        t = MONEY.sub("On assessment", t)
        t = t.replace("On assessment – On assessment", "On assessment")
        t = t.replace("Treatments over On assessment can be paid monthly across the "
                      "treatment period",
                      "Longer courses of treatment can be paid monthly across the "
                      "treatment period")
        t = t.replace("Thirty minutes, On assessment, and you leave with a plan, a "
                      "timeline and a price that does not move",
                      "Thirty minutes, and you leave with a plan, a timeline and a "
                      "written price")
        t = t.replace("and you leave with a plan, a timeline and a price that does "
                      "not move",
                      "and you leave with a plan, a timeline and a written price")
        notes.append("replaced %d price figures" % n_money)

    for page, find, repl in AFTER_MONEY:
        if page in (None, rel) and find in t:
            t = t.replace(find, repl)
            notes.append("fixed falsified copy")

    # stock portrait presented as Dr Verma
    if "dentist-portrait.jpg" in t:
        before = t
        t, _ = drop_enclosing(t, "dentist-portrait.jpg", "div")
        if t != before:
            notes.append("removed stock portrait block")

    # unwritten guides must not look like published articles
    for title in UNWRITTEN_GUIDES:
        t, did = unlink_card(t, title)
        if did:
            notes.append("unlinked unwritten guide")

    # make the dead forms actually reach the clinic
    if "<form" in t and "wa.me/\" + WA" not in t:
        t = t.replace('<button type="submit"', '<button type="submit"', 1)
        # caption under each submit button
        t = re.sub(r'(<button type="submit".*?</button>)',
                   lambda m: m.group(1) + FORM_NOTE, t, count=3, flags=re.S)
        t = t.replace("</body>", FORM_SCRIPT + "</body>")
        notes.append("wired forms to WhatsApp")

    open(path, "w", encoding="utf-8").write(t)
    return rel, notes


def main():
    # terms.html: we cannot invent terms of use — remove the page and its links
    terms = os.path.join(OUT, "terms.html")
    if os.path.exists(terms):
        os.remove(terms)
        print("removed terms.html (cannot be written without instruction)")
    for p in glob.glob(os.path.join(OUT, "**/*.html"), recursive=True):
        t = open(p, encoding="utf-8").read()
        t2 = re.sub(r'<a href="(?:\.\./)*terms\.html"[^>]*>.*?</a>', "", t, flags=re.S)
        if t2 != t:
            open(p, "w", encoding="utf-8").write(t2)

    for p in sorted(glob.glob(os.path.join(OUT, "**/*.html"), recursive=True)):
        rel, notes = clean(p)
        if notes:
            print("%-32s %s" % (rel, "; ".join(notes)))

    # verify
    left = {}
    for p in glob.glob(os.path.join(OUT, "**/*.html"), recursive=True):
        t = open(p, encoding="utf-8").read()
        for tok in TOKEN.findall(t):
            left.setdefault(tok, []).append(os.path.relpath(p, OUT))
        for amt in MONEY.findall(t):
            left.setdefault(amt, []).append(os.path.relpath(p, OUT))
    print("\nremaining tokens/prices:", left if left else "none")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
