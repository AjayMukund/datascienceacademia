"""
build.py — static site generator for Data Science Academia (GitHub Pages).

    python tools/build.py

Reads:   src/pages/*.html            → root pages (index, courses, about, …)
         src/templates/detail-*.html → one static page per course / programme / blog post / Code Champs level
         content/*-data.js           → content (courses-data.js, programmes-data.js, blog-data.js,
                                       cc-levels-data.js, projects-data.js, testimonials-data.js)
         assets/img/manifest.json    → image sizes (from tools/optimize_images.py)
Writes:  *.html, courses/*.html, programmes/*.html, blog/*.html, codechamps/*.html,
         legacy redirect shims (course.html, programme.html, blog-post.html, cc-level.html),
         sitemap.xml, robots.txt

Requires: jinja2, json5  (pip install -r tools/requirements.txt)
"""
from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import jinja2

sys.path.insert(0, str(Path(__file__).resolve().parent))
from icons import replace_emoji  # noqa: E402  (emoji → outline SVG icons)
from lastmod import page_lastmod, save as save_lastmod  # noqa: E402  (honest sitemap lastmod)
from markupsafe import Markup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jsdata import load_all  # noqa: E402
import faqs  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
TODAY = dt.date.today().isoformat()

# ── Site configuration (single source of truth for contact details & URLs) ──
SITE = {
    "name": "Data Science Academia",
    # Flip to True once the Private Limited company is incorporated (MCA certificate issued):
    # the header, footer, copyright and JSON-LD legal name all follow this one flag.
    "incorporated": False,
    "short": "DSA",
    # Public base URL — change this once when moving to a custom domain.
    "url": "https://datascienceacademia.in",
    "tagline": "Where Academic Rigour Meets Real-World AI Engineering",
    "description": (
        "Data Science Academia is a Ph.D.-led AI & Data Science institute in Chennai offering 18 courses "
        "(Python, Machine Learning, Deep Learning, LLMs, Power BI, Azure, AWS), project-based internships, "
        "Microsoft certification prep and a 12-month AI Mastery Track — live in Chennai and online."
    ),
    "phone": "+91 91764 98814",
    "phone_intl": "+919176498814",
    "email": "info@datascienceacademia.in",
    "whatsapp": "https://wa.me/919176498814",
    "whatsapp_msg": "https://wa.me/919176498814?text=Hello%20DSA%2C%20I%27d%20like%20to%20know%20more%20about%20your%20courses.",
    "address": {
        "street": "No. 52/1A, First Floor, Madambakkam Main Road, Rajakilpakkam",
        "locality": "Chennai",
        "region": "Tamil Nadu",
        "postal": "600073",
        "country": "IN",
    },
    "geo": {"lat": 12.918342794186495, "lng": 80.15253111461173},
    "hours": "Mon – Sat 9 AM – 7 PM IST · Sunday closed",   # owner 2026-11-24: matches Google + Apple
    "social": {
        "linkedin": "https://www.linkedin.com/company/data-science-academia/",
        "youtube": "https://www.youtube.com/@Data_Science_Academia",
        "instagram": "https://www.instagram.com/data_science_academia",
    },
    "founded": "2019",
    "udyam": "UDYAM-TN-02-0166477",   # MSME (Udyam) registration, in the name Data Science Academia since 23 Dec 2026
    "year": dt.date.today().year,
    "formspree": "https://formspree.io/f/xdaypadg",
    # Careers form → Supabase (public anon key, same as assets/js/supabase-client.js; RLS allows insert only)
    "supabase_url": "https://isoepiysqmqffwhroseh.supabase.co",
    "supabase_anon": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imlzb2VwaXlzcW1xZmZ3aHJvc2VoIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzcwMTcyNDQsImV4cCI6MjA5MjU5MzI0NH0.lv4IquTcYPY90TRSy1IZoLktt-yY-GDAPb4gF95Cn7k",
    "google_review": "https://g.page/r/CZYQoW1hzglDEBM/review",
    # Google Business Profile — update the rating/count when they change (as shown on the profile)
    "google_profile": "https://g.page/r/CZYQoW1hzglDEBM",
    "google_rating": "4.9",
    "google_reviews": 93,
    "google_tag": "GTM-K7TB3NBD",  # Google tag → GA4 (loads after page load; events in base.html + contact.html)
    "clarity_id": "zi01v79mv9",  # Microsoft Clarity (heatmaps/recordings), loads 1.5 s after page load
    "maps_embed": "https://maps.google.com/maps?q=12.918342794186495,80.15253111461173&z=17&hl=en&output=embed",
    "maps_link": "https://www.google.com/maps/search/?api=1&query=12.918342794186495%2C80.15253111461173",
    "author": {"name": "Ajay Mukund S", "photo": "assets/img/ajay-mukund", "role": "AI Engineer · Ph.D. Scholar, Anna University · Founder, Data Science Academia"},
    # Current internship batch → ml-internship.html, the announcement strip (home, programmes, internship page)
    # and the contact-form option. The strip hides itself after apply_by (build-time AND in the browser).
    # For the next batch: change these values (and the plan/FAQ text in src/pages/ml-internship.html if needed).
    "batch": {
        "name": "Machine Learning Internship – December 2026 Batch",
        "short": "Machine Learning Internship",
        "url": "ml-internship.html",
        "start": "2026-12-01", "start_display": "1 December 2026",
        "end": "2027-01-31", "end_display": "31 January 2027",
        "months_display": "December 2026 – January 2027",
        "apply_by": "2026-11-30", "apply_by_display": "30 November 2026",
        "schedule": "Monday to Friday, 7:30 – 8:30 PM IST",
        "mode": "Online (live)",
        "fee": 6000, "fee_partner": 3000,
        "form": "https://forms.gle/4u44v45jTVHmxVf96",   # Google Form registration (QR/UPI + screenshot inside)
        "brochure": "assets/brochures/DSA-ML-Internship-Dec-2026-Brochure.pdf",   # made by marketing/brochures/ml-internship/make_brochure.py
    },
}

SITE["legal"] = "Data Science Academia Private Limited" if SITE["incorporated"] else SITE["name"]
SITE["batch"]["open"] = dt.date.today().isoformat() <= SITE["batch"]["apply_by"]   # strip + form option shown only while open
SITE["name_sub"] = "Pvt. Ltd. · Chennai" if SITE["incorporated"] else "Chennai · Est. " + SITE["founded"]

# Header menu. Items with "children" (a list) or "columns" (a mega menu) open a dropdown on desktop and fold
# open on the phone menu; the label still links to "href" when there is one. Course/programme/level links are
# filled in from the data files further down (fill_nav).
NAV_ITEMS = [
    {"key": "courses", "label": "Courses", "href": "courses.html", "columns": [], "all": ("All 18 courses", "courses.html")},
    {"key": "programmes", "label": "Programmes", "href": "programmes.html", "children": [], "all": ("All programmes", "programmes.html")},
    {"key": "codechamps", "label": "Code Champs", "href": "codechamps.html", "children": []},
    {"key": "explore", "label": "Explore", "children": [
        {"key": "pricing", "label": "Pricing", "href": "pricing.html"},
        {"key": "projects", "label": "Student projects", "href": "projects.html"},
        {"key": "blog", "label": "Blog", "href": "blog.html"},
        {"key": "testimonials", "label": "Testimonials", "href": "testimonials.html"},
    ]},
    {"key": "about", "label": "About", "href": "about.html"},
    {"key": "careers", "label": "Careers", "href": "careers.html"},
    {"key": "solutions", "label": "Software Solutions", "href": "solutions.html"},
]
NAV_PROGRAMME_LABELS = {   # short menu labels, in menu order (code-champs lives under Code Champs)
    "ai-mastery": "12-Month AI Mastery Track", "internship": "Internships", "microsoft-certification": "Microsoft Certification",
    "fdp": "Corporate & Faculty Development", "exam-coaching": "UGC NET / GATE Coaching",
    "research-assistance": "Research Assistance", "publishing-support": "Journal & Publishing Support",
    "language-communication": "Language & Communication", "ai-for-your-profession": "AI for Your Profession",
}

LEVEL_BADGE = {"Beginner": "badge-beginner", "Intermediate": "badge-intermediate", "Advanced": "badge-advanced"}
CATEGORY_SLUG = {"Foundation": "foundation", "Core ML": "core-ml", "Advanced AI": "advanced-ai", "Analytics": "analytics", "Cloud & BI": "cloud-bi"}

# ── Helpers ────────────────────────────────────────────────────────────────
_hash_cache: dict[str, str] = {}


def file_hash(rel_path: str) -> str:
    if rel_path not in _hash_cache:
        p = ROOT / rel_path
        _hash_cache[rel_path] = hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else "0"
    return _hash_cache[rel_path]


def slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s


def strip_html(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ")


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def meta_desc(text: str, limit: int = 158) -> str:
    """Trim to a sensible meta-description length on a word boundary."""
    t = squash(strip_html(text))
    if len(t) <= limit:
        return t
    cut = t[: limit - 1]
    cut = cut[: cut.rfind(" ")] if " " in cut else cut
    return cut.rstrip(",;:—- ") + "…"


def absolute(path: str) -> str:
    path = path.lstrip("/")
    if path in ("", "index.html"):
        return SITE["url"] + "/"
    return SITE["url"] + "/" + path


def jsonld(obj) -> Markup:
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return Markup('<script type="application/ld+json">' + s + "</script>")


def breadcrumb_ld(items):
    """items: list of (name, root-relative path or None for current page)."""
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, **({"item": absolute(path)} if path is not None else {})}
            for i, (name, path) in enumerate(items)
        ],
    }


def org_ld():
    u = SITE["url"]
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": ["EducationalOrganization", "LocalBusiness"],
                "@id": u + "/#organization",
                "name": SITE["legal"],
                "alternateName": [n for n in ("Data Science Academia", "DSA", "DSA Chennai") if n != SITE["legal"]],
                "url": u + "/",
                "logo": {"@type": "ImageObject", "url": u + "/assets/brand/emblem-light-600.png", "width": 600, "height": 230},
                "image": u + "/assets/og/default.jpg",
                "description": SITE["description"],
                "slogan": SITE["tagline"],
                "foundingDate": SITE["founded"],
                "identifier": {"@type": "PropertyValue", "propertyID": "Udyam Registration Number", "value": SITE["udyam"]},
                "telephone": SITE["phone_intl"],
                "email": SITE["email"],
                "priceRange": "₹₹",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": SITE["address"]["street"],
                    "addressLocality": SITE["address"]["locality"],
                    "addressRegion": SITE["address"]["region"],
                    "postalCode": SITE["address"]["postal"],
                    "addressCountry": SITE["address"]["country"],
                },
                "geo": {"@type": "GeoCoordinates", "latitude": SITE["geo"]["lat"], "longitude": SITE["geo"]["lng"]},
                "hasMap": SITE["maps_link"],
                "openingHoursSpecification": [{
                    "@type": "OpeningHoursSpecification",
                    "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
                    "opens": "09:00", "closes": "19:00",
                }],
                "areaServed": [{"@type": "City", "name": "Chennai"}, {"@type": "State", "name": "Tamil Nadu"}, {"@type": "Country", "name": "India"}],
                "sameAs": list(SITE["social"].values()) + [SITE["whatsapp"]],
                "contactPoint": [{"@type": "ContactPoint", "telephone": SITE["phone_intl"], "contactType": "admissions", "email": SITE["email"], "availableLanguage": ["English", "Tamil"], "areaServed": "IN"}],
            },
            {
                "@type": "WebSite",
                "@id": u + "/#website",
                "url": u + "/",
                "name": SITE["name"],
                "publisher": {"@id": u + "/#organization"},
                "inLanguage": "en-IN",
            },
        ],
    }


# ── Image helper (uses assets/img/manifest.json) ───────────────────────────
MANIFEST: dict = json.loads((ROOT / "assets/img/manifest.json").read_text(encoding="utf-8"))
BY_SRC = {v["src"]: k for k, v in MANIFEST.items()}


def image_entry(key_or_src: str):
    if key_or_src in MANIFEST:
        return MANIFEST[key_or_src]
    if key_or_src in BY_SRC:
        return MANIFEST[BY_SRC[key_or_src]]
    raise KeyError(f"image not in manifest: {key_or_src!r}")


def render_img(rel: str, key: str, alt: str = "", sizes: str = "100vw", cls: str = "", loading: str = "lazy",
               fetchpriority: str | None = None, max_width: int | None = None, width_attr: bool = True) -> Markup:
    e = image_entry(key)
    variants = sorted(e["variants"].values(), key=lambda v: v["w"])
    if max_width:
        variants = [v for v in variants if v["w"] <= max_width] or variants[:1]
    src = variants[min(1, len(variants) - 1)] if len(variants) > 1 else variants[0]
    # default src: the middle-ish variant (≤ 960px) for a sensible no-srcset fallback
    for v in variants:
        if v["w"] <= 960:
            src = v
    srcset = ", ".join(f"{rel}{v['file']} {v['w']}w" for v in variants)
    attrs = [
        f'src="{rel}{src["file"]}"',
        f'srcset="{srcset}"',
        f'sizes="{sizes}"',
        f'alt="{html.escape(alt, quote=True)}"',
    ]
    if width_attr:
        attrs.append(f'width="{src["w"]}" height="{src["h"]}"')
    if loading:
        attrs.append(f'loading="{loading}"')
    attrs.append('decoding="async"')
    if fetchpriority:
        attrs.append(f'fetchpriority="{fetchpriority}"')
    if cls:
        attrs.append(f'class="{cls}"')
    return Markup("<img " + " ".join(attrs) + ">")


def image_url(rel: str, key: str, width: int = 960) -> str:
    e = image_entry(key)
    best = min(e["variants"].values(), key=lambda v: abs(v["w"] - width))
    return rel + best["file"]


def og_for(kind: str, ident: str) -> str:
    p = ROOT / "assets" / "og" / f"{kind}-{ident}.jpg"
    return absolute(f"assets/og/{kind}-{ident}.jpg") if p.exists() else absolute("assets/og/default.jpg")


# ── Inline CSS (fonts.css + style.css minified into every page → no render-blocking CSS) ──
def minify_css(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return "\n".join(line.strip() for line in css.splitlines() if line.strip())


_STYLE_MIN = minify_css((ROOT / "assets/css/style.css").read_text(encoding="utf-8"))
_FONTS_RAW = (ROOT / "assets/fonts/fonts.css").read_text(encoding="utf-8")
_inline_cache: dict = {}


def inline_css(rel: str) -> Markup:
    if rel not in _inline_cache:
        fonts = minify_css(_FONTS_RAW.replace("url('", f"url('{rel}assets/fonts/"))
        _inline_cache[rel] = Markup(fonts + "\n" + _STYLE_MIN)
    return _inline_cache[rel]


# ── Jinja environment ──────────────────────────────────────────────────────
env = jinja2.Environment(
    loader=jinja2.FileSystemLoader([str(SRC / "pages"), str(SRC / "templates"), str(SRC)]),
    autoescape=jinja2.select_autoescape(["html"]),
    trim_blocks=True,
    lstrip_blocks=True,
    undefined=jinja2.StrictUndefined,
)
env.filters["slugify"] = slugify
env.filters["meta_desc"] = meta_desc
env.filters["strip_html"] = strip_html
env.filters["squash"] = squash
env.filters["initials"] = lambda name: "".join(w[0] for w in name.split()[:2]).upper()
env.filters["level_badge"] = lambda level: LEVEL_BADGE.get(level, "badge")
env.filters["cat_slug"] = lambda cat: CATEGORY_SLUG.get(cat, slugify(cat))
# Brand accent hex values used in the *-data.js files → theme-aware CSS tokens
# (the light theme swaps each token for a darker, AA-contrast variant).
ACCENT_TOKENS = {"#3ecfb2": "var(--teal)", "#7a9fff": "var(--blue)", "#c792ea": "var(--violet)", "#f0c040": "var(--gold)",
                 "#c8a96e": "var(--champ)", "#e8a080": "var(--coral)", "#e8956e": "var(--coral)", "#ff79c6": "var(--pink)",
                 # brand palette (Code Champs levels): teal, navy (ivory in dark), deep teal, gold
                 "#499a91": "var(--teal)", "#10263d": "var(--cream)", "#1f5662": "var(--deep)", "#c9a970": "var(--gold)"}
env.filters["accent"] = lambda hexval: ACCENT_TOKENS.get((hexval or "").lower(), hexval)
env.filters["combine_offer"] = lambda o, until: {**o, "priceValidUntil": until} if until else o
env.globals.update(price=lambda n, r: Markup(faqs.price_html(n, r)), was=lambda n, r: Markup(faqs.was_html(n, r)),
                   offer_on=faqs.offer_on(), offer_ends=f"{faqs.OFFER_ENDS.day} {faqs.OFFER_ENDS:%B %Y}", offer_iso=faqs.OFFER_ENDS.isoformat(), site=SITE, nav_items=NAV_ITEMS, jsonld=jsonld, breadcrumb_ld=breadcrumb_ld, absolute=absolute,
                   og_for=og_for, today=TODAY, site_jsonld=jsonld(org_ld()), level_badge=LEVEL_BADGE, category_slug=CATEGORY_SLUG)


@jinja2.pass_context
def ctx_img(ctx, key, alt="", sizes="100vw", cls="", loading="lazy", fetchpriority=None, max_width=None):
    return render_img(ctx["rel"], key, alt, sizes, cls, loading, fetchpriority, max_width)


@jinja2.pass_context
def ctx_img_url(ctx, key, width=960):
    return image_url(ctx["rel"], key, width)


@jinja2.pass_context
def ctx_asset(ctx, path):
    return f"{ctx['rel']}{path}?v={file_hash(path)}"


@jinja2.pass_context
def ctx_url(ctx, path):
    return f"{ctx['rel']}{path}"


env.globals.update(img=ctx_img, img_url=ctx_img_url, asset=ctx_asset, url=ctx_url)


# ── Data ───────────────────────────────────────────────────────────────────
DATA = load_all(ROOT)
COURSES = DATA["courses"]
PROGRAMMES = DATA["programmes"]
POSTS = DATA["posts"]
# Posts with `draft: true` are not published: no page in blog/, no listing, sitemap or llms.txt entry.
# They are rendered to blog/<slug>.draft.html (git-ignored, same folder so links resolve) for a local preview.
DRAFTS = [p for p in POSTS if p.get("draft")]
POSTS = [p for p in POSTS if not p.get("draft")]
LEVELS = DATA["levels"]
PROJECTS = DATA["projects"]
TESTIMONIALS = DATA["testimonials"]
# Careers: only open roles get a page (careers/<id>.html) and a card on careers.html
CAREERS_META = DATA["careers_meta"]
CAREERS = [r for r in DATA["careers"] if r.get("open")]
for r in CAREERS:
    r["url"] = f"careers/{r['id']}.html"
    r["team_name"] = next((t["name"] for t in CAREERS_META["teams"] if t["id"] == r["team"]), r["team"])

for cid, c in COURSES.items():
    for m in c["modules"]:                      # normalise optional keys so templates can rely on them
        m.setdefault("resources", [])
    c["url"] = f"courses/{cid}.html"
    c["badge"] = LEVEL_BADGE.get(c["level"], "badge")
    c["cat_slug"] = CATEGORY_SLUG.get(c["category"], slugify(c["category"]))
    c["guide"] = DATA["course_guides"].get(cid, {})
    c["fee"], c["fee_regular"] = faqs.fee(c), faqs.regular_fee(c)     # starting batch fee per month, and the regular fee
for pid, p in PROGRAMMES.items():
    p["url"] = f"programmes/{pid}.html"
for post in DRAFTS:
    post["url"] = f"blog/{post['slug']}.draft.html"
    post["author"] = SITE["author"]["name"]
for post in POSTS:
    post["url"] = f"blog/{post['slug']}.html"
    post["author"] = SITE["author"]["name"]
for lid, lv in LEVELS.items():
    lv["fee"] = faqs.CHAMPS_FEE[lid]     # starting batch fee per month
    lv["url"] = f"codechamps/{lid}.html"
for i, pr in enumerate(PROJECTS):
    pr["idx"] = i
    pr["cat_label"] = DATA["project_cats"][pr["cat"]]["label"]
for t in TESTIMONIALS:
    t["img"] = BY_SRC.get(t["file"])

for c in COURSES.values():                      # learning path: course dicts for guide.before / guide.next
    c["path_before"] = [COURSES[x] for x in c["guide"].get("before", []) if x in COURSES]
    c["path_next"] = [COURSES[x] for x in c["guide"].get("next", []) if x in COURSES]
for post in POSTS + DRAFTS:                     # post.courses: course ids, or 'p:<programme id>'
    post["links"] = [PROGRAMMES[x[2:]] if x.startswith("p:") else COURSES[x] for x in post.get("courses", [])
                     if (PROGRAMMES.get(x[2:]) if x.startswith("p:") else COURSES.get(x))]
    post["steps"] = [(x["url"], x["title"]) for x in post["links"]]
for cid, c in COURSES.items():                  # newest first (POSTS is date-ordered)
    c["posts"] = [p for p in POSTS if cid in p.get("courses", [])][:3]
faqs.setup(COURSES, LEVELS, SITE)
env.globals.update(course_faqs=faqs.course_faqs, programme_faqs=faqs.programme_faqs, level_faqs=faqs.level_faqs,
                   faq_ld=faqs.faq_ld)

CATEGORIES = []
for cat in ["Foundation", "Core ML", "Advanced AI", "Analytics", "Cloud & BI"]:
    CATEGORIES.append({"name": cat, "slug": CATEGORY_SLUG[cat], "courses": [c for c in COURSES.values() if c["category"] == cat]})

def fill_nav() -> None:
    nav = {i["key"]: i for i in NAV_ITEMS}
    nav["courses"]["columns"] = [{"title": cat["name"], "links": [{"key": "courses", "label": c["title"], "href": c["url"]} for c in cat["courses"]]}
                                 for cat in CATEGORIES]
    nav["courses"]["all"] = (f"All {len(COURSES)} courses", "courses.html")
    nav["programmes"]["children"] = [{"key": "programmes", "label": lbl, "href": PROGRAMMES[pid]["url"]}
                                     for pid, lbl in NAV_PROGRAMME_LABELS.items() if pid in PROGRAMMES]
    nav["codechamps"]["children"] = ([{"key": "codechamps", "label": "Code Champs overview", "href": "codechamps.html"}] +
                                     [{"key": "codechamps", "label": lv.get("name") or lv["title"], "href": lv["url"]} for lv in LEVELS.values()] +
                                     ([{"key": "codechamps", "label": "School partnerships", "href": PROGRAMMES["code-champs"]["url"]}] if "code-champs" in PROGRAMMES else []))


fill_nav()

COMMON = dict(
    courses=COURSES, courses_list=list(COURSES.values()), categories=CATEGORIES,
    programmes=PROGRAMMES, programmes_list=list(PROGRAMMES.values()),
    posts=POSTS, cat_style=DATA["cat_style"], levels=LEVELS, levels_list=list(LEVELS.values()),
    projects=PROJECTS, project_cats=DATA["project_cats"], testimonials=TESTIMONIALS,
    careers=CAREERS, careers_meta=CAREERS_META,
)

SITEMAP: list[tuple[str, str, str]] = []   # (root-relative path, changefreq, priority)


def render(template: str, out_rel: str, changefreq: str | None = "monthly", priority: str = "0.6", **ctx) -> None:
    depth = out_rel.count("/")
    rel = "../" * depth
    context = dict(COMMON)
    context.update(rel=rel, depth=depth, out_path=out_rel, canonical=absolute(out_rel), nav_active=None, inline_css=inline_css(rel))
    context.update(ctx)
    out = replace_emoji(env.get_template(template).render(**context))
    target = ROOT / out_rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out, encoding="utf-8", newline="\n")
    if changefreq:
        SITEMAP.append((out_rel, changefreq, priority))
    print(f"  {out_rel}")


def build_pages() -> None:
    print("Root pages")
    freq = {"index.html": ("weekly", "1.0"), "verify.html": ("yearly", "0.3"), "courses.html": ("weekly", "0.9"), "programmes.html": ("monthly", "0.9"),
            "codechamps.html": ("monthly", "0.8"), "about.html": ("monthly", "0.8"), "contact.html": ("monthly", "0.7"),
            "projects.html": ("monthly", "0.7"), "testimonials.html": ("monthly", "0.7"), "blog.html": ("weekly", "0.8"),
            "privacy.html": ("yearly", "0.3"), "delete-account.html": ("yearly", "0.2"), "games-privacy.html": ("yearly", "0.2"), "terms.html": ("yearly", "0.3"), "ml-internship.html": ("weekly", "0.8"),
            "careers.html": ("weekly", "0.6"), "book-demo.html": ("weekly", "0.8"), "pricing.html": ("monthly", "0.8")}
    for page in sorted((SRC / "pages").glob("*.html")):
        name = page.name
        cf, pr = freq.get(name, (None if name == "404.html" else "monthly", "0.5"))
        render(name, name, changefreq=cf, priority=pr, nav_active=name[:-5])
    # Private design previews: src/preview/<name>.html -> _preview/<name>.html (both git-ignored,
    # no sitemap entry, noindex) — open via tools/serve.py, e.g. http://127.0.0.1:8765/_preview/home.html
    for page in sorted((SRC / "preview").glob("*.html")) if (SRC / "preview").is_dir() else []:
        render("preview/" + page.name, "_preview/" + page.name, changefreq=None, nav_active="index")


def have(template: str) -> bool:
    if (SRC / "templates" / template).exists():
        return True
    print(f"  (skipping — src/templates/{template} not found)")
    return False


def build_details() -> None:
    print("Course pages")
    for cid, c in COURSES.items():
        if not have("detail-course.html"):
            break
        related = [x for x in COURSES.values() if x["category"] == c["category"] and x["id"] != cid][:3]
        if len(related) < 3:
            related += [x for x in COURSES.values() if x["id"] != cid and x not in related][: 3 - len(related)]
        render("detail-course.html", c["url"], "monthly", "0.8", course=c, related=related, nav_active="courses")
    print("Programme pages")
    for pid, p in PROGRAMMES.items():
        if not have("detail-programme.html"):
            break
        others = [x for x in PROGRAMMES.values() if x["id"] != pid][:3]
        render("detail-programme.html", p["url"], "monthly", "0.8", programme=p, others=others, nav_active="programmes")
    print("Blog posts")
    for i, post in enumerate(POSTS):
        if not have("detail-post.html"):
            break
        live = [p for p in POSTS if not p.get("supersededBy")]
        related = [p for p in live if p["slug"] != post["slug"] and p["category"] == post["category"]]
        related += [p for p in live if p["slug"] != post["slug"] and p not in related]
        if post.get("supersededBy"):
            # an older edition of a newer post: page stays up for old links, but Google is pointed at the new one
            render("detail-post.html", post["url"], None, post=post, related=related[:2], nav_active="blog",
                   canonical=absolute(f"blog/{post['supersededBy']}.html"))
            continue
        render("detail-post.html", post["url"], "monthly", "0.7", post=post, related=related[:2], nav_active="blog")
    for post in DRAFTS:
        if not have("detail-post.html"):
            break
        render("detail-post.html", post["url"], None, post=post, related=POSTS[:2], nav_active="blog")
    print("Career pages")
    if have("detail-career.html"):
        live = {r["url"] for r in CAREERS}
        for old in (ROOT / "careers").glob("*.html") if (ROOT / "careers").is_dir() else []:
            if f"careers/{old.name}" not in live:      # role closed → remove its page
                old.unlink()
                print(f"  removed careers/{old.name} (role closed)")
        for r in CAREERS:
            render("detail-career.html", r["url"], "weekly", "0.5", role=r, nav_active="careers")
    print("Code Champs levels")
    for lid, lv in LEVELS.items():
        if not have("detail-level.html"):
            break
        render("detail-level.html", lv["url"], "monthly", "0.7", level=lv, nav_active="codechamps")


def build_redirects() -> None:
    print("Legacy redirect shims")
    shims = [
        ("course.html", "id", {cid: c["url"] for cid, c in COURSES.items()}, "courses.html"),
        ("programme.html", "id", {pid: p["url"] for pid, p in PROGRAMMES.items()}, "programmes.html"),
        ("blog-post.html", "slug", {p["slug"]: p["url"] for p in POSTS}, "blog.html"),
        ("cc-level.html", "id", {lid: lv["url"] for lid, lv in LEVELS.items()}, "codechamps.html"),
    ]
    for legacy, param, mapping, fallback in shims:
        out = env.get_template("redirect.html").render(site=SITE, legacy=legacy, param=param, map=mapping, fallback=fallback)
        (ROOT / legacy).write_text(out, encoding="utf-8", newline="\n")
        print(f"  {legacy}")


def build_sitemap_robots() -> None:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, cf, pr in SITEMAP:
        loc = absolute(path)
        f = path.lstrip("/") or "index.html"
        mod = page_lastmod(loc[len(SITE["url"]) + 1:], (ROOT / f).read_text(encoding="utf-8"))   # date main text last changed
        lines.append(f"  <url><loc>{loc}</loc><lastmod>{mod}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>")
    lines.append("</urlset>")
    save_lastmod()
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    robots = f"""User-agent: *
Allow: /

# Portal, auth and non-website folders — no indexing value
Disallow: /admin/
Disallow: /student/
Disallow: /login.html
Disallow: /register.html
Disallow: /reset-password.html
Disallow: /forgot-password.html
Disallow: /course.html
Disallow: /programme.html
Disallow: /blog-post.html
Disallow: /cc-level.html
Disallow: /src/
Disallow: /tools/
Disallow: /docs/
Allow: /docs/Company_Info.txt
Disallow: /archive/
Disallow: /apps/
Disallow: /marketing/
Disallow: /source-images/
Disallow: /content/

Sitemap: {SITE['url']}/sitemap.xml
"""
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8", newline="\n")
    print(f"sitemap.xml ({len(SITEMAP) + 1} URLs) + robots.txt")


def build_llms_txt() -> None:
    """llms.txt — a Markdown map of the site for AI crawlers and agents (https://llmstxt.org)."""
    a = SITE["address"]
    L = [f"# {SITE['name']}", "", f"> {SITE['description']}", "",
         f"Address: {a['street']}, {a['locality']}, {a['region']} {a['postal']}, India. Phone/WhatsApp: {SITE['phone']}. "
         f"Email: {SITE['email']}. Hours: {SITE['hours']}. Founded {SITE['founded']}; MSME registered (Udyam Reg. No. {SITE['udyam']}); NEP 2020-aligned internships and AICTE-aligned FDPs.",
         "", "## Key pages", ""]
    for name, path in [("Home", ""), ("All courses", "courses.html"), ("Programmes", "programmes.html"),
                       ("DSA Code Champs (schools, Grades 3-12)", "codechamps.html"), ("Student projects", "projects.html"),
                       ("Intern testimonials", "testimonials.html"), ("Blog", "blog.html"), ("About", "about.html"),
                       ("Contact and enrol", "contact.html")]:
        L.append(f"- [{name}]({absolute(path)})")
    L += ["", "## Courses", ""]
    for c in COURSES.values():
        L.append(f"- [{c['title']}]({absolute(c['url'])}): {c['category']} - {c['level']} - {c['duration']}, {c['hours']}. {meta_desc(c['overview'], 140)}")
    L += ["", "## Programmes", ""]
    for p in PROGRAMMES.values():
        L.append(f"- [{p['title']}]({absolute(p['url'])}): {p['subtitle']} - {p['duration']}. {meta_desc(p['overview'], 140)}")
    L += ["", "## DSA Code Champs levels", ""]
    for lv in LEVELS.values():
        L.append(f"- [{lv['name']}]({absolute(lv['url'])}): {lv['badge']} - {lv['grade']} - {lv['age']} - {lv['duration']}, {lv['sessions']}.")
    L += ["", "## Blog posts", ""]
    for post in POSTS:
        L.append(f"- [{post['title']}]({absolute(post['url'])}): {post['catLabel']}, {post['dateDisplay']}. {meta_desc(post['excerpt'], 140)}")
    L += ["", "## Optional", "", f"- [Company facts (plain text)]({absolute('docs/Company_Info.txt')})", f"- [Sitemap]({absolute('sitemap.xml')})", ""]
    (ROOT / "llms.txt").write_text("\n".join(L), encoding="utf-8", newline="\n")
    print("llms.txt")


def stamp_portal_assets() -> None:
    """Portal pages are hand-written (not templates): give their lesson-content script tags a ?v=hash so students
    get an updated course the first time they open it, not one visit later (the service worker serves JS
    stale-while-revalidate)."""
    # student/app-lesson.html is the lesson body shown inside the Android app; it lists the same files in a JS map
    for page in ("student/lesson.html", "student/app-lesson.html"):
        p = ROOT / page
        html = p.read_text(encoding="utf-8")
        new = re.sub(r'(["\'])\.\./(content/lessons/[\w-]+\.js|assets/js/lesson-render\.js)(?:\?v=\w+)?\1',
                     lambda m: f'{m.group(1)}../{m.group(2)}?v={file_hash(m.group(2))}{m.group(1)}', html)
        if new != html:
            p.write_text(new, encoding="utf-8", newline="")
            print("stamped", page)
    # every hand-written portal/auth page links portal.css: version it the same way
    css_v = file_hash("assets/css/portal.css")
    pages = sorted(ROOT.glob("student/*.html")) + sorted(ROOT.glob("admin/*.html")) + \
        [ROOT / f for f in ("login.html", "register.html", "forgot-password.html", "reset-password.html", "verify.html")]
    n = 0
    for p in pages:
        if not p.exists():
            continue
        html = p.read_text(encoding="utf-8")
        new = re.sub(r'href="((?:\.\./)?assets/css/portal\.css)(?:\?v=\w+)?"', lambda m: f'href="{m.group(1)}?v={css_v}"', html)
        if new != html:
            p.write_text(new, encoding="utf-8", newline="")
            n += 1
    if n:
        print(f"stamped portal.css in {n} pages")


ICON_FILES = ("favicon.ico", "assets/icons/favicon-32.png", "assets/icons/favicon-192.png", "assets/icons/apple-touch-icon.png")


def stamp_icons() -> None:
    """Browsers cache tab icons for a long time. Give every page (generated and hand-written portal pages) the
    full set of icon links with a ?v=hash, so a changed logo shows up on the next visit everywhere."""
    v = hashlib.md5(b"".join((ROOT / f).read_bytes() for f in ICON_FILES)).hexdigest()[:8]
    skip = {"admin/email-template-reset.html"}
    pages = [p for d in ("", "student", "admin", "blog", "courses", "programmes", "codechamps", "careers")
             for p in sorted((ROOT / d).glob("*.html"))]
    n = 0
    for p in pages:
        rel_path = p.relative_to(ROOT).as_posix()
        if rel_path in skip or rel_path.startswith("google"):
            continue
        html = p.read_text(encoding="utf-8")
        if "</head>" not in html:
            continue
        pre = "../" * rel_path.count("/")
        new = re.sub(r'<link rel="icon"[^>]*>\s*|<link rel="apple-touch-icon"[^>]*>\s*', "", html)
        block = (f'<link rel="icon" href="{pre}favicon.ico?v={v}" sizes="48x48">\n'
                 f'<link rel="icon" type="image/png" sizes="32x32" href="{pre}assets/icons/favicon-32.png?v={v}">\n'
                 f'<link rel="icon" type="image/png" sizes="192x192" href="{pre}assets/icons/favicon-192.png?v={v}">\n'
                 f'<link rel="apple-touch-icon" href="{pre}assets/icons/apple-touch-icon.png?v={v}">\n')
        m = re.search(r'<link rel="manifest"', new)
        new = new[:m.start()] + block + new[m.start():] if m else new.replace("</head>", block + "</head>", 1)
        if new != html:
            p.write_text(new, encoding="utf-8", newline="")
            n += 1
    if n:
        print(f"stamped icons (v={v}) in {n} pages")


def main() -> None:
    build_pages()
    build_details()
    build_redirects()
    build_sitemap_robots()
    build_llms_txt()
    stamp_portal_assets()
    stamp_icons()
    print("Build complete.")


if __name__ == "__main__":
    main()
