# Google Play — production access application

**Submitted 2026-12-25 23:06; in review.** The real form has 300 characters per answer. Answers as supplied to the owner
(the owner may have trimmed them before submitting):

- **Recruitment:** We invited 29 students from our December 2026 internship batch at Data Science Academia, our training institute in Chennai, India. They are the kind of students the app is built for. We sent them the opt-in link directly. We did not use a paid testing provider. (Ease: Easy)
- **Engagement:** Testers signed in with their student accounts and used the app as our students would: reading lessons, taking quizzes, checking their progress and finding class materials. This matches the use we expect in production, because real users will be students taking the same courses.
- **Feedback:** We collected feedback in our interns' WhatsApp group and by talking to them directly. The main point was that they could not find their class materials in the app. We added a Materials tab to the bottom bar and released it to testers in build 10. Interns then confirmed they could find them.
- **Audience:** Students enrolled with Data Science Academia, a training institute in Chennai, India. They are mainly college students and early-career professionals learning Python, data analysis, machine learning and related subjects. They sign in with a student account from our website portal.
- **Value:** Students can study their enrolled courses on their phone: written lessons with code examples and diagrams, quizzes with instant marking, class materials and progress tracking. Progress syncs with our website portal, so they can switch between laptop and phone. Free, with no ads or in-app purchases. (Installs: 0 - 10K)
- **Changes:** Interns told us they could not find their class materials in the app. We added a Materials tab to the bottom bar, so notebooks and slides are one tap away, and released it to testers in build 10. Interns then confirmed they could find their materials.
- **Readiness:** At least 12 testers stayed opted in for the full 14 days. The main problem they reported was fixed in build 10, and they confirmed the fix. The app uses the same accounts, lessons and quizzes as our website portal, which is already live and used by our students. (Optional, only if true: Android vitals shows no crashes.)

The longer first draft is kept below for reference.

Apply from **Dashboard → Apply for production** once the 14-day closed test is complete (earliest ~25 Dec 2026).
The question structure comes from Google's help page. Exact wording and options are visible only in Play Console, so
adjust if they differ. Lines marked **[FILL]** need real tester feedback. Don't invent any.

---

## Part 1 — About your closed test

**1. How easy was it to recruit testers?**
→ *Effortless* / *Easy* (pick the top or second option). Our own interns joined on the first day.

**2. Describe the engagement you received from testers.**

> We invited 29 students from our December 2026 internship batch at Data Science Academia, the same students the
> app is built for. At least 12 opted in on the first day the test went live and stayed in. They signed in with their existing student
> portal accounts and used the app as part of their coursework: reading text lessons with code examples and diagrams,
> attempting the quizzes at the end of each module, marking lessons complete, tracking progress on the dashboard and
> browsing the course catalogue. Phone and tablet users both took part (portrait on phones; tablets rotate).
> Their usage matched what we expect in production, because production users will be the same kind of student
> following the same courses. **[FILL: anything that differed, e.g. "most used the app in short evening sessions" or
> "quizzes were used more than we expected"]**

**3. Summarise the feedback you received and how you collected it.**

> We collected feedback through our interns' WhatsApp group, the feedback email shown on the testing page
> (info@datascienceacademia.in) and direct conversations during internship sessions.
> The main point raised was that interns could not find their class materials in the app. After we added a Materials tab,
> interns confirmed that they can find them.
> **[FILL: 1–3 more real points from the replies to the 24 Dec WhatsApp message]**

---

## Part 2 — About your app

**1. Who is the intended audience?**

> Students enrolled with Data Science Academia, a data science training institute in Chennai, India. They are mainly
> college students (16+) and early-career professionals learning Python, data analysis, machine learning, Excel,
> Power BI, Tableau and related subjects. Most are in India and use Android phones. The app needs a student account
> created on our website portal.

**2. How does your app provide value to users?**

> The app lets our students study their enrolled courses on their phone or tablet instead of needing a laptop.
> Students get structured, written lessons with code examples, diagrams and practice exercises, module quizzes with
> instant marking and explanations, and progress tracking across every course they are enrolled in. Content and
> progress sync with our website portal, so a student can start a lesson on a laptop in class and continue on the
> phone during the commute. It is a free companion to courses students already take with us, with no ads and no
> in-app purchases.

**3. Estimated installs in the first year**
→ the **lowest range** offered (e.g. 0–10K). Our students number in the hundreds to low thousands.

---

## Part 3 — About your production readiness

**1. What changes did you make based on what you learned from the closed test?**

> Before and during testing we fixed lessons that showed no content: the app now renders our written lessons and
> quizzes in full instead of expecting a video for every lesson. We let tablets rotate (phones stay portrait) and
> centred the layout on wide screens so it reads well on tablets. We also fixed a duplicated label on the Explore
> screen and corrected the institution name on the profile screen.
> During the test, interns told us they could not find their class materials in the app. We added a Materials tab to the
> bottom bar and released it to testers in build 10 on 21 December. Interns have since confirmed that they can find
> their materials.

**2. How did you decide the app is ready for production?**

> At least 12 testers stayed opted in for the full 14 days and used the core flows (sign-in, lessons, quizzes, progress)
> on a range of real phones and a tablet. **[FILL: "with no crashes reported in Play Console's Android vitals" if that's
> true; check Monitor and improve → Android vitals → Crashes and ANRs]**. All reported issues were fixed or are minor.
> The app's content and accounts already run in production on our website portal, which our students use daily, so the
> app is a new front end on a backend that is already proven.

---

## Before submitting, check

- [ ] At least 12 testers still opted in (Dashboard tick still green)
- [ ] Android vitals → no crash clusters (or explain them)
- [ ] Owner confirms the usage claims in Part 1 Q2 and Part 3 Q2 (which features testers used; phones and tablets)
- [ ] Every **[FILL]** replaced with real notes
- [ ] Reviewer account (Demo Student) still works and is enrolled in Python
