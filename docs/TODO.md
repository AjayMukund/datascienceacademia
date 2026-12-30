# Data Science Academia — website follow-ups

_Status on 2026-12-08 (evening): live at https://datascienceacademia.in/ — PageSpeed (pagespeed.web.dev, mobile) 100 / 100 / 100 / 100
on the homepage and the ML course page; Search Console: 56 pages indexed, sitemap 57 URLs "Success"; 57 pages, 0 checker
errors. This file tracks what is still worth doing._

### Done since the last update (Nov–Dec 2026)

- ☑ Designer's logo everywhere (site, portal, certificates, offer letters, brochure, OG images); Code Champs in brand colours.
- ☑ Speed + accessibility pass; Lighthouse SEO / Best practices / Accessibility 100 on every page type.
- ☑ Search Console review (2026-12-04): 2025 career post now defers to the 2026 edition (canonical); verify.html soft-404 fixed;
  "… in Chennai" in the homepage and course-page H1s. Baseline: homepage position ~7.8 for "data science course in chennai",
  Power BI page ~92 for "power bi training in chennai" → reviews + citations are the lever.
- ☑ All 18 portal courses curated (743 lessons, 1,240 quiz questions); browser check of every lesson 2026-12-05.
- ☑ Portal attendance (join code + daily class code, 70% certificate rule), dashboard check-in banner, internship offer letters
  with QR verification and DSC signatures (21 issued; 019–021 on 2026-12-07 — internship dates never changed for late payers).
- ☑ Google review card + message (`marketing/reviews/make_review_card.py` → `exports/review-card/`).
- ☑ Certificates: only admins issue (website + app no longer claim auto-issue); admin Issue dialog shows lessons + attendance vs 70% (2026-12-05).
- ☑ verify.html is a full site page (certificates + offer letters) (2026-12-05).
- ◐ **Numbered certificates (course, internship, project)** — ☑ designer brief + Illustrator guide sent 2026-12-26; ☑ register SQL run; ☑ generator
  (`marketing/certificates/`), QR codes and Verify page live 2026-12-26. ☐ Designer templates (due 20 Jan 2027) → match text positions; ☐ owner fills in
  the interns' list and approves rows by 31 Jan; ☐ portal + app certificate screens still show the old course design; ☐ owner re-syncs Chatbase.
- ☑ Blog: Power BI interview questions + final-year ML project posts live with own covers + OG images (2026-12-06).
- ☑ Chat assistant facts (`docs/Company_Info.txt`): portal attendance, certificate rule, verify, recent posts (2026-12-07); Chatbase re-synced by you.
- ☑ Blog: SQL interview questions + Excel skills posts live (2026-12-07); older posts now link to the four new posts (2026-12-07).
- ☑ New tab icon everywhere (2026-12-07/08): every page incl. login, student and admin pages carries versioned icon links
  (`stamp_icons()` in `tools/build.py`); HR site (hr.datascienceacademia.in) switched to the same icon.
- ☑ Portal phone check (verify, login, sign-in redirects) and database security review (2026-12-07).
- ☑ App: "Enrol" replaced by **Join with your batch code** (opens Attendance; the join code enrols the student), locked
  message for courses you haven't joined (2026-12-08, ready for the lock-down SQL below).
- ☑ DMARC `p=quarantine` live (2026-12-07).

### Open — needs you

- ☑ **Course content locked to enrolled students** — security SQL Parts A + B run 2026-12-08 (verified).
- ☑ **January blog covers** received and cleaned 2026-12-08 (attached to the drafts; still not published).
- ◐ **Google Play (personal account)** — ☑ account verified (ID, device, trader Option A, phone); ☑ app created; ☑ all
  App content declarations; ☑ reviewer account (Demo Student, enrolled in Python); ☑ store listing (phone + Realme Pad X
  tablet screenshots, `marketing/play-store/out/`); ☑ store settings (Education). ☑ **Closed test "Interns" approved and published
  2026-12-11 19:10** — build 7 (.aab); ☑ build 8 (Materials screen) **published 2026-12-16 09:24** (submitted 09:04); ☑ **build 10 (Materials tab, new launcher icon, store icon) published** (submitted 2026-12-21 10:01); 14-day closed-test clock from
  2026-12-11 → production access can be applied for from ~25 Dec 2026 if ≥12 testers stayed opted in; India, list "DSA interns Dec 2026" = 29 testers (`docs/private/play/`).
  ☑ Opt-in link (`play.google.com/apps/testing/com.datascienceacademia.student`) WhatsApped to interns
  2026-12-11; owner opted in + installed from Play. ☑ **≥ 12 testers opted in by 2026-12-11 21:38** (Dashboard tick). ☑ **Applied for production
  access 2026-12-25 23:06** (14 days complete); ☑ **production access granted 2026-12-26**. ☑ **Production release 1.0.0 (build 11), India, sent for review 2026-12-26** (managed publishing off: goes live by itself on approval). ☑ **LIVE on Google Play 2026-12-26** (`play.google.com/store/apps/details?id=com.datascienceacademia.student`; public page checked). **Next:** add a Google Play button to the site and portal, announce it, check Android vitals weekly; no longer needed: keeping
  testers opted in until the app is live. Extra non-intern testers need a portal account + Python
  enrolment to see lessons. Still open: legal-name typo "Kurnar" (Payments support).
- ☑ **Student app lessons** — app showed "No video for this lesson" (all lessons are written/quiz): fixed 2026-12-10
  (build 6) via `student/app-lesson.html` in a WebView; build 7 adds tablet rotation + Explore label fix.
- ☑ **Interns** — registrations CLOSED for the Dec 2026 batch (form off 2026-12-10); 22 offer letters (022 V. Leha Rachel
  signed + emailed 2026-12-10). All 22 on the portal and in the batch (Adlin joined; duplicate 2nd account removed, 2026-12-14). Jemima Gracia = Internship
  Coordinator (keeps access). Batch attendance counts from 7 Dec 2026. 11 test students + 4 demo batches removed 2026-12-10.
  ☑ Batch Materials live: first upload 2026-12-15 (Data Preprocessing — notebook, Data.csv, 3 slide PDFs; verified in
  storage) and interns told on WhatsApp. Use a distinct label per day/topic. App screen reaches testers with the next build.
- ◐ **One-to-one Python course (PY-001)** — details in `docs/private/quotations/`. ☑ quotation + 1st-instalment receipt
  signed and emailed 2026-12-14; ☑ Calendar Mon–Fri 7–8 AM IST to 12 Feb 2027 with Meet; ☑ OBS "DSA Classes" profile
  (Chrome window + Chrome audio). ☑ view-only Drive folder for recordings shared + 1st class recording uploaded
  2026-12-15 (after each class: trim the end, upload same day); ☐ 2nd instalment due
  15 Jan 2027 → receipt PY-002.
- ◐ **Group AI Engineer Programme enquiry (AIE-001)** — details in `docs/private/quotations/`. ☑ quotation (per-participant
  fee, batch of 5, 120 h Mon–Fri 1 h/day, ~6 months) jointly DSC-signed by both directors and sent 2026-12-15.
  ☐ client to confirm final count (~22 Dec); 6+ participants → revised quotation; ☐ group demo class if requested
  (free — tell the client on WhatsApp; the signed quotation doesn't say "free").
- ◐ **One-to-one Pre-MSc AI Bridge Programme (MSC-001)** — details in `docs/private/quotations/`. ☑ quotation
  (60 h, Jan–Mar 2027, April buffer, 3 instalments, free demo class) signed 2026-12-15, superseded the same day by
  ☑ revision MSC-001-R1 (80 h covering the student's MSc module list, ~16 weeks, no fixed dates — start as soon as he
  confirms, 4 monthly instalments, free demo class) signed and sent; ☐ student's decision; ☐ demo class.
- ☑ **Designer · small-size logo** received 2026-12-18 (Logo Design/Small-Size-Pack-2026-12-18): site, portal, HR site, app (build 10, adaptive icon) and brand kit regenerated; ☐ profile picture `exports/brand-kit/profile-navy-1080.png` still to upload (WhatsApp, Instagram, LinkedIn, YouTube, Google Business logo). ☑ Build 10 + new Play icon sent for review 2026-12-21; ☑ Chatbase re-synced 2026-12-21.
- ☐ **Search Console** — paste the 2 "Crawled – currently not indexed" URLs so Claude can check them.
- ☐ **Supabase custom SMTP** (Authentication → Emails → SMTP, using the Zoho mailbox) → then turn *Confirm email* back on.
- ☐ **Supabase reset-password email template** — re-paste `admin/email-template-reset.html` (new logo).
- ☐ **Review drive** — send the review card to past students now; interns around 18–19 Dec 2026.
- ☑ **Careers page** live 2026-12-16 (careers.html + 10 role pages with JobPosting markup, CV upload, Admin → Careers;
  SQL careers.sql run). ☑ test application deleted (end-to-end test passed); roles/pay in
  `content/careers-data.js` (open: false closes a role); all roles valid until 31 Mar 2027 (`CAREERS_META.validThrough`).
- ☑ **Journal & Publishing Support** page live 2026-12-16 (programmes/publishing-support.html, 8th programme, no prices on site).
  ☑ one-page brochure with "from ₹" prices (marketing/brochures/publishing-support/, kept out of git). ☐ unique page image
  (still reuses Research Assistance image). ☑ demo OJS journal built 2026-12-16 at E:\dsa-ojs-demo (portable XAMPP + OJS 3.5.0-7,
  localhost:8090, Start/Stop-Demo.bat, guide PDF inside); ☐ owner to copy it to the spare laptop as C:\DSA-Journal-Demo. ☑ Research Assistance reworded 2026-12-16 (guidance, no drafting/impact factor/UGC Care).
- ☑ **Course fees** live 2026-12-24: starting batch fees per month on all 18 courses (set in `tools/faqs.py`; no hourly rate or course total on the site).
- ☑ **AI for Your Profession** page live 2026-12-24 (programmes/ai-for-your-profession.html, 9th programme, own picture).
- ☑ **Pricing page** live 2026-12-25 (pricing.html, under Explore; course cards no longer show prices; Code Champs ₹1,999–4,999). Launch offer to 31 Jan 2027 (₹3,999–7,999; regular ₹4,999–9,999); visible prices switch by themselves. ☐ **1 Feb 2027 · Claude:** rebuild + publish so Google data and FAQs show the regular fees, edit the offer lines in the fees blog post and Company_Info.txt; ☐ **You:** re-sync Chatbase now and again on 1 Feb.
- ☑ **Tab icon** 2026-12-24: designer's navy A on a white tile (site, portal, HR). ☑ **Demo class booking** live 2026-12-24 (book-demo.html, Admin → Demo Classes; SQL demo-booking.sql run; Mon–Fri, 8 slots, no 1:00 pm). ☑ 25 Dec, 29 Dec and 1 Jan blocked (by SQL; checked live); ☑ Block button on Admin → Demo Classes works (14 Jan blocked with it, checked live); ☑ test booking checked end to end by owner 2026-12-24. ☑ Qualifying questions live 2026-12-30: slot held, owner reads the answers and confirms or cancels in Admin → Demo Classes.
- ☑ **Software solutions** page live 2026-12-17 (solutions.html, Explore menu + footer): Tagwright (ex-LabelSuite) at
  Sai Sri Labels, 1 lakh labels/day, factory photos, timeline from CHANGELOG. ☑ 90 s workflow film (assets/video/, 6.9 MB) replaced the old
  LabelSuite screenshots 2026-12-17. The masters are in exports/tagwright-film/ (git-ignored). The film source is in
  E:\dsa-scratch\tagwright\film (film.html + render.py; uses the owner's AI clips, real app captures and demo QR codes only).
- ☑ **Chatbase** — `docs/Company_Info.txt` re-uploaded 2026-12-21 (leadership answer checked) and re-synced 2026-12-24 (prices, AI for Your Profession, demo booking). ☐ owner to re-sync (demo request wording changed 2026-12-30).
- ◐ **College MoU (MOU-001)** — draft 1 saved 2026-12-24, on hold; not sent. Details and open decisions in `docs/private/mou/`. ☐ revisit early Feb 2027, after the internship ends.
- ☐ **App signing key backup** — copy `docs/private/app-signing/` somewhere private (Drive / USB); losing it means no
  more Play updates under the same key. (App builds: GitHub Actions → Build student app; build 8 = Materials screen.)

### Open — Claude

- ☑ Every text lesson has a teaching figure (149 added 2026-12-05 via `tools/diagrams/figkit.py` + `figspecs/<course>.py`; tap to enlarge in the portal).
- ☑ Portal icons: emoji → brand outline SVG icons (2026-12-05); app emoji → Material outline icons (2026-12-06).
- ☐ **January posts** — "Your first data science portfolio" and "Python interview questions for freshers" are written and
  approved, held as drafts (not deployed). Publish on your word, portfolio first (the Python post links to it).
- ☑ **Weekly website report** (2026-12-23): `tools/ga_report.py` (GA4 property 565579549, signed in as the owner, read-only; files in docs/private/analytics) runs every Monday 09:00 via Windows task "DSA weekly website report" → opens `exports/analytics/ga-report-<date>.html`. ☐ You: define internal traffic (office IP) in GA; ☐ delete unused service account `dsa-ga-report` in Google Cloud.
- ☐ **Search Console recheck** ~25 Dec 2026; **PageSpeed** re-run early January (free quota used up on 2026-12-07).

**On hold (your call):** HR / fingerprint attendance site (hr.datascienceacademia.in) stays idle while there are no offline
students or trainers; offer letters as new interns pay; registration check / nudge.

Legend: **You** = needs your account/decision · **Claude** = ask and it gets done · ☐ open · ☑ done

---

## 1. This week — indexing, local search, trust (highest impact)

- ☑ **You · Google Search Console** — done 2026-11-19 (see §3). Was: add a *URL-prefix* property for
  `https://datascienceacademia.in/`, then **Sitemaps → submit**
  `https://datascienceacademia.in/sitemap.xml`.
  https://search.google.com/search-console
  If you choose the *HTML tag* verification, send the `google-site-verification` token → Claude adds
  it to `src/templates/base.html` and redeploys.
- ☑ **You · Bing Webmaster Tools** — datascienceacademia.in added 2026-11-23, sitemap 53 URLs, IndexNow; Bing Places imported from GBP (weekly sync).
  https://www.bing.com/webmasters
- ☐ **You · Google Business Profile** — new address (Rajakilpakkam, 600073) set Nov 2026 — confirm the listing shows it; keep name, address,
  phone (+91 91764 98814) and hours (Mon–Sat 9:00–19:00) identical to the site.
  https://business.google.com/
- ☐ **You · Refresh social previews** for links shared before the rebuild:
  LinkedIn https://www.linkedin.com/post-inspector/ · Facebook/Instagram
  https://developers.facebook.com/tools/debug/ ("Scrape again").
- ☑ **Inherited claims** — owner confirmed 2026-11-23 that "10+ colleges", "100% would recommend" and "recognised by hiring partners" are true (kept). Was: confirm (edit or keep):
  | Claim | Where | Live page |
  |---|---|---|
  | "10+ colleges represented", "100% would recommend" | `src/pages/testimonials.html` | /testimonials.html |
  | "DSA AI Mastery Certificate — recognised by hiring partners" | `programmes-data.js` → `ai-mastery.outcomes` | /programmes/ai-mastery.html |
  | Director shown as "DS" (unnamed) on About, but Ajay Mukund S is named on Blog/Projects/Testimonials | `src/pages/about.html` | /about.html |
- ☑ **You · Test the enquiry form end-to-end** — done 2026-11-19, arrives at info@ in Zoho.
  WhatsApp button tested on a phone 2026-11-19 ✓.
- ☑ **You · Chatbase assistant** — `docs/Company_Info.txt` re-uploaded 2026-11-19 (auto-synced; Playground
  answers on Code Champs ages, AI-901 and the office address checked OK). Re-upload whenever Company_Info.txt changes.

## 2. Next — measurement and automation

- ☑ **Analytics** (2026-11-23): GA4 G-KK7SGHVKSE via Google tag GTM-K7TB3NBD, key events generate_lead / whatsapp_click / phone_click, linked to Search Console; Microsoft Clarity zi01v79mv9; Bing Webmaster + IndexNow; privacy.html. Was: decide GA4 (https://analytics.google.com) or Plausible
  (https://plausible.io). Send the measurement ID; Claude wires it into `base.html` with events for
  form submit, WhatsApp click, phone tap and "Enrol / enquire" clicks. Until then PageSpeed's
  "real users" panel stays empty and enquiries can't be attributed to pages.
- ☑ **Deploy via GitHub Actions** (Nov 2026: lean artifact, ~30 MB; builds still run locally) — was: **Claude · Build on GitHub Actions** — workflow that runs `tools/build.py` + `tools/check_site.py`
  on every push and deploys the output (Pages source switches from "branch" to "GitHub Actions").
  Removes the "remember to run build.py" step and lets you edit `*-data.js` in the GitHub web UI.
  Requires your OK to change Settings → Pages → Source.
- ☐ **Claude · Periodic checks** — (last: PageSpeed 100 mobile 2026-12-04; full lesson check 2026-12-05; live sitemap check 2026-12-07 — all 58 URLs 200) re-run PageSpeed monthly; run `python tools/check_site.py` after
  every content change (0 errors expected).

## 3. Custom domain — datascienceacademia.in

Bought 2026-11-10 at Hostinger (`.in` + `.com`, owner Ajay Mukund S, expire 2029-11-10, auto-renew on).

- ☑ **You** — DNS at Hostinger: 4 `A` + 4 `AAAA` records to GitHub Pages, `CNAME www → ajaymukund.github.io`,
  GitHub domain-verification `TXT` (`_github-pages-challenge-ajaymukund`).
- ☑ **Claude** — `SITE["url"]` in `tools/build.py`, `CNAME` file, rebuilt pages + OG images, redeployed.
- ☑ *Enforce HTTPS* on (Let's Encrypt cert, auto-renewed by GitHub).
- ☑ Supabase Auth Site URL + redirect URL set to the new domain; project resumed (it had auto-paused) and a
  daily keep-alive runs in `.github/workflows/supabase-keepalive.yml`.
- ☑ `datascienceacademia.com` → 301 to `https://datascienceacademia.in` (Hostinger *Redirects*).
- ☑ Zoho Mail Free (India): mailbox `ajay@`, aliases `info@`, `admissions@`, `careers@`, `internships@`;
  MX, SPF, DKIM (`zmail`, 2048-bit, verified), DMARC `p=none` (reports to `ajay@`). Site shows `info@`.
- ☑ Formspree (form `xdaypadg`) → *Workflow* → *Email* → Send to `info@datascienceacademia.in` (verified under
  *Linked Emails*; free plan = one recipient). Test enquiry from /contact.html arrived in Zoho 2026-11-19.
  Keep CAPTCHA disabled (the contact form submits via fetch).
- ☑ Google Search Console (2026-11-19, account ajaymukund1998@gmail.com): *URL-prefix* property
  `https://datascienceacademia.in/`, verified by `googleea0570a9b97a9835.html` in the site root — **never delete it**.
  `sitemap.xml` submitted: Success, 51 pages. Old `ajaymukund.github.io/datascienceacademia/` property kept (301s).
- ☑ Google Business Profile (2026-11-19): description, opening date, hours, address 52/1A, website; all 61
  unreplied reviews answered; site shows 4.9 ★ / 91 reviews (`SITE["google_rating"/"google_reviews"]` — update
  when they change) + "Review us on Google" in the footer. Newest review is Dec 2024 → ask 2025–26 students.
- ◐ **Apple Business** (2026-11-24): domain www verified (keep www DNS as A/AAAA + TXT, no CNAME); location "Data Science Academia" submitted for review (up to 5 days), address 52/1A First Floor, hours Mon–Sat 9–19, About in English + Tamil. **You:** add logo + cover (Go to Brand), 3–5 real photos, a "Learn more" action → contact.html; check the place card in Apple Maps once approved.
- ☐ **You** — social bios + directories from `docs/listings-bios.md` (Instagram, LinkedIn, YouTube ☑ 2026-11-22; Justdial paid plan ₹54k/yr declined — free listing only if offered);
  rebuild the student app (`dsa_app`) with the new certificate URL.
- ☑ **DMARC** — `p=quarantine` live 2026-12-07 (Google + Cloudflare DNS confirm). Claude read 4 Google reports (30 Nov–4 Dec 2026, 21 emails): all from Zoho, SPF + DKIM (selector zmail) pass, nothing spoofed. **You:** Hostinger TXT `_dmarc` → `v=DMARC1; p=quarantine; rua=mailto:ajay@datascienceacademia.in`; any new sender (e.g. Supabase SMTP) must go through Zoho. If Hostinger's
  nameservers still serve TXT records intermittently, move DNS (not the domain) to Cloudflare.
- ☐ Optional: put Cloudflare (free) in front → long cache lifetimes (the one remaining PageSpeed
  insight GitHub Pages cannot fix), Brotli, and analytics without cookies.

## 4. Content & SEO growth (compounds more than further tuning)

- ☐ **Blog cadence** — 8 posts Nov 2026 (incl. fees in Chennai + AICTE internships, 2026-11-23). Dec 2026: Power BI interview questions + final-year ML project (live 2026-12-05), SQL interview questions + Excel skills for analysts (live 2026-12-07); indexing requested for all four 2026-12-07. Jan 2027: first data science portfolio + Python interview questions for freshers (approved drafts, awaiting covers). Keep ~2 posts/month. Next idea: statistics interview questions for data roles. New post checklist: cover in `source-images/Website Images/` → `tools/optimize_images.py` → `tools/make_og.py` → build. Original note: aim for 2 posts/month targeting real searches, e.g.
  "data science course fees in Chennai", "AICTE internship for CSE students — how it works",
  "Power BI vs Tableau for analysts", "Python vs R for beginners", "how to prepare for AI-900".
  Add to the top of `content/blog-data.js` (newest first) → rebuild → push. New posts get their own
  page, OG image and sitemap entry automatically.
- ☑ **Course pages** — FAQs, roles and "who this is for" live 2026-11-18. Batch dates in Google results: dropped — Google retired Course Info rich results in 2025 (dates stay in the structured data for other engines).
- ☐ **Fees** — if you decide to publish fees, add `price`/`priceCurrency` to the Course `offers`
  in `src/templates/detail-course.html` (currently deliberately omitted).
- ☐ **Proof** — student outcome stories per cohort (placements, projects), Google reviews link on
  the testimonials page, more testimonials from the Mastery Track / corporate clients.
- ☐ **Video** — embed YouTube intros on course pages (lazy `lite-youtube` style; ask Claude).
- ☐ **Local citations** — consistent name/address/phone on Justdial, Sulekha, UrbanPro, LinkedIn
  company page, Facebook page; AICTE/college partner pages linking back.
- ☐ **Tamil landing page** (optional) — a short Tamil summary page with `hreflang` if you target
  Tamil-language searches.

## 5. Maintenance — how to change things

```bash
pip install -r tools/requirements.txt        # once
python tools/optimize_images.py              # when photos change (source: source-images/ …)
python tools/brand_assets.py                 # when the designer's logo files change (icons, favicons, brand kit)
python tools/make_og.py                      # when titles/images change
python tools/build.py                        # ALWAYS after editing src/ or content/*-data.js
python tools/check_site.py                   # must report 0 errors
python tools/serve.py                        # preview http://127.0.0.1:8765/
git add -A && git commit -m "…" && git push  # deploy (Pages rebuilds in ~1–2 min)
python tools/indexnow.py                     # after the deploy: tell Bing which pages changed
```

- Content lives in `content/courses-data.js`, `programmes-data.js`, `blog-data.js`, `cc-levels-data.js`,
  `projects-data.js`, `testimonials-data.js`; page copy in `src/pages/`; nav/footer/head in
  `src/templates/`; contact details & site URL in the `SITE` dict in `tools/build.py`.
- Keep `docs/Company_Info.txt` in sync with the site (it feeds the chat assistant and `llms.txt`).
- Do **not** edit the generated HTML at the root or in `courses/`, `programmes/`, `blog/`,
  `codechamps/` — the next build overwrites it.
- Fonts: `tools/fetch_fonts.py` then `tools/font_fallbacks.py` if the font set ever changes.
- Copyright year updates automatically at build time.

## 6. Housekeeping (low priority)

- ☐ The original source images (now in `source-images/`, ~80 MB) are no longer
  referenced by any page; move them out of the deploy branch (or to Git LFS) to slim the repo.
- ☐ Delete `archive/` (old-site backup zip) once you are confident nothing is missing.
- ☑ Root folder reorganised (Nov 2026): `content/`, `source-images/`, `docs/`, `apps/`, `marketing/`, `archive/`.
- ☐ `apps/` and `marketing/` are unrelated to the website
  and are published by Pages (blocked in `robots.txt`); consider a separate repo.
- ☐ Portal pages (`login.html`, `student/`, `admin/`) still use the old `portal.css` look — restyle
  to the new design system if consistency matters (they are behind sign-in / noindex).
- ☑ `verify.html` is a normal site page (src/pages/verify.html) since 2026-12-05.

## 7. Ideas for later

- Downloadable syllabus PDFs per course (lead magnet: email in exchange for the PDF).
- Course comparison table / "find my course" quiz on `courses.html`.
- WebMCP annotations on the enquiry form (Lighthouse "Agentic Browsing" audit) once the spec settles.
- Newsletter sign-up (the social-automation brand notes list several lead magnets — link them).
- Event schema for bootcamps / free trial sessions with dates.

---

### Reference

- Repo: https://github.com/AjayMukund/datascienceacademia · Pages settings:
  https://github.com/AjayMukund/datascienceacademia/settings/pages · Deployments:
  https://github.com/AjayMukund/datascienceacademia/deployments
- Live: https://datascienceacademia.in/ · sitemap `/sitemap.xml` · `/llms.txt`
- Validators: PageSpeed https://pagespeed.web.dev/ · Rich Results
  https://search.google.com/test/rich-results · Schema https://validator.schema.org/
- Build docs: `README.md`
