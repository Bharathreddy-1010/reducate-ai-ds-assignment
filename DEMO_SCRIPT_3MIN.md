# 3-Minute Demo Script — Pitching to a University Vice Chancellor

**Goal:** Plain, non-technical language. Show **why on-device AI matters for university data**, prove it **works live without the internet**, and show **honesty over hype**.  
**Setup before recording:**
- Open terminal → Ollama running, `streamlit run app.py`, browser open at `http://localhost:8501` in clean light theme (`Clear chat` clicked).
- Optional: Turn off Wi-Fi or mention calmly that no cloud API is called — *even more convincing on screen!*
- Keep the sidebar open so the VC can see **`Runs fully on this laptop`**, **`qwen2.5:3b`**, **`130 pages indexed`**, and live **`Memory used`**.

---

## `[0:00 – 0:30]` The Hook — Why On-Device AI Matters to a VC

> *"Good morning, sir/ma'am. Every university today has thousands of pages of student data, exam rules, placement reports, and accreditation documents. Staff and students want quick answers — but uploading internal university files to public cloud AI tools raises a real privacy problem: where does your data go, who owns it, and what if the AI makes up a rule?*
>
> *What you're seeing on my screen right now is a working AI assistant built for a campus — and notice the blue badge at the top: **it runs completely on this laptop.** No cloud, no paid API, no student or exam record ever leaves your campus."*

---

## `[0:30 – 1:25]` Live Demo #1 — Grounded Answer With Proof

**[Action: Click Example 1 in the sidebar — `"How many total credits are proposed for the four-year B.Tech AI and DS program?"`]**

> *"I loaded the official 157-page AICTE B.Tech AI & Data Science curriculum. Let's ask how many total credits are required for the degree.*
>
> *(Wait ~3–5 seconds as answer appears.)*
>
> *It found the answer locally: **163 credits, PDF Page 15**, in just a few seconds. Now notice what makes this safe for a university: right under the answer, any dean or student can click **'View source passage'**..."*

**[Action: Click `View source passage` to expand the exact passage.]**

> *"...and read the exact paragraph from the PDF that the answer came from. No black box — every fact is traceable to a page."*

*(Bonus 10-second click if running fast: click Example 2 — `"What are the passing marks and weightage for theory courses?"` — to show it handles academic rules too.)*

---

## `[1:25 – 2:05]` Live Demo #2 — Honesty Over Guessing ("Not Found")

**[Action: Click Example 3 in the sidebar — `"What is the annual tuition fee for B.Tech AI and DS at VIT Vellore?"`]**

> *"Now the question every Vice Chancellor should ask: what happens when someone asks something that isn't in the document? Here I'm asking for VIT Vellore's tuition fee — which is not in this AICTE PDF.*
>
> *(Wait ~3 seconds for the calm slate card.)*
>
> *Look at that card: **'Not found in the document.'** It didn't guess a fee, didn't quote a number from the internet, and didn't attach a misleading page link. On a real campus, that single behavior prevents costly wrong advice to parents and students."*

---

## `[2:05 – 2:35]` Cost, Privacy & Honest Measurement

**[Action: Point cursor lightly toward the sidebar (`Model: qwen2.5:3b`, `Memory used: ~2.3 GB`).]**

> *"Two numbers matter for your budget and IT team. First, it runs inside roughly **2.3 GB of memory** on an ordinary 8 GB laptop — no expensive GPU servers or monthly per-student AI bills. Second, we measured it honestly on 25 real test questions: **84% accuracy**, **zero made-up answers on out-of-document questions**, and **4.4 seconds** average reply time — while honestly logging the 2 table-reading mistakes so we know exactly what to improve next."*

---

## `[2:35 – 3:00]` Close — Tie to Coding Pro / AI-Enabled Campus

> *"With Coding Pro's AI-enabled campus, imagine this same private assistant trained on **your** university's own handbooks, syllabus, and placement policies — sitting safely inside your campus machines, helping students, faculty, and accreditation teams in seconds, with full proof and zero data leakage.*
>
> *Thank you — I'd love to show you how this runs on one of your own policy documents."*

---

### Quick Recording Tips
- Speak slightly slower than normal; let the **`View source passage`** and **`Not found in the document`** card sit on screen for 2 full seconds.
- Glance at the **sidebar `Memory used`** after Example 1 — it updates live from `~80 MB` to `~2.3 GB`, which looks awesome and genuine on video!
- Remember: the **3-minute demo video** is *separate* from the **1–2 minute personal intro interview** (Assignment Book Rule 4: camera on, face visible, no script reading).
