# Google Play listing pack — Data Science Academia (student app)

Everything to paste into Play Console for the student app, listed as **Data Science Academia** (phone label "DSA Student") (package `com.datascienceacademia.student`).
Work through the sections in the order Play Console shows them. Prepared 10 Dec 2026.

---

## 1. Create app

| Field | Answer |
|---|---|
| App name | **Data Science Academia** |
| Default language | English (India) – en-IN |
| App or game | App |
| Free or paid | Free (can never be changed to paid later; fine — fees are paid outside the app) |
| Declarations | Tick both (Developer Program Policies, US export laws) |

---

## 2. Store listing (Grow → Store presence → Main store listing)

**App name** (max 30): `Data Science Academia` (owner's choice 2026-12-10; the name under the icon on phones stays "DSA Student")

**Short description** (max 80):
```
Your Data Science Academia lessons, quizzes, attendance and certificates.
```

**Full description** (max 4000):
```
The official app for students of Data Science Academia, Chennai. Everything for your course is in one place: lessons, quizzes, live-class attendance and certificates.

LEARN AT YOUR OWN PACE
• Lessons for your course, from Python and SQL to Machine Learning, Deep Learning, Generative AI and more
• Clear written lessons with code examples, diagrams and practice exercises
• Practise in Google Colab or with downloadable practice files
• A quiz at the end of each module to check your understanding
• Your progress is saved, so you continue exactly where you stopped, on your phone or on the website

ATTENDANCE FOR LIVE CLASSES
• Join your batch once with the code your trainer gives you
• Mark attendance in each live session with the class code
• See your attendance percentage and whether you're on track for your certificate

CERTIFICATES
• See the certificates you have earned
• Share a verification link that lets anyone confirm your certificate is genuine

YOUR ACCOUNT
• Sign in with your Data Science Academia student account
• Add a profile photo and update your name
• Delete your account at any time from Profile → Delete account

WHO IS THIS APP FOR?
This app is for learners enrolled in a Data Science Academia course, internship or programme. Your trainer will give you your batch join code. New to Data Science Academia? Visit datascienceacademia.in to explore our courses.

No ads. No in-app purchases.

Data Science Academia
No. 52/1A, First Floor, Madambakkam Main Road, Rajakilpakkam, Chennai 600073
datascienceacademia.in · info@datascienceacademia.in
```

**Graphics** (files in `marketing/play-store/out/`, made by `marketing/play-store/make_play_graphics.py`):

| Asset | File / what to do |
|---|---|
| App icon 512×512 | `play-icon-512.png` |
| Feature graphic 1024×500 | `play-feature-graphic-1024x500.png` |
| Phone screenshots (2–8, portrait) | `out/screenshots/1-dashboard-1080x1920.jpg` … `5-quiz-1080x1920.jpg` (build 6, reviewer account renamed "Demo Student"). Play needs exactly 9:16, so the phone shots are framed on navy at 1080×1920. Profile left out (shows the reviewer email); Attendance/Certificates left out (empty states). The same 5 files fit the 7-inch and 10-inch tablet slots if Play insists on them |
| Tablet screenshots (7-inch and 10-inch) | `out/screenshots-tablet/1-dashboard-1350x2400.jpg` … `5-quiz-1350x2400.jpg`: real Realme Pad X shots (portrait), framed at 9:16. Same 5 files in both slots |

**Category & contact** (Store settings):

| Field | Answer |
|---|---|
| App category | Education |
| Tags | Education, Online courses (pick what Play offers closest) |
| Email | info@datascienceacademia.in |
| Phone | +91 91764 98814 |
| Website | https://datascienceacademia.in |

---

## 3. App content (Policy → App content)

### Privacy policy
`https://datascienceacademia.in/privacy.html`

### App access
**All or some functionality is restricted** → Add instructions:

| Field | Answer |
|---|---|
| Name | Reviewer account |
| Username | *(the reviewer account email — see §5)* |
| Password | *(type it here only — never stored in the repo)* |
| Other information | `Accounts are created by students on datascienceacademia.in; this test account is already enrolled in a course. Open Explore or Dashboard to see lessons and quizzes. Attendance needs a live class code, so that tab shows the student's record only.` |

### Ads
**No, my app does not contain ads.**

### Content rating (IARC questionnaire)
- Email: info@datascienceacademia.in · Category: **Reference, News, or Educational** (if not offered: "All other app types")
- Violence, fear, sexuality, language, controlled substances, crude humour, gambling: **No** to all
- Does the app let users interact or exchange content with each other? **No** (the app has no chat or comments)
- Does it share the user's location with others? **No**
- Does it allow purchases of digital goods? **No**
- Is it a web browser or search engine? **No**
- Expected result: **Everyone / PEGI 3 / 3+**

### Target audience and content
- Target age groups: **16–17** and **18 and over** (interns and college students; Code Champs children don't use this app).
  Don't tick under-13 — that brings in the Families policy.
- Appeal to children? **No**.

### News app: **No**  ·  Government app: **No**  ·  Financial features: **None**  ·  Health: **No health features**

### Advertising ID
**No** — the app doesn't use the advertising ID (no ads or analytics SDKs).

### Data safety

**Overview**
| Question | Answer |
|---|---|
| Does your app collect or share any of the required user data types? | **Yes** |
| Is all of the user data collected by your app encrypted in transit? | **Yes** |
| Do you provide a way for users to request that their data is deleted? | **Yes** |
| Account creation | Students sign up on the website and sign in to the app with **username (email) and password**. Pick that login method; if Play asks whether accounts can be created *in the app*, the honest answer is no (website only). Give the **delete URL** below either way |
| Delete account URL | `https://datascienceacademia.in/delete-account.html` |

**Data types — tick these, all "Collected", none "Shared":**

| Data type | Required or optional | Purposes |
|---|---|---|
| Personal info → **Name** | Required | App functionality, Account management |
| Personal info → **Email address** | Required | App functionality, Account management |
| Personal info → **User IDs** | Required | App functionality, Account management |
| Photos and videos → **Photos** | Optional (profile photo) | App functionality, Account management |
| App activity → **App interactions** (lesson progress, quiz results, attendance) | Required | App functionality |

For each: *Is this data processed ephemerally?* **No** · *Collected or shared?* **Collected only**.
Not shared: Supabase (database host) is a service provider acting for us, which Play does not count as "sharing".

Video lessons play through the embedded YouTube player; YouTube's own data handling is covered by Google's policy and isn't declared as data our app collects. If Play's review asks about it, add App activity → *Other actions* for "Analytics", and tell Claude.

---

## 4. Closed testing (Test and release → Testing → Closed testing)

1. **Create track** → name it `Interns`.
2. **Testers** → *Create email list* `DSA interns Dec 2026` → paste the comma-separated Gmail list
   (Claude builds it from the interns' replies; kept in `docs/private/`, not here).
3. **Feedback URL/email**: info@datascienceacademia.in.
4. **Create release** → upload the latest `.aab` from GitHub Actions (*Build student app*, artifact `…-build<N>.aab`).
   - **App signing**: choose **"Use Google-generated key"** (default). Our key in `docs/private/app-signing` becomes the
     *upload key* — keep it backed up.
   - Release name: `1.0.0 (build N)` · Release notes: `First test release for Data Science Academia interns.`
5. **Countries**: India (add others only if needed).
6. Send it for review → once approved, copy the **opt-in link** (*Testers → How testers join*) and send it to the group.
7. **Day 1 → Day 14**: at least 12 testers must stay opted in for 14 days in a row. Keep a note of the bugs and ideas
   they send — the production application asks about them.

## 5. Reviewer account (do once, before submitting)

1. On the website, create a student account for Google's reviewer, e.g. `playreview.dsa@gmail.com` (a new Gmail) or a
   Zoho alias — not a real student and **never an admin account**.
2. Admin → Students → **+ Enroll** it in one course (e.g. Python) — **don't** add it to the ML internship batch, so it
   stays out of the attendance register.
3. Sign in on your phone once to check lessons open. Use it for the screenshots too.

## 6. After 14 days — apply for production

Dashboard → *Apply for production*. Expect questions like: how you recruited testers (interns of the current batch),
how engaged they were, what feedback you got and what you changed, and why the app is ready. Claude drafts the answers
from the feedback notes.

## Later (not needed now)
- Organisation account after incorporation (removes the 12-tester rule for future apps, shows the company address).
- Fix the legal-name typo if Payments support hasn't by then.
