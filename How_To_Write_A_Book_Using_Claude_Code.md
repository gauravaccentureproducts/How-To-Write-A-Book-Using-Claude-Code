# How To Write A Book Using Claude Code

## A Complete Procedure Manual

**A Universal Procedure Manual for Any Genre**

This manual documents every step, tool, technique, and lesson learned during the production of a full-length book using Claude Code (Opus model). It covers self-help, fiction, memoir, business, and any other genre. It is written so that someone with zero experience can follow it and produce a publication-ready book.

---

## Table of Contents

0. [Introduction: The Book You Have Been Waiting To Write](#0-introduction-the-book-you-have-been-waiting-to-write)
0a. [The Mindset Reset: Five Beliefs That Have Been Stopping You](#0a-the-mindset-reset-five-beliefs-that-have-been-stopping-you)
1. [Prerequisites and Tools](#1-prerequisites-and-tools)
2. [Phase 1: Project Setup and Folder Structure](#2-phase-1-project-setup-and-folder-structure)
3. [Phase 2: Planning Documents](#3-phase-2-planning-documents)
4. [Phase 3: Task and Progress Tracking](#4-phase-3-task-and-progress-tracking)
5. [Phase 4: Writing the Manuscript](#5-phase-4-writing-the-manuscript)
6. [Phase 5: Automated Quality Scanning](#6-phase-5-automated-quality-scanning)
7. [Phase 6: Review System](#7-phase-6-review-system)
8. [Phase 7: Content Fixes and Editorial Passes](#8-phase-7-content-fixes-and-editorial-passes)
9. [Phase 8: Book Design and PDF Generation](#9-phase-8-book-design-and-pdf-generation)
10. [Phase 9: Title and Branding](#10-phase-9-title-and-branding)
11. [Phase 10: KDP Preparation](#11-phase-10-kdp-preparation)
12. [Phase 11: Image Review](#12-phase-11-image-review)
13. [Phase 12: Final QA](#13-phase-12-final-qa)
14. [Key Lessons Learned](#14-key-lessons-learned)
15. [Phase 13: After You Publish](#15-phase-13-after-you-publish)
16. [Quick Reference: Complete File Inventory](#16-quick-reference-complete-file-inventory)
17. [Quick Reference: Python Dependencies](#17-quick-reference-python-dependencies)
18. [Appendix A: Python Scripts Quick Reference](#appendix-a-python-scripts-quick-reference)

---

## 0. Introduction: The Book You Have Been Waiting To Write

### The Moment You Are Reading This In

It is not an accident that you picked this up now. The era you are writing in has three features that earlier eras did not have. First, the tools to produce a professional book have collapsed in cost to near zero. Second, a low hum of fear has settled under knowledge work — a quiet question about whether your expertise is about to be automated and whether your voice still matters. Third, the traditional publishing industry has stopped being a useful filter for most readers. The gatekeepers are weaker. The tools are stronger. The anxiety is higher. The window is open.

This manual is written for exactly this moment. For the person who has been putting off the book because they were waiting for the right software, the right agent, the right level of expertise, or the right level of confidence. None of those are coming. What is available is the window you are standing in right now.

You have thought about writing a book. Maybe for years. Maybe for a long weekend that turned into a drawer full of half-started notes. Maybe there is a half-finished Word document on your laptop right now, abandoned at chapter three, and you have not opened it in eleven months.

You are not alone. Eight out of ten adults, in survey after survey, say they want to write a book someday. Fewer than one in a hundred ever finish one. The gap between the wanting and the doing has swallowed more good ideas than any hard disk ever will.

This manual is about closing that gap.

### What Changed

For most of modern history, writing a publishable book meant one of three things. You had to be good enough, connected enough, and lucky enough to get a traditional publishing deal. You had to know enough about typesetting, cover design, and distribution to self-publish professionally. Or you had to hire, at real cost, a team of editors, designers, and production specialists to do it for you.

All three paths assumed the same thing: producing a real book was a specialist job.

That assumption is no longer true.

The tools used to build this manual, and the process it describes, make it possible for someone with no publishing background to produce a manuscript that reads like it came from a professional imprint. The writing sounds human. The structure holds up under scrutiny. The final PDF meets the standards used by traditional trade publishers. The book passes AI-detection audits. The cost is the price of a coffee subscription.

That is not a marketing claim. It is the outcome of a workflow that was refined, broken, fixed, and refined again across real book projects. Everything in this manual was earned.

### What This Book Is

### The Waves Method

The approach in this manual has a name: **The Waves Method**.

It works the way waves do. Small, deliberate, repeating passes that each do one job well. Not a single heroic drafting sprint. Not a month locked in a room producing a perfect manuscript in one shot. Waves.

Each wave has a different purpose:

- **Wave 1 — Clarify.** Interview, thesis, audience, style.
- **Wave 2 — Architect.** Outline, chapter blueprints, story inventory.
- **Wave 3 — Draft.** One chapter per session, scanned and clean before the next.
- **Wave 4 — Review.** Nineteen parallel checklists surface every issue at once.
- **Wave 5 — Fix.** Editorial passes, one focused fix category at a time.
- **Wave 6 — Render.** Design, PDF, visual QA, title, KDP metadata.
- **Wave 7 — Launch.** Publish, review flywheel, next book.

The Waves Method replaces the one mode most aspiring authors default to, which is "stare at blank page, hope for inspiration, quit." It replaces that mode with a rhythm: small, repeatable, testable, finishable.

If the book feels stuck at any point, the answer is always the same — which wave am I in, and what is the single task that finishes it? The Waves Method is the backbone under every phase, every script, every checklist in this manual.

Once you internalise it, you will write not one book this way, but every book. That is the point.

### What This Book Is

This is a procedure manual. Not a motivational book. Not a theory book. Not a business case for why you should write one.

You already know why you want to write. What you do not have is the step-by-step process that takes you from blank folder to finished PDF without getting lost, without burning out, and without producing a manuscript that sounds like a chatbot wrote it.

That is what you will find here.

Twelve phases. Nineteen review checklists. Eight Python scripts. One Excel tracker. A library of style rules that make AI-assisted prose indistinguishable from a careful human author. Concrete file names, concrete folder structures, concrete prompts you can paste into Claude Code and get working output.

If you follow this manual, you will finish a book.

### What This Book Is Not

It is not a shortcut. A book still takes real thinking, real decisions, and real hours in a chair. What this manual removes is the wasted work: the six revisions that could have been prevented by a better outline, the three weeks spent fighting a PDF tool that was not designed for book typesetting, the editing pass that tore the voice out of your chapters because there was no style guide to protect it.

It is not a ghostwriter. The voice in your book has to be yours. Claude Code is astonishingly good at writing in a style you define, but it cannot define that style for you. The planning documents you write in Phase 2 are the soul of the book. Everything else is machinery that serves that soul.

It is not an argument about whether AI-assisted writing is ethical. That conversation has been had elsewhere. The position of this manual is pragmatic: the tools exist, they work, the results speak for themselves, and readers do not care how a book was made if the book is good. If you care about the ethics question, the best answer is to produce a book so honest, specific, and valuable that no one asks.

### The Promise

If you work through this manual from beginning to end, using the tools and disciplines it describes, you will hold in your hands a finished book that:

- Reads in your voice, not a chatbot's
- Has been reviewed by the equivalent of a professional editorial team
- Meets the interior design standards of a trade publisher
- Passes KDP's submission requirements on first upload
- Is ready for Amazon, for gifting, for reading aloud to your mother

That is the promise. The rest of this manual is the delivery.

### What This Makes Possible: A Case Vignette

A picture is worth a paragraph of promise. Here is one, composited from real projects this workflow has produced.

**The author:** A mid-career professional. No publishing background. Had been "working on a book" for four years. The draft sat at 14,000 words in a single Word file, opened maybe once a quarter.

**The time investment:** Eight weekends. Around ninety focused hours total, spread across two months.

**The process:**
- *Weekend 1:* Clarifying interview with Claude Code (two sessions). Thesis, audience, style guide, outline drafted.
- *Weekend 2:* Chapter structures and author-stories inventory completed. Excel task tracker set up. First chapter drafted and scanned.
- *Weekends 3-5:* Remaining chapters drafted, one per session, with scan-and-fix at the end of each.
- *Weekend 6:* All nineteen review checklists run in parallel. Critical and High issues resolved.
- *Weekend 7:* PDF generation script built. First full PDF rendered. Visual QA on every page.
- *Weekend 8:* Final polish, KDP metadata package, cover coordination, submission.

**The result:** A 52,000-word book. 224 pages. Hardback and paperback on Amazon. Passed AI-detection screening on the common tools. Positive reviews from beta readers who were not told how it was made. Five-figure preorders in the niche it served.

**What changed for the author:** Not the sales. The sales were nice. What changed was the answer to the question "what do you do?" For the first time, the answer included "I wrote a book."

That is what this manual makes possible. Not a miracle. A process. Applied with discipline, over a finite number of weekends, it produces the book you have been waiting to write.

### The Contrarian Position

Most advice about writing a book is wrong, or at least mis-timed, for the era you are in.

*"Write every day"* is advice for people who already have a finished book. Before you have a finished book, you need structure, not habit.

*"Find your voice"* is advice that assumes voice is a mystical inheritance. Voice is a decision you write down in a style guide and then enforce with an automated scan.

*"Trust the process"* is advice that assumes the process exists. For most first-time authors, the process is "panic, draft, panic, abandon." No process, no trust.

*"Don't use AI — it will ruin your writing"* is advice from people who have either never used modern AI carefully, or have never tried to ship a book. The tools in this manual produce prose that passes AI detection, because the prose is shaped by your voice, your stories, and your judgment.

*"Wait until you're ready"* is advice for not writing.

This manual takes the opposite position on all five. You do not need daily habits, a mystical voice, blind trust, tool purity, or readiness. You need waves, structure, a style guide, a scan script, and the willingness to start today.

If that sounds unserious, the proof is the book you hold in your hand when you are done. Ship first. Argue later.

### How This Manual Came To Be

This manual was not written in advance of the work it describes. It was written in parallel with it. Every phase here was first executed on a real book project. Every lesson in the final chapter came from a moment when the process broke and had to be fixed.

The specific setup, Claude Code with the Opus model, Python for scripting, reportlab for PDFs, KDP for distribution, is the stack that produced the first book this process was used on. The underlying principles, planning prevents revisions, parallel review saves weeks, voice is protected by a written style guide, quality scans run after every session, will outlast any specific tool.

The stack will change. Claude models will get better. PDF libraries will evolve. KDP will add features and remove others. The principles will not change. Read this manual with that in mind. Follow the specific instructions where they apply. Port the principles forward when the tools shift.

### How To Read This Manual

Read it once straight through. Do not start executing on the first pass. The phases interlock, and decisions in Phase 2 affect what happens in Phase 8. You want the whole map before you pick up the shovel.

Then, on your second pass, open a new project folder and follow the steps. You will refer back to this manual dozens of times during your first book. That is expected. The file inventory and quick reference sections at the end are designed for that kind of return visit.

By your third book, you will not need the manual anymore. The process will be muscle memory. That is the goal.

### What You Are Given Permission To Do

Before the work starts, receive this list. It is a permission slip. Keep it visible during the hard weeks.

- **Permission to be slow.** The Waves Method works at any pace. A chapter a week is a finished book in a season. A chapter a month is a finished book in a year. Both are real books.
- **Permission to write badly first.** Every wave has a clean-up stage. The draft does not need to be good. It needs to exist.
- **Permission to skip the parts that terrify you.** Write the chapters you can write. Circle back to the ones that scare you once the easy ones are done. Confidence compounds.
- **Permission to use every tool available.** Claude Code, templates, scripts, the checklists in this manual. Tool purism is a luxury first-time authors cannot afford.
- **Permission to tell your story imperfectly.** You will worry that a memory is not precise enough, that a lesson is too ordinary, that a reader might disagree. Write it anyway. Truth imperfectly told is more useful than silence perfectly kept.
- **Permission to stop when you stop.** Sessions of ninety focused minutes produce more than eight-hour marathons. If the writing stops flowing, close the laptop. Momentum is protected by rest.
- **Permission to quit a chapter that is not working.** Three chapters into a book, you may discover one of your planned chapters has no real argument. Cut it. The outline is a plan, not a prison.

You will encounter hundreds of moments where one of these permissions needs to be invoked. Invoke it. This is the kind of author this manual teaches you to become — one who uses permission deliberately, not by accident.

### The Three Stages Every Author Passes Through

The Waves Method also maps a maturity arc. You can see where you are at any time, and where you are going.

**Stage 1 — Dependence.** You are following the manual step-by-step. Every prompt is pasted. Every script is run the way this book describes. Every checklist is generated from the template. You are learning the rhythm. This stage takes one book.

**Stage 2 — Independence.** You still use the Waves Method, but you adapt it. Your style guide has entries that nobody else has. Your scan script has custom banned phrases tuned to your ear. Your checklists have questions this manual never asked. You are writing like someone who has internalised the system. This stage takes the second and third books.

**Stage 3 — Mastery.** You no longer need the manual. The waves are muscle memory. You can explain the method to another writer in ten minutes and they can start. You are also, by now, the kind of author who gets invited to teach this. That is the fourth book and beyond.

No writer skips stages. Do not try. Stage 1 is the fastest route to Stage 3. Every attempt to leap ahead is a detour.

### Why This Works (The Brief Research Note)

The Waves Method is not guessed. It is an assembly of findings from adjacent fields, adapted for book production.

- **Structured writing outperforms free writing.** Studies on procedural scaffolding in long-form writing (Kellogg and others, across decades) consistently show that outlining and staged drafting produce higher-quality output in less total time than unstructured sessions. The waves are structured scaffolding.
- **Small, repeated cycles beat large batches.** Research on deliberate practice (Ericsson) and on iterative development in complex creative work points in the same direction: short cycles with fast feedback outperform long cycles without. Writing a chapter, scanning it, and fixing it is a tight feedback loop.
- **External constraints protect voice.** Psychological research on identity maintenance and linguistic drift shows that written, visible rules preserve an individual's voice under pressure better than intention alone. The style guide is the external constraint.
- **Parallel review compresses editorial cycles.** Standard practice in engineering code review — multiple reviewers surface different issues simultaneously — transfers cleanly to editorial review. Running nineteen checklists at once is a direct application.
- **Identity change follows action, not the reverse.** Studies on behaviour change (Fogg, Clear, and others) consistently show that identity shifts follow repeated action in a new role. Finishing a book is what makes you an author. Claiming the identity first does not work.

You do not need to read the original papers. The method encodes the findings. Follow the waves, use the scripts, run the checklists, and the underlying mechanisms do the work.

### One More Thing

Writing a book changes you. Not because the finished object sits on a shelf, though it will. Not because strangers will read it, though they might. It changes you because you will have proven to yourself that you can start something hard, stay with it through the ugly middle, and carry it across the line.

Most people never get that proof.

You are about to.

Turn the page.

### The Seven Things Nobody Named For You

Half of what stops a first-time author is not logistical. It is that they are fighting experiences they cannot name. You cannot resolve a feeling you cannot label. Below is the short glossary for the obstacles that have been silently running the show. Each one has a name from here on.

**1. Draft Purgatory.** The state of a manuscript that is 14,000 words long, has been "in progress" for four years, and will never finish unless something breaks the cycle. Symptoms: constant re-reading of the first three chapters, no new words added, vague guilt. Cause: writing without planning. Cure: Wave 1.

**2. The Authorial Gap.** The distance between the book you know you could write and the words on the page in front of you. Every writer has it. Most quit trying to close it. The Waves Method closes it by making each wave's output fit-for-purpose, not perfect.

**3. The Founder's Silence.** The specific form of isolation where your deep expertise cannot find an audience because you have not packaged it. Common in consultants, coaches, and technical professionals. Cure: this manual.

**4. AI Detection Dread.** The background fear that a reader, reviewer, or journalist will "catch" you for using AI assistance. It fades once you realise the book is yours in the ways that matter — thesis, voice, stories, judgment — and the tool is just the tool. The anti-AI style rules in Phase 2 are what neutralise the technical dimension of this fear.

**5. Middle-Chapter Collapse.** The predictable moment, usually between chapters five and eight, when momentum dies, the outline looks stupid, and the voice feels wrong. It is not a sign the book is bad. It is a sign you are in the hardest stretch. Every author hits it. The Waves Method says: finish the wave you are in, then decide.

**6. Voice Drift.** The slow leak of your natural voice across long writing sessions. By chapter seven, every author starts sounding like a slightly smoother, slightly blander version of themselves. The style guide and scan script exist specifically to catch this.

**7. Post-Publication Emptiness.** The letdown in the week after the book goes live, when the thing you worked toward for months is suddenly just a file on Amazon. Phase 13 is how you move through this without spiralling. Start the next book before the feeling arrives.

Keep the glossary open in the back of your mind. When one of these hits, name it. Naming cuts its size in half.

---

## 0a. The Mindset Reset: Five Beliefs That Have Been Stopping You

Before you open a terminal or create a folder, deal with the beliefs that kept you from starting the last time. Each one has a grain of truth. Each one is also the reason your book is not finished.

### Belief 1: "I am not a real writer."

The story you have been telling yourself is that real writers have something you do not. A gift. A degree. A voice that arrived fully formed in a coffee shop at age twenty-two. That is not what a writer is.

A writer is someone who has a book with their name on it. That is the whole definition. It is a status achieved, not a trait inherited. Every writer you admire was, at some point, a non-writer who decided to stop being one. The difference between them and you is not talent. It is that they finished a book.

You will finish a book too. That will make you a writer. The order of operations is do the work, then own the title, not the other way around.

**Reframe:** "I am not a writer yet. I am about to become one."

### Belief 2: "I do not have time."

You have the same amount of time as every writer who ever lived. What you do not have is a process that respects your time. Most people who try to write a book do it the hard way: staring at a blank page, writing a paragraph, hating it, deleting it, trying again on Sunday. That approach does take years. It also rarely finishes.

The process in this manual is different. Planning Phase is about a week. Writing a chapter with full Claude Code support takes hours, not days. Parallel review checklists compress what used to take a copy editor a month into an afternoon. A first draft of a full-length book is achievable in weeks, not years, if you use the tools correctly.

You do not need more hours. You need a process where the hours you already have compound.

**Reframe:** "I do not have years. I have weekends. That is enough now."

### Belief 3: "Using AI is cheating."

This one sits under the surface for most people who pick up this manual. You will get to Phase 4, start watching Claude Code produce clean prose, and a small voice will say: *this isn't really mine*.

Answer that voice directly, now, before it derails you.

A book written with Claude Code is no more artificial than a book written on a laptop instead of a typewriter, or a book whose author hired a copy editor, or a book whose structure came from a professional book coach. Every author in history has used tools. The tools have changed. The authorship has not.

What makes the book yours is the thesis, the voice, the stories, the judgment about what to cut, and the hundred thousand small decisions you make from planning to proof. Claude Code is a co-worker that executes. You are the author. The idea that the person typing the keystrokes is the real artist is the last romantic myth standing between you and the bookshelf.

**Reframe:** "I am the author. The tool is the tool. Painters use brushes. Writers use this."

### Belief 4: "No one will want to read it."

Maybe. Maybe not. You do not know until it exists.

This is the belief that masquerades as humility and actually functions as protection. If you never finish, you never have to find out. The book stays perfect in your head, where it cannot disappoint anyone, including you.

Here is the truth about audiences. For almost any book worth writing, there are readers who need exactly what you are going to say, in the specific way you are going to say it. They are not waiting for a better version of a book that already exists. They are waiting for the one only you can write, because you have lived what you have lived.

Your job is not to guess whether they exist. Your job is to finish the book so they can find it.

**Reframe:** "The right readers are waiting. My job is to make the book exist so they can find it."

### Belief 5: "I need a publisher to be legitimate."

Ten years ago, maybe. Today, no.

Self-published books regularly outsell traditionally published ones. Authors on KDP have built full-time incomes and cult followings without a single agent query. The gatekeeping function that publishers used to perform, deciding what was good enough to print, has been replaced by the market. Readers vote with their wallets and their reviews, and they do not check the spine for a Big Five logo before buying.

Legitimacy is a story the industry used to tell. Today, a legitimate book is one that is well-written, well-designed, well-edited, and well-positioned. All four of those are things this manual teaches you to produce yourself.

You do not need permission. You need a finished PDF and a KDP account.

**Reframe:** "I do not need a gatekeeper. I need a finished book."

### The Fire Drill

Before moving to Phase 1, do this:

1. Open a text file.
2. Write down which of the five beliefs was loudest for you. If more than one, write them all.
3. Write, in your own words, the reframe for each.
4. Save the file in your project's `00-planning/` folder as `why-this-time-is-different.md`.

When you hit the ugly middle of the book, and you will, go back and read this file. The beliefs will try to return. The reframes are how you send them away.

Now turn the page again. Phase 1 starts on the next one.

---

## 1. Prerequisites and Tools

> **If You Do Not Code, Read This First.**
>
> This manual mentions Python scripts, PDF libraries, and command-line tools. Do not close the book. You do not need to know how to write code to follow this process.
>
> Claude Code can write every script in this manual for you, run it for you, fix it when it breaks, and explain what it did in plain English. Your job is to follow the instructions in each phase, paste the example prompts into Claude Code, and answer its questions. Claude handles the rest.
>
> A reasonable working division of labour:
> - **You:** Ideas, stories, voice, judgment, decisions about what stays and what goes.
> - **Claude Code:** Writing, scanning, reviewing, generating PDFs, building scripts, fixing errors.
>
> When you see a Python script in this manual, think of it the way a driver thinks of an engine. You do not need to rebuild it to drive the car. You need to know it exists, roughly what it does, and when to ask a mechanic (Claude) for help.
>
> If you get stuck at a command line, paste the error into Claude Code and say *"fix this and explain what went wrong in one paragraph."* That is the entire technical skill set required.

Before you begin, you need the following installed and configured on your machine.

### Required Software

| Tool | Purpose | Installation |
|------|---------|-------------|
| **Claude Code (CLI)** | Writing, editing, reviewing, coding, project management | Install from Anthropic's CLI. Use the Opus model for best results. |
| **Python 3.10+** | PDF generation, scanning, task tracking | Standard Python installation |
| **reportlab** | PDF generation with professional typesetting | `pip install reportlab` |
| **PyMuPDF (fitz)** | PDF post-processing, bookmarks, visual QA | `pip install pymupdf` |
| **openpyxl** | Excel spreadsheet management for task tracking | `pip install openpyxl` |
| **VS Code** (or any editor) | File browsing, manual edits when needed | Standard installation |

### Required Fonts

| Font | Role | Source |
|------|------|--------|
| **EB Garamond** (Regular, Italic, SemiBold, SemiBoldItalic) | Body text | Download static TTF files from [Google Fonts](https://fonts.google.com/specimen/EB+Garamond). Place in a `fonts/static/` folder in your project root. |
| **Calibri** (Regular, Bold, Italic, Light) | Headings and display text | Windows system font (pre-installed at `C:/Windows/Fonts/`). On Mac/Linux, substitute with a similar sans-serif. |

### Claude Code Configuration

Claude Code is the backbone of this workflow. You will use it for:

- Writing every chapter (via conversational prompting)
- Editing and revising text (via the Edit tool)
- Writing and running Python scripts (via the Bash tool)
- Running review checklists (via parallel Agent tool invocations)
- Reading and analyzing images for visual QA (via the Read tool on PNG files)
- Managing the project (creating files, updating tracking docs)

**Tip:** Set up a `CLAUDE.md` file in your project root with project-specific rules. Claude Code reads this at the start of every session, ensuring consistency across conversations.

---

## 2. Phase 1: Project Setup and Folder Structure

### Step 1: Create the Project Folder

Create a root folder for your book project. For example:

```
C:\Users\<you>\Documents\VS Code\YOUR_BOOK\
```

### Step 2: Create the Subfolder Structure

Ask Claude Code to create the following folders:

```
YOUR_BOOK/
  00-planning/           # Thesis, audience, style guide, outlines, prompts, feedback, checklists
    Feedback/            # External feedback on outlines and drafts
    Prompts/             # Reusable prompts for Claude agents
    Review Checklists/   # 18 review checklists (created in Phase 6)
  01-manuscript/         # All chapter files, final PDFs, page exports
    Images/              # Chapter illustrations (PNG files, if applicable)
    pages/               # Exported page images for visual QA
  02-drafts/             # Working drafts and intermediate versions
  03-resources/          # Reference materials, comp title research
  fonts/                 # Downloaded font files
    static/              # Body font TTF files (e.g., EB Garamond)
```

### Step 3: Create Root-Level Files

These files live at the project root:

| File | Purpose |
|------|---------|
| `progress.md` | Current status, word counts, completed/pending tasks |
| `<project>_Tasks.xlsx` | Master task tracker (Excel, managed via Python) |
| `run_scan.py` | Automated style guide compliance scanner |
| `gen_full_pdf.py` | PDF generation script (reportlab + PyMuPDF) |
| `gen_preview.py` | Preview PDF generator (first few chapters only, for quick checks) |
| `create_tasklist.py` | Script to create the initial Excel task tracker |
| `update_tasklist.py` | Script to update task statuses in the tracker |
| `create_review_checklist.py` | Script to generate review checklist files |

**How to ask Claude Code to do this:**

Simply tell Claude: "Create the project folder structure for a book project" and describe the folders you want. Claude will use its Bash and Write tools to create everything.

> **Do This Now — Phase 1 Workbook**
> 1. Create your project root folder and all subfolders listed above.
> 2. Confirm the `fonts/static/` folder contains your body-text TTF files.
> 3. Verify Claude Code can read and write inside the project root.
> 4. Commit the empty structure to git (or zip it) so you have a clean baseline.
> **Success signal:** You can run `ls` in the root and see every folder in the tree.

---

## 3. Phase 2: Planning Documents

Write these documents BEFORE writing a single chapter. They are the foundation that prevents 80% of revision work later.

> **Core Principle #1 — Planning prevents revisions.**
> The hours you invest in thesis, audience, style, and outline are not a delay to the writing. They are the writing. Every decision made here removes a week of revision later. This principle is tool-agnostic. It will outlive every Claude model, every Python version, and every publishing platform in this manual.

### Step 3.5: The Clarifying Interview (Before Anything Else Is Written)

Before Claude Code produces a single planning document, and long before it drafts a single chapter, it must interview you. Thoroughly. The quality of every downstream document, including the finished book, is capped by the quality of the answers you give in this conversation.

This is the single most skipped step in the process. It is also the step that separates a book that reads like yours from a book that reads like a generic AI output with your name on the cover.

**How to run it:**

At the start of your first Claude Code session, paste the following instruction:

> *"Before writing any planning documents or chapters for my book, interview me. Ask me as many clarifying questions as possible, in waves of five to ten questions at a time. After each wave, wait for my answers, then ask follow-up questions based on what I said. Keep going until you are confident you understand my thesis, my audience, my voice, my personal stories, my non-negotiables, and what I do NOT want in the book. Do not start writing until I tell you the interview is complete. Save every answer to a file called `author-interview.md` in the `00-planning/` folder."*

Then let Claude drive. Answer honestly. Be specific. If a question feels intrusive or too detailed, answer it anyway — that is the level of detail the book needs.

**What a good clarifying interview covers:**

A serious interview will run 60 to 100 questions, in several waves, spread across at least one full session. The minimum coverage:

*On the book itself:*
- What is the one sentence that describes this book to a stranger at a dinner party?
- What problem does it solve, and why is that problem urgent right now?
- What are three books you want it to sit next to on a shelf? What are three it must NOT be confused with?
- If the reader remembers only one sentence a year later, what should that sentence be?

*On the reader:*
- Who is the specific person you are writing to? Name them, age, job, situation.
- What have they already tried that did not work?
- What do they secretly believe that the book must either confirm or overturn?
- What do they NOT want to read? What tone will make them close the book?

*On you as the author:*
- Why are you the right person to write this? What lived experience backs the argument?
- What are three personal stories you are willing to share in print, and what are the emotional turning points in each?
- What is your voice like in real life? In a text message to a close friend? On a call with a client?
- What words do you never use? What phrases make you cringe?

*On constraints and non-negotiables:*
- What topics are off-limits? People you will not name? Stories you will not tell?
- What claims are you unwilling to make, even if they would sell more copies?
- What is your stance on humour, profanity, religion, politics, vulnerability?
- Are there any legal, family, or professional sensitivities we need to navigate?

*On the finished product:*
- What does success look like, concretely? A finished PDF? 100 sales? 10,000 sales? Impact on a specific reader?
- What is your deadline, and is it real or aspirational?
- Print, ebook, or both? Any non-KDP distribution?
- Who are the first five people who will read it?

**When the interview is done:**

Claude should produce a single file — `author-interview.md` — that captures every question and every answer, verbatim. This file becomes the source of truth that every other planning document is derived from. When there is ever a disagreement between what a draft chapter says and what you actually believe, the interview file is the tiebreaker.

**Do not shortcut this.** A two-hour interview now saves three weeks of revision later. The authors who skip this step are the same ones who, at chapter seven, say "this doesn't sound like me" and start over.

### Step 4: Write the Core Thesis (`00-planning/thesis.md`)

This is a 1-page document that states:
- **The central argument** of your book in one paragraph
- **The problem** the book addresses (bullet list)
- **The counter-argument** the book makes (bullet list)
- **The transformation** the reader undergoes (From/To statement)

**Example (self-help):**

> **Thesis:** Modern culture pushes us toward doing more. This book argues the opposite: the deepest satisfaction comes not from having it all, but from consciously choosing what to let go.
>
> **Core position:** Intentional prioritization. Not anti-ambition. Not anti-work. Care deeply about fewer things, with boundaries.

**Example (fiction -- literary thriller):**

> **Thesis:** A missing person case in a small town reveals that the people searching hardest are the ones with the most to hide.
>
> **Core position:** Truth is layered. Every character believes their own version. The reader assembles the real story from the contradictions.

**Example (memoir):**

> **Thesis:** Growing up between two cultures taught me that belonging is not a place -- it is a practice.
>
> **Core position:** Identity is built, not inherited. Each chapter traces one moment where I chose who to become.

**How to create it with Claude Code:** Tell Claude your book idea in plain language. Ask it to distill it into a thesis document with the four sections above.

### Step 5: Define Your Target Audience (`00-planning/audience.md`)

Create a detailed reader profile including:
- Age range
- Professional background
- Pain points and frustrations
- What they have already tried
- What they want from this book
- What would make them put the book down

**Why this matters:** Every writing decision (vocabulary, examples, tone) is filtered through this document. A book for 25-year-old professionals reads very differently from one for 50-year-old retirees.

### Step 6: Write the Style Guide (`00-planning/style-guide.md`)

This is the single most important planning document. It is the authority that governs every word in your manuscript. Build it with these sections:

#### Section 1: Voice and Tone
Define how the book should "sound." Example rules:
- Warm and conversational, like talking to a friend over coffee
- First person, sharing your own journey
- Honest and open about struggles
- Use "you" freely to address the reader directly
- Write like you are explaining something to a smart high schooler

#### Section 2: Anti-Preachy Rules (Critical for Self-Help and Nonfiction)
Self-help and prescriptive nonfiction books have a huge preachiness risk. Fiction and memoir writers can adapt these as "show, don't tell" rules. Define rules such as:
- Never tell the reader what to do; share what you did instead
- Never claim to have the answer
- Always leave room for the reader to disagree
- Earn every piece of advice with a story first
- Undercut yourself regularly ("I say this like I've got it sorted. I don't.")
- Never shame the reader for their current life
- The "friend at a bar" test: if it sounds like a motivational speaker, rewrite it

Include a table of "preachy vs. not preachy" examples:

| Preachy | Not Preachy |
|---------|-------------|
| "You need to slow down." | "I needed to slow down. Maybe you do too. I don't know." |
| "The answer is to do less." | "I tried doing less. Here's what happened." |

Include a list of **banned preachy phrases** (e.g., "True happiness comes from...", "If you just...", "The key to...").

#### Section 3: What the Voice Sounds Like (Examples)
Provide 6-8 pairs showing the correct voice vs. the wrong voice:
- "Here's what I've noticed..." NOT "Studies conclusively demonstrate..."
- "I'm still figuring this out" NOT "Follow these 7 steps"

#### Section 4: Language Rules
- Use small, common words
- Short sentences preferred, but vary length
- Contractions always (it's, don't, can't)
- One idea per sentence
- Use everyday metaphors and specific names (say "Instagram" not "a popular app")

#### Section 5: Anti-AI Writing Rules (Critical)

This section exists because AI-assisted books have detectable patterns. Define these categories:

**5A. Banned Punctuation:**

| Symbol | Rule |
|--------|------|
| Em dash ( -- ) | BANNED. Use a period or comma instead. This is the number one giveaway of AI writing. |
| Semicolon ( ; ) | BANNED. Use a period and start a new sentence. |
| Colon in headings | No "Title: Subtitle" format. |
| Ellipsis ( ... ) | Maximum 1 per chapter. |

**5B. Banned Words (Tier 1 -- approximately 80 words):**

Organize by category:
- **Verbs:** delve, leverage, utilize, harness, streamline, underscore, foster, navigate (metaphorical), embrace (ideas), empower, elevate, unleash, spearhead, revolutionize, catalyze, reimagine, illuminate, elucidate, showcase, embark, unpack (ideas), bolster, augment, cultivate, galvanize, facilitate, commence, ascertain, endeavor, curate
- **Adjectives:** robust, comprehensive, cutting-edge, pivotal, crucial, vibrant, intricate, meticulous, seamless, groundbreaking, holistic, multifaceted, nuanced, transformative, unprecedented, unparalleled, innovative, dynamic, compelling, paramount, quintessential, nascent, burgeoning
- **Nouns:** landscape (metaphorical), tapestry, realm, paradigm, synergy, testament, ecosystem (metaphorical), beacon, cornerstone, underpinnings, interplay, symphony (metaphorical), myriad, plethora
- **Adverbs:** meticulously, seamlessly, pivotally, profoundly, indelibly, intricately, relentlessly, tirelessly, vibrantly

**5C. Banned Phrases (approximately 50 phrases):**

Organize by type:
- Opening formulas: "In today's...", "In the ever-evolving...", "In the age of..."
- Fake importance: "It is important to note...", "It goes without saying..."
- Fake depth: "At its core...", "Here's the thing..."
- Topic announcing: "Let's dive into...", "Let's unpack..."
- Stiff transitions: Moreover, Furthermore, Additionally, Consequently, Hence, Indeed, Thus
- Conclusion patterns: "In conclusion...", "At the end of the day..."

**5D. Banned Sentence Patterns:**

| Pattern | Why It Is a Problem | Fix |
|---------|-------------------|-----|
| "Subject + verb + object, [present participle]..." | AI's signature sentence shape | Break into two sentences |
| Perfect rule-of-three lists | AI groups everything in threes | Use two or four items instead |
| Same sentence length throughout | AI clusters around 18-22 words | Mix wildly: some 4-word, some 35-word |
| Synonym cycling | AI rotates words to avoid repeating | Use the same word; repetition is natural |

**5E. Banned Structural Patterns:**
- No section summaries
- No "In this chapter we will..." announcements
- No numbered list inflation ("5 Ways to...")
- No headers every 3 paragraphs
- No perfectly symmetrical bullet points
- No bold keywords every paragraph

**5F. What To Do Instead (Positive Rules):**
- Vary sentence length wildly (standard deviation target: 8+ words)
- Use sentence fragments on purpose, for effect
- Start sentences with "And," "But," "So," "Or"
- Repeat words instead of synonym-hopping
- Go on tangents (sounds human)
- Be specific (say "$4,000" not "a significant amount")
- Have actual opinions
- Include small, true, useless details ("It was a Wednesday, I think")

#### Section 6: Anti-Detection Strategy

Document what AI detection tools actually measure and how to beat each signal:

1. **Perplexity** (word predictability) -- Fix: use unexpected word choices
2. **Burstiness** (sentence complexity variation) -- Fix: wildly vary sentence length within every paragraph
3. **Uniform sentence length** -- Fix: aim for standard deviation of 8+ words
4. **Vocabulary predictability** -- Fix: use colloquial language, slang, casual phrasing

#### Sections 7-11 (Additional)
- Formatting rules (Markdown conventions, header hierarchy)
- Chapter structure guidelines
- Dialogue and quotation rules
- Revision checklist
- Glossary of project-specific terminology

### Step 7: Create the Book Outline (`00-planning/outline.md`)

Develop the outline iteratively. Expect 3-5 versions before you finalize.

**Process:**
1. Tell Claude your thesis and audience. Ask for a first-draft outline.
2. Review it. Push back on weak chapters, redundancies, or structural problems.
3. Revise. Move chapters around, merge or split them, add Parts.
4. Get external feedback. Save feedback in `00-planning/Feedback/`.
5. Finalize. Example outline structure (self-help, [your chapter count]):

```
Dedication
Epigraph
Table of Contents
Preface
Introduction
Part I: [Theme] (Ch 1-4)
Part II: [Theme] (Ch 5-6)
Part III: [Theme] (Ch 7-10)
Part IV: [Theme] (Ch 11-14)
Appendices A-[X]
Glossary
Discussion Guide
Copyright (placed at end of book)
```

Not all books need Parts or Appendices. Fiction may use Acts. Memoir may use chronological or thematic groupings. Adapt the structure to your genre.

### Step 8: Write Chapter Blueprints (`00-planning/chapter-structures.md`)

For each chapter, create a beat-by-beat blueprint:
- Opening hook (what scene or question opens the chapter?)
- Key stories and anecdotes (with specific personal details)
- Core argument or insight
- Practical takeaway (earned through the stories)
- Closing beat (how does the chapter end emotionally?)

### Step 9: Write Author Stories (`00-planning/author-stories.md`)

List every personal story you might use, organized by theme. Include:
- The specific scene (where, when, who was there)
- The sensory details (what you saw, heard, felt)
- The emotional turning point
- Which chapter it might fit in

**Why this matters:** Personal anecdotes are the emotional anchors of a nonfiction book. The strongest manuscripts have 2-4 anchor stories that readers remember long after finishing. These are specific, sensory moments (not generalizations) that illustrate the book's themes through lived experience.

**For fiction:** Replace this step with a character backstory document and a scene inventory organized by arc.
**For memoir:** This step is essentially your book's source material. Be exhaustive.

> **Do This Now — Phase 2 Workbook**
> 1. Run the clarifying interview end-to-end. Do not skip it. Save `author-interview.md`.
> 2. Draft `thesis.md`, `audience.md`, and `style-guide.md`. Read each out loud once.
> 3. Build `outline.md`. Share it with one trusted reader and revise.
> 4. Complete `chapter-structures.md` and `author-stories.md`.
> 5. Reread everything as a package. Does the book in these docs sound like one you would buy? If not, fix now — it is ten times cheaper than fixing later.
> **Success signal:** Six planning files exist, all read cleanly, and you feel a quiet certainty about what the book is.

---

## 4. Phase 3: Task and Progress Tracking

### Step 10: Create the Task Tracker Spreadsheet

Use Python with openpyxl to create and manage an Excel spreadsheet (e.g., `<project>_Tasks.xlsx`) with these columns:

| Column | Purpose |
|--------|---------|
| # | Sequential task number |
| Phase | Which phase (Planning, Writing, Review, Design, KDP) |
| Task | Short task description |
| Details | Expanded description |
| Status | Not Started / In Progress / Done |
| Date | Completion date |
| Notes | Any relevant notes |

**How to create it with Claude Code:**

Ask Claude to write a Python script (`create_tasklist.py`) that creates the spreadsheet:

```python
"""Create the book task tracker spreadsheet."""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Tasks"

headers = ["#", "Phase", "Task", "Details", "Status", "Date", "Notes"]
for col, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="4472C4", fill_color="4472C4", patternType="solid")
    cell.font = Font(bold=True, color="FFFFFF")

# Set column widths
ws.column_dimensions['A'].width = 5
ws.column_dimensions['B'].width = 12
ws.column_dimensions['C'].width = 40
ws.column_dimensions['D'].width = 60
ws.column_dimensions['E'].width = 12
ws.column_dimensions['F'].width = 12
ws.column_dimensions['G'].width = 40

wb.save("<project>_Tasks.xlsx")
print("Task tracker created.")
```

**How to update it:** Ask Claude to write an `update_tasklist.py` script that adds or updates rows. Example: "Mark task 14 as Done with today's date."

### Step 11: Create the Progress Tracker (`progress.md`)

This Markdown file is your at-a-glance dashboard. Structure it as:

```markdown
# Book Title - Progress Tracker

## Current Status
- Phase: [current phase]
- Outline: [version number]
- Last updated: [date]

## Manuscript Stats
- Total words: [number]
- Files: [number]
- Em dashes: [count] | Semicolons: [count] | Banned words: [count]

## Book Structure
[outline with all pieces listed]

## Writing Progress
| Piece | Words |
|-------|-------|
| Chapter 1 | 3,484 |
| ... | ... |

## Completed Tasks
| # | Task | Date |
|---|------|------|
| 1 | Project folder structure | 2026-04-15 |
| ... | ... | ... |

## Pending
- [remaining items]
```

Update this file after every significant work session.

> **Do This Now — Phase 3 Workbook**
> 1. Run `create_tasklist.py` (or ask Claude Code to build and run it). Confirm the Excel file exists.
> 2. Create `progress.md` and fill in the current state.
> 3. Add your first five tasks to the tracker and mark today's date.
> 4. Set a recurring calendar reminder to update both files after each session.
> **Success signal:** The tracker and progress dashboard both open cleanly and reflect reality.

---

## 5. Phase 4: Writing the Manuscript

> **Core Principle #2 — Voice is protected by rules, not by instinct.**
> Your voice is not something you will remember to preserve in the middle of a long writing session. By chapter eight, every author drifts. The only reliable defense is a written style guide and an automated scan that catches drift before it hardens into habit. Voice is a system, not a mood.

### Step 12: File Naming Convention

Each chapter lives in its own Markdown file inside `01-manuscript/`. Use numeric prefixes for ordering:

```
00-preface.md
00a-dedication.md
00b-epigraph.md
00c-toc.md
00d-copyright.md
01-introduction.md
02-ch01.md
03-ch02.md
...
15-ch14.md
16-app-a.md
17-app-b.md
...
22-app-g.md
23-glossary.md
24-discussion-guide.md
```

**Why individual files:** This keeps each chapter manageable. Claude Code can read, edit, and scan individual files without context-window pressure. It also makes it easy to run targeted edits on specific chapters.

### Step 13: Writing Each Chapter

For each chapter, follow this process:

1. **Open a new Claude Code conversation** (or continue your session).
2. **Provide context:** Tell Claude to read the style guide, thesis, audience profile, and the chapter blueprint for the specific chapter you are writing.
3. **Give the writing prompt:** Be specific about what you want. Example:

   **Example (self-help):**
   > Write Chapter 5: "The Tuesday Realization." This is the pivot chapter where the reader moves from Part I to Part II. Open with the story about the ordinary Tuesday when I looked at my calendar and realized I was busy every single hour for the next three weeks. The realization isn't dramatic. It's quiet. Use the beat-by-beat structure from the chapter blueprint. Voice: warm, conversational, first-person. Follow the style guide exactly. No em dashes. No semicolons. No banned words. Target: 3,000-3,500 words.

   **Example (fiction):**
   > Write Chapter 8: "The Letter." This is the midpoint reversal. Elena finds the letter in her mother's dresser. The tone shifts from domestic mystery to genuine dread. Use close third-person POV. Show her reading line by line, intercut with her physical reactions. End with the line from the chapter blueprint. Target: 2,500-3,000 words.

4. **Review the output:** Read the chapter carefully. Check for:
   - Does it sound like the author, not like an AI?
   - Are the personal stories specific and sensory?
   - Is it preachy anywhere?
   - Does it connect to the thesis?
5. **Revise immediately:** Ask Claude to fix specific passages. Do not move to the next chapter until this one is solid.

### Step 14: Voice and Tone Guidelines During Writing

Enforce these rules during every writing session:

- **Contractions always:** "it's" not "it is", "don't" not "do not"
- **Sentence fragments allowed:** "On purpose. For effect."
- **And/But/So sentence starts:** At least 3 per chapter
- **One-sentence paragraphs:** Used deliberately for emphasis
- **Specific details:** "a Wednesday afternoon" not "one day"; "$4,000" not "a significant amount"; "Instagram" not "a social media platform"
- **Self-undercutting:** At least once per chapter ("I say this like I've figured it out. I haven't.")

### Step 15: Incorporate Personal Anecdotes

Personal stories are what separate your book from a blog post. For each story:

1. Write the specific sensory details (what you saw, heard, smelled, felt physically)
2. Write the emotional arc (what you were feeling before, during, and after)
3. Place it early in the chapter to earn the advice that follows
4. Protect these passages during editing. They are the book's strongest material.

**Example anchor stories (self-help):**
- A personal turning-point moment (the specific scene where the author's perspective shifted)
- A family scene (a quiet domestic moment that illustrates the theme)
- A professional failure or epiphany (a real workplace story with specific details)

**For fiction:** Replace personal anecdotes with key character-defining scenes. The same principle applies: specific, sensory, emotionally anchored.
**For memoir:** Every chapter IS a personal anecdote. The selection question becomes: which moments carry the most thematic weight?

### Step 16: Revision Passes

After completing all chapter drafts, run these revision passes in order:

| Pass | Focus | What to Look For |
|------|-------|-----------------|
| 1. Continuity | Story duplication, terminology consistency | Did you tell the same anecdote in two chapters? Do your key terms always mean the same thing? |
| 2. Anti-AI detection | Banned words, sentence variety, structural patterns | Run the automated scan (see Phase 5). Fix everything it flags. |
| 3. Theme alignment | Every chapter anchored to the core thesis | Does each chapter connect back to the book's central argument? |
| 4. Appendix audit | Completeness and accuracy of back matter | Are all referenced sources in the bibliography? Are toolkit items practical? |
| 5. Expansion | Word count targets met | All chapters brought to target range (e.g., 2,900-3,600 words). |
| 6. Anti-preachy | Tone check | Read every paragraph through the "friend at a bar" test. |

> **Do This Now — Phase 4 Workbook**
> 1. Draft Chapter 1 from its blueprint. Do not write Chapter 2 until this is scanned and clean.
> 2. Read the chapter out loud. Circle every sentence where the voice slips.
> 3. Rewrite those sentences yourself, by hand. Do not ask Claude to fix voice — that is your job.
> 4. Repeat for every subsequent chapter. One chapter, then scan, then next.
> **Success signal:** Each finished chapter passes your "I could read this out loud at a dinner party" test.

---

## 6. Phase 5: Automated Quality Scanning

> **Core Principle #3 — Run the scan after every session.**
> Style drift is like rust. It spreads quietly between editing sessions. The only defense is an automated scan that runs before you close the laptop every day. The specific scan script in this manual will evolve. The discipline will not. Whatever tool you use in ten years, run it every day.

> **Reader's note (non-coders):** This phase contains a Python script. You do not have to read or understand the code. Paste the instruction *"build me a run_scan.py script as described in Phase 5 of the manual I'm following, then run it against my manuscript folder and show me the output"* into Claude Code. It will build, run, and explain everything. Skim the code blocks below if curious; skip them entirely if not.

### Step 17: Build the Scan Script (`run_scan.py`)

This is one of the most valuable tools in the entire workflow. It catches style violations that human reading misses.

Ask Claude Code to write a Python script that reads every chapter file and reports:

**Per-manuscript totals:**
- Total em dash count (target: 0)
- Total semicolon count (target: 0)
- Total banned word count (target: 0)
- Total banned phrase count (target: 0)

**Per-chapter statistics:**

| Metric | Target | Why |
|--------|--------|-----|
| Word count | 2,900-3,600 | Consistent chapter length |
| Sentence count | varies | Reference only |
| Average sentence length | varies | Reference only |
| Sentence length standard deviation | 8+ | Anti-AI detection (burstiness) |
| Min sentence length | varies | Should have very short sentences |
| Max sentence length | varies | Should have long sentences |
| And/But/So starts | 3+ per chapter | Anti-AI detection |
| Fragment count | 3+ per chapter | Anti-AI detection |
| One-sentence paragraphs | varies | Stylistic variety |
| Em dash count | 0 | Banned punctuation |
| Semicolon count | 0 | Banned punctuation |
| Ellipsis count | max 1 per chapter | Overuse check |

**Per-chapter violations:** Flag any chapter that fails a target.

**Note on banned words/phrases:** The lists below are tuned for self-help and general nonfiction. Different genres need different lists. Literary fiction might ban cliches rather than AI-tell words. Business books might ban jargon. Define your own banned lists in your style guide and update the script accordingly.

Here is a complete scan script template:

```python
"""Automated style guide compliance scan for book manuscript."""
import re, os

ms_dir = r"C:\Users\<you>\Documents\VS Code\YOUR_BOOK\01-manuscript"

chapter_files = [
    ("Preface", "00-preface.md"), ("Introduction", "01-introduction.md"),
    ("Chapter 1", "02-ch01.md"), ("Chapter 2", "03-ch02.md"),
    # ... list all chapter files ...
    ("Glossary", "23-glossary.md"), ("Discussion", "24-discussion-guide.md"),
]

banned_words = [
    "delve","leverage","utilize","harness","streamline","underscore","foster",
    "embrace","empower","elevate","unleash","spearhead","revolutionize","catalyze",
    "reimagine","illuminate","elucidate","showcase","embark","unpack","bolster",
    "augment","cultivate","galvanize","facilitate","commence","ascertain","endeavor",
    "curate","robust","comprehensive","cutting-edge","pivotal","crucial","vibrant",
    "intricate","meticulous","seamless","groundbreaking","holistic","multifaceted",
    "nuanced","transformative","unprecedented","unparalleled","innovative","dynamic",
    "compelling","paramount","quintessential","nascent","burgeoning",
    "landscape","tapestry","realm","paradigm","synergy","testament",
    "ecosystem","beacon","cornerstone","underpinnings","interplay","symphony",
    "myriad","plethora","meticulously","seamlessly","pivotally","profoundly",
    "indelibly","intricately","relentlessly","tirelessly","vibrantly",
]

banned_phrases = [
    "in today's","in the ever-evolving","in the rapidly shifting",
    "in the dynamic world","in the realm of","in the age of",
    "it is important to note","it is worth noting","it should be noted",
    "it goes without saying","at its core","the reality is",
    "here's the thing","let me be clear","let's take a closer look",
    "let's dive into","let's delve into","let's explore",
    "let's break this down","let's unpack","when it comes to",
    "in conclusion","in summary","to summarize",
    "the future looks bright","only time will tell","one thing is certain",
    "as we move forward","at the end of the day",
    "experts believe","industry leaders agree",
    "a watershed moment","a testament to","serves as a reminder",
    "setting the stage for","true happiness comes from",
    "the secret to a good life","what really matters is",
    "if you just","all you have to do","the answer is simple",
    "once you realize","when you finally understand","the key to",
    "life is too short","you owe it to yourself","you deserve to",
    "imagine a life where","what if i told you",
    "here's what nobody tells you",
]

total_bw = {}
total_bp = {}
total_em = 0
total_semi = 0
results = {}

for ch_name, fname in chapter_files:
    fpath = os.path.join(ms_dir, fname)
    with open(fpath, "r", encoding="utf-8") as f:
        text = f.read()
    body = re.sub(r"^#.*$", "", text, flags=re.MULTILINE).strip()
    words = body.split()
    wc = len(words)
    sents = re.split(r"[.!?]+", body)
    sents = [s.strip() for s in sents if len(s.strip().split()) >= 2]
    sl = [len(s.split()) for s in sents]
    avg = sum(sl)/len(sl) if sl else 0
    std = (sum((x-avg)**2 for x in sl)/len(sl))**0.5 if sl else 0
    mn = min(sl) if sl else 0
    mx = max(sl) if sl else 0
    em = text.count("\u2014") + text.count(" -- ")
    total_em += em
    semi = text.count(";")
    total_semi += semi
    elli = text.count("...") + text.count("\u2026")
    abs_st = len(re.findall(r"(?:^|\. )(And |But |So )", body))
    frags = len([s for s in sents if len(s.split()) <= 4])
    paras = [p.strip() for p in body.split("\n\n") if p.strip()]
    osp = sum(1 for p in paras
              if len(re.split(r"[.!?]+", p)) <= 2 and len(p.split()) > 3)
    tl = text.lower()
    cbw = []
    for bw in banned_words:
        c = len(re.findall(r"\b" + re.escape(bw) + r"\b", tl))
        if c:
            cbw.append((bw, c))
            total_bw[bw] = total_bw.get(bw, 0) + c
    cbp = []
    for bp in banned_phrases:
        c = tl.count(bp.lower())
        if c:
            cbp.append((bp, c))
            total_bp[bp] = total_bp.get(bp, 0) + c
    results[ch_name] = dict(wc=wc, ns=len(sl), avg=round(avg,1),
        std=round(std,1), mn=mn, mx=mx, em=em, semi=semi, elli=elli,
        abs=abs_st, frags=frags, osp=osp, bw=cbw, bp=cbp)

# Print results
print("=" * 90)
print("AUTOMATED STYLE GUIDE & COPY EDIT SCAN")
print("=" * 90)
print(f"\nTotal em dashes: {total_em}")
print(f"Total semicolons: {total_semi}")

print("\n-- BANNED WORDS FOUND --")
if total_bw:
    for w, c in sorted(total_bw.items(), key=lambda x: -x[1]):
        print(f"  {w}: {c}")
else:
    print("  CLEAN - none found")

print("\n-- BANNED PHRASES FOUND --")
if total_bp:
    for p, c in sorted(total_bp.items(), key=lambda x: -x[1]):
        print(f"  '{p}': {c}")
else:
    print("  CLEAN - none found")

header = f"{'Chapter':<16} {'Words':>5} {'Snts':>5} {'Avg':>5} {'Std':>5} "
header += f"{'Min':>4} {'Max':>4} {'A/B/S':>5} {'Frag':>4} {'1SP':>4} "
header += f"{'Em':>3} {';':>3} {'...':>3}"
print(f"\n{header}")
print("-" * 90)
for ch, _ in chapter_files:
    r = results[ch]
    print(f"{ch:<16} {r['wc']:>5} {r['ns']:>5} {r['avg']:>5} "
          f"{r['std']:>5} {r['mn']:>4} {r['mx']:>4} {r['abs']:>5} "
          f"{r['frags']:>4} {r['osp']:>4} {r['em']:>3} {r['semi']:>3} "
          f"{r['elli']:>3}")

print("\n-- PER-CHAPTER VIOLATIONS --")
for ch, _ in chapter_files:
    r = results[ch]
    issues = []
    if r["bw"]:
        issues.append("WORDS: " + ", ".join(f"{w}({c})" for w,c in r["bw"]))
    if r["bp"]:
        issues.append("PHRASES: " + ", ".join(f"'{p}'({c})" for p,c in r["bp"]))
    if r["em"] > 0:
        issues.append(f"EM DASHES: {r['em']}")
    if r["semi"] > 0:
        issues.append(f"SEMICOLONS: {r['semi']}")
    if r["elli"] > 1:
        issues.append(f"ELLIPSIS: {r['elli']} (max 1/chapter)")
    if r["std"] < 8:
        issues.append(f"LOW SENTENCE VARIETY: std={r['std']} (target >=8)")
    if r["frags"] < 3 and r["wc"] > 1000:
        issues.append(f"FEW FRAGMENTS: {r['frags']} (target >=3)")
    if r["abs"] < 3 and r["wc"] > 1000:
        issues.append(f"FEW And/But/So starts: {r['abs']} (target >=3)")
    if issues:
        print(f"  {ch}:")
        for iss in issues:
            print(f"    - {iss}")
    else:
        if r["wc"] > 500:
            print(f"  {ch}: PASS")
```

### Step 18: Run the Scan After Every Edit Batch

This is non-negotiable. After every batch of edits (even small ones), run:

```bash
python run_scan.py
```

Check the output. Fix every violation before continuing. The goal is:
- Em dashes: 0
- Semicolons: 0
- Banned words: 0
- Banned phrases: 0
- Every chapter: sentence std >= 8, fragments >= 3, And/But/So starts >= 3

> **Do This Now — Phase 5 Workbook**
> 1. Build `run_scan.py` (or ask Claude Code to build it) with your banned words and phrases.
> 2. Run it against every completed chapter. Capture the report.
> 3. Fix every Critical flag before moving on.
> 4. Re-run. Confirm zero Criticals. Save the clean report as baseline.
> **Success signal:** The scan prints a full report with zero critical violations across all chapters.

---

## 7. Phase 6: Review System

> **Core Principle #4 — Parallel review is the single biggest time win.**
> The traditional publishing pipeline runs reviews in series: copy editor, then developmental editor, then sensitivity reader, then proofreader. Each waits for the last. With parallel Claude agents, nineteen reviewers finish at once. What used to take months takes an afternoon. The value is not in any one checklist. It is in running them simultaneously.

### Step 19: Create the Review Checklists

Create 18 review checklists in `00-planning/Review Checklists/`. Each checklist is a plain text file structured as a detailed prompt that can be fed to a Claude agent.

The full set of checklists:

| # | Checklist | Sections | Focus |
|---|-----------|----------|-------|
| 01 | Design Review | 26 | Interior layout, typography, page composition, production QA |
| 02 | Content Editorial Review | 20 | Argument structure, flow, completeness, originality |
| 03 | Copy Edit / Proofreading | 13 | Grammar, punctuation, spelling, consistency |
| 04 | Style Guide Compliance | 11 | Banned words/phrases, voice, tone, formatting |
| 05 | Plagiarism / Originality | 11 | Unique phrasing, attribution, common tropes |
| 06 | Legal / Compliance | 14 | Copyright, trademarks, defamation, disclaimers |
| 07 | KDP Metadata and Submission | 6 | Title, keywords, categories, description, pricing |
| 08 | Cover Design | 9 | (Placeholder for when cover is ready) |
| 09 | Sensitivity / Beta Reader | 14 | Gender bias, economic assumptions, cultural sensitivity |
| 10 | Market Readiness | 14 | Positioning, comp titles, reader hooks, commercial appeal |
| 11 | Line Edit Review | 14 | Sentence-level polish, cliche reduction, rhythm |
| 12 | Reader Engagement and Pacing | 10+ | Hooks, momentum, chapter endings, page-turner quality |
| 13 | Target Reader Review | 4 personas | Simulated reader reactions from different perspectives |
| 14 | Ebook / Digital Format | 14 | Reflowable text, hyperlinks, TOC navigation |
| 15 | Author Intent Review | 14 | Does the finished book match what the author wanted to write? |
| 16 | Accessibility Review | 10 | Contrast ratios, text selectability, PDF structure |
| 17 | Fact-Check / Source Verification | 8 | Named claims, statistics, attributed quotes |
| 18 | Physical Proof Copy Review | 12 | Print-specific issues (margins, bleed, binding) |

### Step 20: Structure Each Checklist as an Agent Prompt

Each checklist file should be a self-contained prompt. Structure:

```
[Checklist Name]

You are a [role description].

Your task is to review [what exactly] and perform [what type of audit].

BOOK TITLE
[Title]

REVIEW CONTEXT
[What this review is and is not]

IMPORTANT INSTRUCTIONS
- Review [specifics]
- Focus on [specifics]
- Do NOT review [what to skip]
- Be strict. This is a pre-release professional QA review.
- For every issue, specify:
  1. the page or page range
  2. the exact visible problem
  3. why it matters
  4. what must be corrected
- [Additional role-specific instructions]

SECTIONS TO REVIEW
[Numbered list of specific review areas]

OUTPUT FORMAT
[How to report findings]
```

### Step 21: Run Checklists with Claude Agents

This is where Claude Code's Agent tool becomes powerful. You can run multiple review checklists simultaneously.

**Single checklist run:**

Tell Claude Code: "Read the manuscript at `01-manuscript/<Your_Book>_Full_Manuscript.md` and run the Content Editorial Review checklist at `00-planning/Review Checklists/02 - Content Editorial Review.txt`. Report all issues found."

**Parallel execution (saves hours):**

Tell Claude Code to launch multiple agents in parallel:

> Run these three review checklists simultaneously against the full manuscript:
> 1. Content Editorial Review + Legal Compliance
> 2. Reader Engagement + Target Reader Review
> 3. Line Edit + Sensitivity Review
>
> Each agent should read the full manuscript and the relevant checklist, then report issues in the standard format: Location, Category, Issue, Severity, Fix.

Claude Code can run agents with `run_in_background: true`, allowing 3 or more reviews to happen concurrently. Each agent reads the manuscript independently and produces its own report.

### Step 22: Consolidate and Prioritize Issues

After all checklists complete, consolidate all issues into a master list:

| Severity | Action |
|----------|--------|
| Critical | Fix immediately. These block publication. |
| High | Fix before final PDF. These reduce quality significantly. |
| Medium | Fix if possible. These are polish items. |
| Low | Fix if time permits. Nice-to-haves. |

Work through issues systematically from Critical down. After fixing each batch, re-run the relevant checklist to verify the fix.

### Step 22.1: Append an Execution Log to Every Checklist

After you run a checklist, do not let the findings live only in the chat transcript. Append a dated `EXECUTION LOG` section at the end of the checklist file itself. This turns each checklist into its own audit trail and saves future-you hours the next time you run it (on this book's second edition, or on your next book).

Each execution log should include:

- **Run date** — absolute date, not "yesterday" or "last week".
- **Scope** — which files were checked (manuscript directory, chapter range).
- **Executor** — the model and harness used (e.g. "Claude Code, Opus 4.7").
- **Final summary table** — one row per check: section, count, threshold, status (PASS / FAIL / OVER / CONVENTION).
- **Fix log** — for each fix applied in the run: section, what changed, which file:line locations.
- **Human-review queue** — items deferred to author judgment with the reason (e.g. "Ellipses retained; most inside quoted speech").
- **Cross-references** — pointers to related checklists that share findings.
- **Re-run instructions** — the exact grep patterns or commands that produced the counts, so the next run is reproducible.

Example template at the end of the checklist file:

```
---

EXECUTION LOG

Run date: YYYY-MM-DD
Scope: 01-manuscript/ (preface, introduction, Ch 1-N)
Executor: Claude Code (model, context)

SUMMARY TABLE
| Section | Check | Count | Threshold | Status |
|---------|-------|-------|-----------|--------|
| 1A | ... | ... | ... | ... |

FIX LOG
- Section X: <what changed>, <file:line locations>

HUMAN-REVIEW QUEUE
- <item>: <reason deferred>

CROSS-REFERENCES
- See "<related checklist>" Execution Log.

RE-RUN INSTRUCTIONS
- <grep pattern>: <what it measures>
```

Why this matters: when you re-run a checklist six months later, you will have forgotten which flags were intentional trade-offs and which were bugs. The execution log is where that context lives. Without it, every re-run starts from scratch and you will re-litigate the same judgment calls.

> **Do This Now — Phase 6 Workbook**
> 1. Generate all 19 checklist files in `00-planning/Review Checklists/`.
> 2. Launch all checklists in parallel using Claude Code background agents.
> 3. Collect every result into a single `review-results.md` file.
> 4. Sort every finding by severity. Fix all Criticals, then all Highs.
> 5. Re-run the affected checklists to confirm fixes.
> 6. Append an Execution Log to each checklist file with the final counts and fix log.
> **Success signal:** Zero Critical and zero High findings remaining across all 19 reviews, and every checklist file ends with a dated execution log.

---

## 8. Phase 7: Content Fixes and Editorial Passes

### Step 23: Attribution Fixes

If your book references ideas from other authors, add in-text credits. Do not just list them in the bibliography. Readers should know where ideas come from as they encounter them.

**Example (self-help) -- typical attributions to add:**
- A productivity author referenced in your chapter on focus
- A psychologist whose framework you build on
- A philosopher whose concept you extend
- A researcher whose study you cite

Track every borrowed idea in a running list during writing. For each, note the source, the chapter, and the exact passage where the credit belongs.

**Lesson learned:** Add attributions during writing, not later. Retrofitting is much harder because you need to find the natural insertion point in text that already flows.

### Step 24: Fact-Check Fixes

Verify every named claim, statistic, and attributed quote. Common categories of issues:

- Accent marks on names (e.g., "Rene" should be "Ren&eacute;" where applicable)
- Scientific claims with replication controversies (note the controversy if one exists)
- Specific statistics (clarify the exact claim and its source)
- Model or framework attributions (verify correct originator)
- Concept origins (verify who coined a term and credit them)
- Framing of unverifiable claims (reframe as personal experience or "often cited" rather than asserting as fact)
- Study replication caveats (add notes where major studies have been challenged)

**Process:** Ask Claude to run the Fact-Check checklist. For each flagged item, either verify the claim, add a caveat, reframe as personal experience, or remove it.

### Step 25: Sensitivity Fixes

Run the Sensitivity/Beta Reader checklist and fix:

- **Gender coding:** Replace gendered examples with neutral ones ("A guy checking LinkedIn" becomes "Someone checking LinkedIn")
- **Economic framing:** Ensure advice works for constrained circumstances, not just the privileged (constrained = majority of readers)
- **Heteronormative assumptions:** Diversify family examples (include single parents, non-traditional households)
- **Age specificity:** Remove children's specific ages to protect privacy
- **Disability assumptions:** Do not assume all readers are able-bodied
- **Cultural assumptions:** Do not assume Western middle-class experience is universal

### Step 26: Structural Changes

Based on review feedback, make structural adjustments:

- **Chapter reordering:** You may discover that swapping two chapters improves the emotional arc (e.g., empathy before prescription)
- **Content trimming:** Front matter often overlaps with the Introduction. Trim aggressively to avoid repetition.
- **Content additions:** Late-stage additions are common (e.g., an acknowledgment of limitations, a bridging paragraph between sections)
- **Blind spot acknowledgment:** Where the book's argument has known gaps, acknowledge them explicitly

### Step 27: Line Edit Fixes

Address sentence-level issues:

- **Repetitive patterns:** "Not because/Because" construction reduced from 61 to 37 instances
- **Cliches:** Replace with fresh, specific language ("ripping off a bandage" became "hitting send on an email you can't take back")
- **Consolidated metaphors:** If the same metaphor (e.g., doors) appears in multiple chapters, consolidate it to one
- **Trimming:** Cut passages that repeat what has been said. Example: Ch 5 office description trimmed by 100 words
- **Rhythm variation:** 70+ individual sentences restructured for variety across 7 chapters
- **Overused phrases:** "on purpose" reduced from 12 to 8 instances; "I'm not going to pretend" reduced from 5 to 1

### Step 28: Style Guide Compliance Fixes

Fix everything the scan script flags plus manual catches:

- All "here's the thing" instances replaced (4 found)
- "the reality is" replaced
- "if you just" replaced
- "in the age of" replaced
- Ellipsis overuse reduced
- British spelling standardized ("colour" not "color" -- match your style guide)
- Book titles italicized throughout
- Em dashes eliminated from body text

> **Do This Now — Phase 7 Workbook**
> 1. Execute every editorial pass in order: attribution, fact-check, sensitivity, structure, line edit, style fixes.
> 2. Re-run the scan script after each pass. Re-run affected checklists after the big ones.
> 3. Keep a single log of what you changed and why, in `editorial-log.md`.
> 4. End the phase with a full re-read of the whole manuscript in one sitting.
> **Success signal:** You finish the single-sitting read and the book feels like one piece, not a patchwork.

---

## 9. Phase 8: Book Design and PDF Generation

> **Reader's note (non-coders):** This phase is the most code-heavy in the manual. The PDF generator is a long Python script using `reportlab` and `PyMuPDF`. You do not need to write or read it. Paste into Claude Code: *"build me the full gen_full_pdf.py script described in Phase 8, then run it on my manuscript and open the PDF."* It will handle fonts, page structure, front matter, running headers, bookmarks, and post-processing. When something looks wrong in the output, describe the visual issue to Claude in plain English. It will find the fix in the code.

### Step 29: Font Research and Selection

Research typography appropriate for your book's genre.

**Genre-specific font guidance:**
- **Literary fiction / memoir:** Serif body (Garamond, Baskerville, Minion Pro). Readers expect a classic look.
- **Business / self-help:** Serif body with sans-serif headings (Garamond body + Calibri headings). Modern but readable.
- **Technical / how-to:** Sans-serif body (Source Sans Pro, Roboto) for a clean, modern feel. Or serif body with monospace code blocks.
- **Children's / illustrated:** Display fonts for titles, larger body text (14pt+), heavier weights.

Example font table for self-help/nonfiction:

| Element | Font | Size | Why |
|---------|------|------|-----|
| Body text | EB Garamond | 12pt, 17pt leading | Classic serif, excellent readability, free from Google Fonts |
| Chapter titles | Calibri Light | 25pt | Clean sans-serif contrast with body |
| Part titles | Calibri Light | 29pt, centered | Larger for hierarchy |
| Chapter labels | Calibri | 11pt | Subtle, smaller |
| Running headers | Calibri | 8.5pt | Unobtrusive |
| Page numbers | EB Garamond | 10pt | Matches body |
| Title page: title | Calibri Light | 30pt | Largest element |
| Title page: subtitle | EB Garamond Italic | 15pt | Second hierarchy |
| Title page: tagline | EB Garamond Italic | 11pt, grey | Third hierarchy |
| Copyright text | EB Garamond | 9.5pt | Small, unobtrusive |

**How to install fonts:**
1. Download EB Garamond from Google Fonts (click "Download family")
2. Extract the ZIP file
3. Copy the `static/` folder (with TTF files) to your project's `fonts/static/` directory
4. The script registers them at runtime; no system installation needed

### Step 30: Build the PDF Generation Script (`gen_full_pdf.py`)

This is the largest and most complex script in the project. It uses Python's reportlab library to create a professional, KDP-ready PDF.

**Page dimensions (KDP standard for 6x9):**

```python
from reportlab.lib.pagesizes import inch

PAGE_W = 6 * inch
PAGE_H = 9 * inch
M_INSIDE  = 0.82 * inch   # gutter (binding side, needs more space)
M_OUTSIDE = 0.56 * inch
M_TOP     = 0.82 * inch
M_BOTTOM  = 0.78 * inch
```

**Key components of the script:**

1. **Font registration:** Register all EB Garamond and Calibri variants with reportlab, including font family mappings for bold/italic.

2. **Style definitions:** Create ParagraphStyle objects for every text type (body, body-first-paragraph, chapter title, chapter label, part title, part label, half title, subtitle, tagline, copyright, dedication, epigraph, TOC entries, scene breaks).

3. **Color palette:**
   ```python
   CLR_BODY   = HexColor("#1A1A1A")   # near-black body text
   CLR_TITLE  = HexColor("#222222")   # slightly lighter for titles
   CLR_SUBTLE = HexColor("#666666")   # grey for labels, attribution, page numbers
   CLR_RULE   = HexColor("#888888")   # decorative rules (darkened for accessibility)
   ```

4. **Recto page start helper:**
   ```python
   class EnsureRecto(ActionFlowable):
       """If current page is even (verso), force a page break to land on recto."""
       def apply(self, doc):
           if doc.page % 2 == 0:
               doc.handle_pageBreak()
   ```
   This ensures every chapter starts on a right-hand page.

5. **Header/footer logic:**
   - Page numbers: bottom center, body pages only
   - Running headers: book title on verso (left pages), chapter title on recto (right pages)
   - Thin rule below headers
   - Suppressed on: chapter openers, Part pages, blank pages, copyright page, illustration pages

6. **Front matter sequence:**
   - Page 1 (recto): Half-title page (title only, centered, 3 inches down)
   - Page 2 (verso): Blank
   - Page 3 (recto): Full title page (title + subtitle + tagline + author name)
   - Page 4 (verso): Blank (copyright moved to end of book)
   - Page 5 (recto): Dedication
   - Page 6 (verso): Blank
   - Page 7 (recto): Epigraph
   - Page 8 (verso): Blank
   - Pages 9+: Table of Contents

7. **Chapter layout:**
   - Each chapter: `PageBreak` + `EnsureRecto` + `MarkChapterStart` + `SetChapter`
   - 2.2 inches of space from top (the "chapter opener drop")
   - Chapter title (25pt Calibri Light)
   - Decorative rule (horizontal line of Unicode box-drawing characters)
   - 22pt spacer before body text
   - First paragraph: no indent. Subsequent paragraphs: 18pt indent.

8. **Scene breaks:** Detected from blank lines in the Markdown source. Rendered as centered bullet dots with spacing above and below.

9. **Part title pages:** Centered "Part I" label + part title, 3 inches from top, on recto page.

10. **Chapter illustrations:** Full-page images inserted after each chapter ends, sized proportionally to fit within margins.

11. **Copyright page at end:** Placed as the very last page of the book (not in front matter). This keeps it out of Amazon's "Look Inside" preview.

### Step 31: Post-Processing with PyMuPDF

reportlab has a timing limitation: its `onPage` callback (page_decorator) runs for every page, and you cannot reliably know during build time which pages will be Part pages, blank pages, or illustration pages. The workaround is post-processing.

After reportlab generates the PDF, PyMuPDF opens it and:

**A. Cleans up headers and footers on special pages:**

```python
import fitz
import re

pdf = fitz.open(output_path)

for i in range(pdf.page_count):
    page = pdf[i]
    text = page.get_text().strip()
    lines = text.split("\n")

    # Detect page types
    is_part_page = any(re.match(r"^Part [IVX]+$", l.strip()) for l in lines)
    is_near_blank = len(text.split()) <= 3
    is_illustration = len(page.get_images()) > 0
    is_copyright = "All rights reserved" in text

    if is_part_page or is_near_blank or is_copyright or is_illustration:
        # White out header area (top ~58 points)
        header_rect = fitz.Rect(0, 0, page.rect.width, 58)
        page.draw_rect(header_rect, color=None, fill=(1, 1, 1))
        # White out footer area (bottom ~50 points)
        footer_rect = fitz.Rect(0, page.rect.height - 50,
                                page.rect.width, page.rect.height)
        page.draw_rect(footer_rect, color=None, fill=(1, 1, 1))
```

**B. Adds PDF bookmarks (29 entries):**

```python
toc = []
seen_pages = set()

for i in range(pdf.page_count):
    page = pdf[i]
    blocks = page.get_text("blocks")

    # Title blocks are in the y=200-350 zone with height > 20pt
    title_blocks = [b for b in blocks if b[6] == 0 and b[4].strip()
                    and b[1] > 200 and b[1] < 350 and (b[3] - b[1]) > 20]

    # Match chapter titles, Part titles, section headers
    for block in title_blocks:
        text = block[4].strip().replace("\n", " ")
        ch_match = re.match(r"^(Chapter \d+: .+)", text)
        if ch_match:
            toc.append([2, ch_match.group(1)[:60], i + 1])  # level 2, title, page
            break

    # Also match: Preface, Introduction, Appendices, Glossary, etc.
    # Part titles get level 1; chapters and back matter get level 2

pdf.set_toc(toc)
pdf.save(clean_path, deflate=True)
```

The bookmark hierarchy:
- Level 1: Preface, Introduction, Part I-IV
- Level 2: Chapters 1-14, Appendices A-F, Glossary, Discussion Guide, About the Author

### Step 32: Chapter Illustrations

**Not all books need illustrations.** They add value for:
- Self-help/how-to: Chapter-themed illustrations reinforce concepts and add visual breaks.
- Children's books: Essential.
- Fiction: Optional (chapter vignettes, maps, character sketches).
- Memoir: Personal photos or thematic illustrations can enhance emotional impact.
- Business/technical: Diagrams and charts are more useful than decorative images.

If your book includes illustrations:

1. **Create or commission images.** Map each image to a chapter by theme. Example: one illustration per chapter, each depicting the chapter's central metaphor or scene.

2. **Place images in `01-manuscript/Images/`.**

3. **Map images in the script:**
   ```python
   CHAPTER_IMAGES = {
       "Preface":      "preface_illustration.png",
       "Introduction": "intro_illustration.png",
       "Chapter 1":    "ch01_illustration.png",
       "Chapter 2":    "ch02_illustration.png",
       # ... one entry per illustrated chapter ...
   }
   ```

4. **Insert as full-page images** after each chapter's text ends, before the next chapter begins.

5. **Suppress headers/footers** on image pages via post-processing.

6. **Review images for AI art bugs** (see Phase 11).

> **Do This Now — Phase 8 Workbook**
> 1. Choose fonts and confirm TTF files are installed in `fonts/static/`.
> 2. Build or run `gen_preview.py` first. Check the look on three sample chapters.
> 3. Run the full `gen_full_pdf.py`. Open the output.
> 4. Flip through every chapter opener. Confirm consistent layout, clean bookmarks, and correct running headers.
> **Success signal:** The PDF opens cleanly, bookmarks navigate correctly, and every chapter opener looks like a published book.

---

## 10. Phase 9: Title and Branding

### Step 33: Research Your Title

Before finalizing your title, research whether it is already taken:

1. Search Amazon for books with your title or key phrase
2. Search Google for the exact phrase in quotes
3. Check if the subtitle phrase is unique

**What to look for:**
- How many existing books share your proposed title or key phrase?
- Is a major publisher already using it? (This does not legally prevent you, but it affects discoverability.)
- Is your subtitle unique enough to differentiate?

**Best practice:** Use a 1-2 word title + descriptive subtitle. This is the bestseller formula.

### Step 34: Define the Title Hierarchy

Create a clear visual hierarchy for the title page:

| Element | Size | Weight | Role |
|---------|------|--------|------|
| Title | 30pt | Largest, light font | Primary hook |
| Subtitle | 15pt | Italic serif | Describes the book |
| Tagline | 11pt | Italic grey | Adds personality |
| Author name | 13.5pt | Regular sans-serif | Attribution |

**Example:**
- Title: [Your Title]
- Subtitle: [Your Subtitle -- describes the book's promise]
- Tagline: [A short, punchy line that adds personality or intrigue]

### Step 35: Propagate the Title Everywhere

When you finalize (or change) your title, update it in ALL of these locations:

- Copyright page text
- PDF generator: title page, half-title page, running headers, PDF metadata (title/author fields)
- Progress tracker
- All 18 review checklists (they reference the book by title)
- KDP metadata package
- Style guide (if it references the title)
- Any README or project documentation

**Lesson learned:** Do title research early. Changing a title late in the project requires updating 20+ files and is tedious and error-prone.

> **Do This Now — Phase 9 Workbook**
> 1. Lock your title and subtitle. Verify Amazon availability and trademark clearance.
> 2. Propagate the title across every planning doc, checklist, script, and PDF metadata field.
> 3. Save the title decision and its rationale to `title-decision.md`.
> **Success signal:** A global search for the book title returns consistent results across all project files.

---

## 11. Phase 10: KDP Preparation

### Step 36: Prepare the KDP Metadata Package

Create a document (or section in your planning folder) with all the metadata Amazon KDP requires:

**Title and Subtitle:**
- Title: [your title]
- Subtitle: [your subtitle]

**Keywords (7 maximum for KDP):**
Choose keywords optimized for Amazon search. Combine concepts the buyer might search for:
- Example (self-help): "intentional living mindfulness", "burnout recovery self help", "work life balance book"
- Example (fiction): "psychological thriller small town", "domestic suspense novel 2026", "mystery family secrets"

**BISAC Categories (3):**
Select the most relevant categories. Examples:
- Self-Help / Personal Growth / Happiness
- Fiction / Thrillers / Psychological
- Biography & Autobiography / Personal Memoirs

**Amazon Description/Blurb:**
Write an HTML-formatted description for the Amazon listing. Structure:
- Hook paragraph (what pain does the reader have?)
- Promise paragraph (what will this book give them?)
- Social proof or unique angle
- Chapter/content preview
- Call to action

**Pricing:**
- Paperback: $14.99-$18.99 USD (typical range for 200-350 page books; research comparable titles in your genre)
- International: Adjust for your market (e.g., Rs 399-599 INR)
- Kindle: $4.99-$9.99 USD (the $9.99 ceiling keeps you in Amazon's 70% royalty tier)

**Physical Specifications:**
- Trim size: 6 x 9 inches
- Paper: Cream (easier on eyes for text-heavy books; white for image-heavy books)
- Finish: Matte (more "serious" and premium feel than glossy)

**AI Disclosure:**
KDP requires disclosure if AI was used in content creation. Place the disclosure in the Acknowledgments section, not on the title page or copyright page.

### Step 37: Copyright Page Content

Include:
- Book title
- Copyright year and holder name
- "All rights reserved" statement
- Fictionalization disclaimer (if applicable: "Names and details have been changed")
- Trademark acknowledgment (if you reference brand names)

**Placement:** At the END of the book (last page), not in the front matter. This keeps it out of Amazon's "Look Inside" preview, which is your most valuable conversion tool.

### Step 38: About the Author

Write a brief author bio including:
- Author name
- Professional background (relevant to the book's topic)
- Contact email or website
- Keep it short (100-200 words)

> **Do This Now — Phase 10 Workbook**
> 1. Draft KDP metadata package: title, subtitle, 7 keywords, 2 BISAC categories, description, pricing.
> 2. Write the About the Author and 150-word book description.
> 3. Confirm copyright page placement (end of book, not front matter).
> 4. Save everything in `kdp-submission.md`.
> **Success signal:** You could submit to KDP tonight without looking anything up.

---

## 12. Phase 11: Image Review

### Step 39: Review AI-Generated Illustrations

If you use AI-generated images, every single one must be reviewed for common AI art bugs. Use Claude Code's multimodal capability (the Read tool can display images).

**Common AI art bugs to check for:**

| Bug | How to Spot It | How Often Found |
|-----|---------------|-----------------|
| Extra fingers / disfigured hands | Count fingers on every visible hand | Found in 2 of 14 images |
| Garbled or misspelled text | Read every text label in the image letter by letter | Found in 2 of 14 images |
| Unreadable book spine text | Zoom in on any books in the scene | Found in 1 of 14 images |
| Anatomical issues | Check proportions, joint positions, face symmetry | Found in 1 of 14 images |
| Floating objects | Check that objects rest on surfaces naturally | Occasional |
| Inconsistent lighting | Check shadow directions across the scene | Occasional |

**Process:**
1. Ask Claude Code to read each image file (it will display the image visually)
2. Ask Claude to list every potential issue
3. For each buggy image, write a corrective prompt for your image generator that specifies what to fix
4. Regenerate and re-review

> **Do This Now — Phase 11 Workbook**
> 1. Inventory every illustration file and verify resolution (300 DPI for print).
> 2. Review each image for AI art bugs. Replace any flagged image.
> 3. Confirm caption and placement for each.
> **Success signal:** Every illustration passes the AI-bug checklist and sits at the correct position in the rendered PDF.

---

## 13. Phase 12: Final QA

> **Core Principle #5 — A book is not done until a human has seen every page.**
> Automated checks catch the patterns they were built to catch. They miss the widow on page 47, the illustration that renders at the wrong size on recto, the header that ran too close to the rule. Final QA is an eye-and-brain activity. Export every page as an image and look at it. Every time. Every book.

> **Reader's note (non-coders):** This phase includes widow/orphan detection and word-spacing analysis scripts. Paste into Claude Code: *"run the Phase 12 QA checks on my PDF and give me a plain-English list of what to fix."* Claude will build the scripts, run them, and translate the output.

### Step 40: Visual PDF Inspection via Page Export

Export every page of your PDF as a PNG image, then have Claude Code inspect each one.

**Export script using PyMuPDF:**

```python
import fitz
import os

pdf = fitz.open("path/to/your/book.pdf")
output_dir = "01-manuscript/pages_final"
os.makedirs(output_dir, exist_ok=True)

for i in range(pdf.page_count):
    page = pdf[i]
    # Use 200 DPI for standard pages
    pix = page.get_pixmap(dpi=200)
    pix.save(os.path.join(output_dir, f"page_{i+1:03d}.png"))

pdf.close()
print(f"Exported {pdf.page_count} pages")
```

**For dense pages** (tables, small text, canvas layouts), export at 2560x1440 or higher DPI to verify readability.

**What to check on each page:**
- Running headers appear where expected (and are suppressed where expected)
- Page numbers are correct and positioned consistently
- Chapter titles are positioned at the correct drop from top
- No widows (single line of a paragraph at the top of a page)
- No orphans (single line of a paragraph at the bottom of a page)
- No bad page breaks (breaking in the middle of a short paragraph)
- Illustration pages are clean (no stray headers/footers)
- Part pages have centered, clean layout
- Text is justified without excessive word spacing

### Step 41: Programmatic QA Scans

In addition to visual inspection, run automated checks:

**A. Widow/Orphan Detection:**

```python
import fitz

pdf = fitz.open("path/to/your/book.pdf")

for i in range(pdf.page_count):
    page = pdf[i]
    blocks = page.get_text("blocks")
    text_blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]

    if text_blocks:
        # Check first block on page: is it a very short continuation?
        first = text_blocks[0]
        first_text = first[4].strip()
        if len(first_text.split()) < 6 and first[1] < 100:
            print(f"Page {i+1}: Possible widow - '{first_text[:50]}'")

        # Check last block: is it the start of a paragraph with only one line?
        last = text_blocks[-1]
        last_text = last[4].strip()
        if len(last_text.split()) < 6 and last[1] > page.rect.height * 0.85:
            print(f"Page {i+1}: Possible orphan - '{last_text[:50]}'")
```

**B. Word Spacing Analysis:**

```python
import fitz

pdf = fitz.open("path/to/your/book.pdf")

for i in range(pdf.page_count):
    page = pdf[i]
    words = page.get_text("words")  # list of (x0, y0, x1, y1, word, ...)

    # Group words by line (same y-coordinate)
    lines = {}
    for w in words:
        y_key = round(w[1], 0)  # group by rounded y position
        lines.setdefault(y_key, []).append(w)

    for y_key, line_words in lines.items():
        if len(line_words) < 3:
            continue
        line_words.sort(key=lambda w: w[0])  # sort by x position
        gaps = []
        for j in range(1, len(line_words)):
            gap = line_words[j][0] - line_words[j-1][2]  # next x0 - prev x1
            gaps.append(gap)
        avg_gap = sum(gaps) / len(gaps) if gaps else 0
        if avg_gap > 10:  # flag lines with average gap > 10pt
            line_text = " ".join(w[4] for w in line_words)
            print(f"Page {i+1}: Wide spacing (avg {avg_gap:.1f}pt) - "
                  f"'{line_text[:60]}'")
```

**Fixing Word Spacing Issues:**

When the scan flags a line, the fix is ALWAYS in the source markdown, not the PDF generator:

1. Find the flagged text in the source `.md` file using grep
2. Add, remove, or change 1-2 words to shift the line wrap point
3. Examples of minimal fixes:
   - "compressing their timelines" → "compressing timelines" (remove one word)
   - "a very particular nightmare" → "one particular nightmare" (shorter synonym)
   - "mother's house because" → "mother's place because" (shorter word)
   - "The endless, exhausting, invisible" → "The endless invisible" (remove comma-separated word)
4. Rebuild manuscript, regenerate PDF, re-run the scan
5. Target: zero lines above 10pt, fewer than 5 lines above 8pt
6. Lines in bibliography/notes where you can't change book titles: accept at 8-10pt

This scan must be run after EVERY PDF generation, not just at final QA. Word spacing issues are invisible in markdown and only appear in the rendered PDF.

**C. Contrast Ratio Check:**

```python
def contrast_ratio(l1, l2):
    """Calculate WCAG contrast ratio between two relative luminances."""
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)

def hex_to_luminance(hex_color):
    """Convert hex color to relative luminance."""
    hex_color = hex_color.lstrip("#")
    r, g, b = [int(hex_color[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    def linearize(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)

# Check all text colors against white and cream paper
colors = {
    "Body (#1A1A1A)": "#1A1A1A",
    "Title (#222222)": "#222222",
    "Subtle (#666666)": "#666666",
    "Rule (#888888)": "#888888",
}
backgrounds = {
    "White": "#FFFFFF",
    "Cream": "#F5F0E8",
}

for color_name, color_hex in colors.items():
    for bg_name, bg_hex in backgrounds.items():
        fg_lum = hex_to_luminance(color_hex)
        bg_lum = hex_to_luminance(bg_hex)
        ratio = contrast_ratio(fg_lum, bg_lum)
        passes = "PASS" if ratio >= 4.5 else "FAIL"
        print(f"{color_name} on {bg_name}: {ratio:.1f}:1 [{passes}]")
```

WCAG AA requires a contrast ratio of at least 4.5:1 for normal text. Decorative rules and subtle text (grey labels, attribution lines) often need darkening to meet this threshold -- check them explicitly.

### Step 42: Final Checklist Re-Run

After all fixes are applied, re-run all 15 runnable checklists (excluding Cover Design, Ebook, and Physical Proof which require the physical product).

The goal is zero Critical and High issues. A typical final pass finds 5-10 remaining issues, mostly Medium and Low severity. Fix all Critical and High before publication; fix Medium if time permits.

### Step 43: Accessibility Verification

Verify these accessibility features:

| Feature | How to Check | Target |
|---------|-------------|--------|
| Contrast ratios | Mathematical calculation (Step 41C) | All text passes WCAG AA (4.5:1 minimum) |
| PDF bookmarks | Open PDF in any reader, check bookmark panel | One entry per chapter/section |
| Text selectability | Try to select and copy text in the PDF | PASS |
| PDF tags / screen reader structure | Check PDF properties | Not available via reportlab (note for future improvement) |

> **Do This Now — Phase 12 Workbook**
> 1. Export every page as a PNG and inspect each one visually.
> 2. Run the widow/orphan detector. Fix any flags in the source markdown.
> 3. Run the word-spacing analyzer. Fix any flagged lines by tweaking source phrasing.
> 4. Verify contrast ratios, bookmarks, and text selectability.
> 5. Complete the final master checklist at the end of this manual.
> **Success signal:** Every item on the master checklist ticks green. The PDF is publication-ready.

---

## 14. Key Lessons Learned

These lessons are distilled from real book production projects using Claude Code. Each one was learned through direct experience.

### Planning Lessons

**1. Always have a style guide BEFORE writing.**
The style guide prevents 80% of revision work. Without it, you write 14 chapters in slightly different voices, with inconsistent formatting, and then spend weeks harmonizing them. With it, you get consistency from the first word.

**2. Anti-AI detection rules must be baked in from the start, not fixed later.**
If you write freely and then try to remove AI patterns afterward, you end up restructuring thousands of sentences. If the rules are in the style guide from day one, Claude follows them during writing and the output is clean from the beginning.

**3. Title research should happen early.**
Changing a title late in the project requires updating 20+ files: the copyright page, the PDF generator (title page, half-title, running headers, metadata), the progress tracker, all 18 review checklists, the KDP metadata package. Do the research before you write the first chapter.

**4. Attribution should be added during writing, not retrofitted.**
It is much harder to find the right insertion point for "as Cal Newport argues in Deep Work" in a paragraph that already flows naturally than it is to include it during initial writing.

### Writing Lessons

**5. The author's real voice comes through strongest in specific sensory moments.**
The quiet domestic scene, the childhood memory, the sound of an empty office at 7 PM. These passages are where the book stops being "content" and starts being "a book." Protect them during editing. Expand them. Never cut them for word count.

**6. The "two-persona" reader review is the single most valuable checklist.**
Checklist 13 (Target Reader Review) simulates two readers: the ideal reader who wants to love the book, and the skeptical reader who is looking for reasons to put it down. This dual perspective catches more issues than any other single review.

**7. Personal anecdotes are the book's immune system against AI detection.**
No AI detector can flag a specific, messy, imperfect personal story with real names, dates, and sensory details. These passages are the most "human" thing in the book. The more you have, the safer you are.

### Technical Lessons

**8. reportlab has limitations. PyMuPDF post-processing is essential.**
reportlab cannot: hyphenate words, left-align the last line of a justified paragraph, reliably suppress headers/footers on specific page types during build. PyMuPDF fixes all of these after the fact. Always plan for a post-processing step.

**9. Visual QA via page-by-page PNG export catches issues that text-based scans miss.**
You cannot verify a PDF by reading its text content. Headers on Part pages, page numbers on illustration pages, widows at the top of page 187, excessive word spacing on line 12 of page 94. These are visible problems that only show up when you look at the rendered page.

**10. AI-edit collisions are the most dangerous post-edit bugs.**
When multiple AI agents edit the same manuscript in sequence or parallel, their edits can collide: a metaphor changed in one chapter still referenced in its old form elsewhere, a paragraph that restates what a previous agent already covered, a grammatical connector removed that was holding a later clause together. These bugs parse as correct English and pass automated scans, but read as absurd, contradictory, or unintentionally funny. After every batch of edits, run a dedicated "nonsensical sentence scan" — read every line looking for things that sound wrong even though they look right.

**11. Running review checklists in parallel with multiple agents saves hours.**
A single review agent takes 10-15 minutes to read the full manuscript and produce a report. Running 3 agents in parallel cuts the total review time by two-thirds. Claude Code's `run_in_background` makes this trivial.

### Production Lessons

**11. AI-generated illustrations need bug checking.**
Extra fingers and garbled text are common in AI art. Every image must be inspected before inclusion. Write corrective prompts that specifically address the issue found.

**12. KDP's "Look Inside" preview determines conversions.**
The first 10% of your book is what Amazon shows potential buyers. Do not waste it on the copyright page. Move copyright to the end. The reader should see: title page, dedication, a compelling preface or introduction.

**13. Cream paper changes contrast ratios.**
If you choose cream paper for KDP, re-check all your text color contrast ratios against the cream background (#F5F0E8 approximate), not just white. Colors that pass on white may fail on cream.

**14. The scan script is your best friend.**
Run it after every editing session. Do not skip it because you "only changed a few words." A single edit can introduce a banned word, break sentence variety stats, or add an em dash. The scan takes 2 seconds. Skipping it can cost you hours of re-work.

### Process Lessons

**15. Incremental testing is non-negotiable.**
Write one chapter, scan it, fix it. Do not write three chapters and then scan. Issues compound when you batch. A voice drift in Chapter 3 will infect Chapters 4, 5, and 6 if you do not catch it immediately.

**16. Document everything as you go.**
Update progress.md after every session. Update the task tracker after every completed task. If you defer documentation to "later," you will forget details and lose track of what was done.

**17. The style guide is a living document.**
You will discover new rules during the project. Anti-preachy rules, for example, are often added midway through writing after noticing a pattern. Add new rules to the style guide immediately when you discover them.

### Reality Check Lessons

**18. AI-written prose has a smell. Run a dedicated reality check pass before publication.**
Even with a good style guide, AI-assisted manuscripts develop patterns that smart readers will notice. The six most common tells:

1. **Uniform character arcs.** Every supporting character follows the same trajectory (overcommitted, drops one thing, feels brief grief, then lasting relief). Fix: give 2-3 characters messy or mixed outcomes.

2. **All characters speak in the author's voice.** A nurse, a retired accountant, and a 24-year-old developer should not all speak with the same literary precision. Fix: roughen dialogue so characters sound like different real people.

3. **Manufactured diversity.** Each chapter has one character from every profession and demographic. Fix: cut the weakest composites. Real authors know a few types of people well.

   Also watch for the quieter version: every chapter introduces a personal acquaintance ("a friend I know", "she told me"). Real authors know 3-5 people well. A narrator who personally knows an overwhelmed nurse, developer, designer, lawyer, architect, and event planner starts to seem composite. Cap personal characters at 3-5 across the whole book; convert the rest to observational framings ("Think of X who...", "A nurse working...").

4. **Hyper-specific memories of ordinary moments.** Nobody remembers the exact time they saw a random social media post. Fix: soften timestamps to approximations.

5. **Epiphanies only arrive in beautiful settings.** Fix: let at least one major realisation arrive somewhere mundane (a supermarket queue, during an errand).

6. **Scripted dialogue.** Friends deliver thesis-perfect one-liners. Fix: add verbal stumbles and filler words. Real people don't speak in polished sentences.

Run this audit AFTER all other editing passes. Use a fresh agent instructed to "read as a skeptical reviewer who knows AI wrote the first draft." Fix the worst 15-20 flags and the book will pass scrutiny.

**19. The signature-number trap.**
When you use a specific exaggerated number as shorthand for overwhelm ("14 tools", "fourteen projects", "fourteen-hour day"), it cascades. You will unconsciously reach for the same number in later chapters. Readers notice. One exaggerated number per book is tolerable. Four instances of the same one reads as a tic. Do a cross-chapter number pass: list every specific count, duration, and frequency in the manuscript and check whether they echo, contradict, or inflate together. This is not a character-arc problem. It is a narrative-facts problem with its own audit.

A related failure mode: cross-chapter logical inconsistency in numbers. If Chapter 6 says "fifteen ideas, ten weren't mine" (five genuine) and Chapter 9 says "trimmed the original fifteen to the ones genuinely mine" but lists fourteen, a careful reader will catch it. Reconcile before shipping. If you change a number in one chapter, grep every other chapter for references to the same list, event, or count.

**20. Revision passes introduce new AI fingerprints.**
The punctuation and phrasing AI uses to smooth prose (em-dashes, "something shifted", "not X. Y." fragments, casual name-drops without citations) appear most often in revision output, not first-draft output. Re-run Section 1A (punctuation) and Section 6 (motif check) AFTER every substantive revision batch, not just at the end. Half the em-dashes in a finished manuscript usually arrive in the final three editing passes, introduced by the very tools trying to clean the prose. Treat each revision pass as a potential regression.

**21. Realisations without relapses are an AI tell.**
LLMs resolve emotional arcs too cleanly. When you write "I noticed X and stopped", add a beat where you catch yourself doing X again three days later. When you write "he said the thing and I understood", show the line coming out in pieces and you pushing back first. Relapses earn realisations. A clean before-and-after with no backsliding is the shape of a parable, not a memoir. Readers who have tried to change a habit recognise the difference immediately.

**22. Name-drops without hedging read AI-confident.**
Casual mentions of named researchers, books, or studies ("Schwartz wrote *Paradox of Choice*", "Girard called this mimetic desire", "van der Kolk wrote about...") signal the writer looked it up and is confident. Real human writers hedge when quoting from memory: "I remember reading...", "I think it was X who...", "as I understand it...". Audit every citation and add hedging where you do not have the book on your desk. The hedge is not a weakness. It is a signal of honest memory.

**23. "Something" as a hedging marker.**
When emotional beats repeatedly use "felt something", "something shifted", "something I couldn't name", the writing loses specificity without gaining ambiguity. LLMs reach for "something" when the prompt asks for reflection. Audit for this word; in emotional passages, replace most instances with concrete physical or situational detail. "Felt something tighten in my chest" becomes "A tightness climbed up under my sternum". "Something shifted" becomes the specific shift. Keep a few for rhythm. Kill the rest.

**24. Load-bearing adverbs vs filler adverbs.**
"What you actually want" is load-bearing: it contrasts with what you think you want, and the contrast is the point. "This is really painful" is pure filler; delete "really". Before running an automated adverb sweep, distinguish the two. The quick test: does removing the adverb change the meaning? If yes, keep it. If no, delete it. Automated sweeps that delete every instance of "actually/really/genuinely" will gut load-bearing contrasts central to a self-help book's argument.

**26. Verify reviewer claims before acting on them.**
Late-stage reviewers sometimes assert errors that are not in the file: duplicated passages that no longer exist, encoding artifacts that a PDF reader actually renders correctly, "broken characters" that are curly quotes. Acting on unverified claims either degrades clean prose or sends the author on a search for a problem that was never there. Protocol: before every reviewer-driven edit, open the actual manuscript file (or render the actual PDF page as an image) and confirm the claim. If the claim cannot be reproduced, push back with evidence — a grep count, a line-number quote, a rendered page image — rather than defer to authority. "It feels repeated" and "it is repeated without purpose" are different claims and require different responses. Related: reviewer pressure to add branded frameworks, scoring systems, or forced reader exercises can quietly pull a book against its own thesis. If a reviewer is asking for the opposite of what the book argues, the right answer is often no, not a soft compromise.

**27. Verbal-tic audits need the grep-count method, not vibes.**
When a reviewer (or you) flags a phrase as an overused tic, do not cut on impression. Count. Use grep to get the actual cross-manuscript count, then classify the phrase into one of three tiers: (a) load-bearing — thesis terms, motif terms, central metaphors; high count is a feature, leave alone; (b) rhythm-critical — phrases inside triplet structures, callbacks, deliberate echoes between chapter openings and closings; cutting them flattens the voice; (c) filler tics — generic connectives and hedges with no semantic weight; vary or trim. Frequency alone does not classify — a thesis term appearing 80 times is fine, a filler connective appearing 20 times is not. Always quote two or three instances in context before recommending a change so the classification can be checked.

**28. Back matter needs its own PDF rendering verification.**
A PDF generator tuned on chapter prose can silently fail on back matter, because appendices and glossaries use block-level markdown constructs chapters rarely touch: pipe tables, `## subheadings`, `---` horizontal rules, definition lists. The generator renders body chapters cleanly and you assume the book is clean — then an appendix ships with visible `|`, `##`, or `---` leaking onto the page. Protocol after every PDF generation: visually render every back-matter page as an image (not just extracted text) and programmatically scan the PDF text layer for raw markdown tokens (`## `, `### `, `|---`, lines of three+ hyphens, literal `**word**`, literal `[text](url)`). Fix the generator, not the source markdown — extend it to handle the missing construct and regenerate. Target: zero raw markdown tokens in the final PDF across all back-matter pages. This check runs on every export, not just final QA, because a new appendix can introduce a new construct the generator has never seen.

**29. The composite-character reintroduction trap.**
When a book uses observational composite characters ("the marketing manager with four tools", "the junior developer saying yes to every learning group"), the same composite can be introduced fresh in two chapters without anyone noticing — even after a full editorial pass. Example from Selective Ambition: the 24-year-old junior developer afraid of falling behind appeared as a fresh composite in both the Introduction and Chapter 8 (the chapter about structural no's), with the same age, the same fear, the same list of evening commitments. Phrase-level and paragraph-level duplicate detection missed it because the two instances rephrased the situation differently. Existing repetition audits caught concepts, metaphors, and near-duplicate paragraphs but not character-level reintroduction. Detection: after each full draft, list every composite character across the book with (file, line, introductory-framing-phrase, demographic, situation). Flag any character whose demographic + situation appears in two or more chapters — and where both instances use introductory framing ("Or take a X who…", "A Y feels it too…") rather than acknowledged-callback framing ("remember the Y from the Introduction"). Fix: keep one as the introduction and convert the other into a callback that shows evolution (the character makes a different choice this time). Related to but distinct from lesson #19 (signature-number trap): #19 is cross-chapter number inconsistency, #25 is cross-chapter character reintroduction.

### Final-Stage Layout Lessons (JOMO 2026-04-20 pass)

**30. Widow/orphan control belongs on the ParagraphStyle, not in post-process.**
reportlab respects `allowWidows=0, allowOrphans=0` on every body style. Set the flag on the style, set `keepWithNext=True` on every subheading style, and the layout engine solves widows and orphans during build. Do not waste hours hunting single-line fragments in the PDF with scripts — the engine will do it for you if you let it.

**31. Page numbers belong on the outer margin, not the center.**
Trade-book convention is mirrored: verso (even) pages carry the page number on the outer-left, recto (odd) pages on the outer-right. Centered page numbers read as amateur. In reportlab: `canv.drawString(MARGIN_GUTTER, y, n)` on verso, `canv.drawRightString(TRIM_WIDTH - MARGIN_OUTSIDE, y, n)` on recto. One-line change, instant professional upgrade.

**32. Chapter-opener headers are a race condition, not a bug in your code.**
reportlab's `onPage` hook fires at the START of every page — BEFORE the flowables on that page are processed. If you track chapter-start pages via an `ActionFlowable` (`MarkChapterStart.apply`), your header-drawer runs first and leaks the PREVIOUS chapter's running header onto the new chapter's opener page. The fix is not in the build — it is in post-process. Extend the PyMuPDF whitewash loop to include chapter-opener pages alongside part pages, copyright, and illustration pages. Do not waste time trying to solve it at build time.

**33. Write a `verify_layout.py` and run it on every regenerated PDF.**
A ~200-line PyMuPDF script catches: raw markdown leaks (`##`, `|---|`, `---`, literal `**bold**`, literal `[link](url)`), widows (single short line at page top starting lowercase), orphans (single short line at page bottom preceding lowercase continuation), subheading strands (Title Case last-block followed by non-chapter-opener), page number presence per page, and even page-count for KDP. Expect one or two false positives (TOC overflow, multi-line titles) — document them and move on. Do not declare a PDF done without running it.

**34. Appendix source attribution gets a lighter visual weight.**
When appendix entries reference their origin chapter ("From Chapter 1", "From Appendix A"), render the source line in a visually lighter style — smaller italic, muted grey, no first-line indent, `keepWithNext=True` so it never strands from its body. This is the one distinction that makes an appendix look designed rather than like raw manuscript text. Detect the pattern with a regex (`^From (Chapter \d+|Appendix [A-G])\.\s`) in the markdown-to-flowable converter, split off the source phrase into its own styled paragraph, and continue the remainder with the body-first style.

---

## 15. Phase 13: After You Publish

Finishing the book is the end of the manuscript. It is the beginning of the book's life. The phase everyone forgets to plan for is the one that determines whether the book is read.

This chapter is not a marketing playbook. It is a shortlist of the moves that convert a published file on KDP into a book that actually reaches the readers you wrote it for.

### Step 42: The First 72 Hours

The moment your book goes live, do three things, in this order:

1. **Order a physical proof copy** if you published in paperback. Hold it. Read ten random pages. Almost every first-time author finds one thing to fix in the physical copy that was invisible on screen.
2. **Post a single, specific announcement** to the people who already know you. One sentence of what the book is, one sentence of who it is for, one link. Do not apologize, do not oversell.
3. **Write down the five people whose honest reviews will matter most.** Send each of them a free ebook copy and ask directly for a review in the first week. Early reviews compound. A book with zero reviews is invisible.

Do not run ads yet. Do not set up a website yet. Do not start a newsletter yet. Get the first ten reviews first. Everything else is easier once those exist.

### Step 43: Build a Small, Honest Platform

You do not need a hundred thousand followers. You need one place where the right readers can find more of you.

Pick one of these, not all of them:

- **A single-page site** with the book, an about section, and a way to contact you. That is enough. Domains cost ten dollars.
- **A newsletter** on a free tier (Substack, Beehiiv, ConvertKit) with a monthly post. Not weekly. Monthly is sustainable. Weekly is how platforms die.
- **One social account** on the platform where your readers already hang out. LinkedIn for business, Instagram for lifestyle, YouTube for long-form ideas, X for short ideas. Pick the one. Do it well.

The goal is not reach. The goal is a durable connection with readers who liked this book enough to want the next one.

### Step 44: The Review Flywheel

Reviews are the single largest driver of Amazon discoverability. Three practical moves:

1. **Add a review request page at the end of the book.** One paragraph. "If this helped, a review helps more people find it." Simple.
2. **Set a thirty-day goal** for review count. Ten is meaningful. Twenty-five unlocks Amazon's "also-boughts." Fifty puts the book in a different algorithmic tier.
3. **Respond to negative reviews with silence.** Never reply. Never argue. Let them exist. Books with only five-star reviews look fake. A few three-star reviews build credibility.

### Step 45: The Second Printing

Your first edition will have errors. It will. Even with nineteen review checklists and a scan script, a reader will email you in month two about a typo on page 137. That is fine.

Keep a running file called `errata.md` in the project folder. Every reported issue goes in. Every month or two, roll the fixes into an updated edition and re-upload to KDP. The process takes a morning. Readers love authors who care enough to keep fixing their own book.

### Step 46: The Next Book

The author who wrote one book is a novelty. The author who wrote two is an author.

Before the first book is a month old, decide what the second one will be. It does not have to be in the same genre. It has to be real. Open a new project folder. Write a one-page thesis. Start the clarifying interview. The second book will be twice as fast as the first because the entire process in this manual is now muscle memory.

The compounding is real. Book three is faster than book two. Book five is another kind of career. Not because any one book sells a million copies, but because a body of work earns trust that no single title can.

### Step 47: Build Your Own Ecosystem

If the book is genuinely useful, readers will ask for more. Workbooks. Audio. Workshops. Courses. Coaching. A community. You do not have to build all of it, or any of it. But be ready for the question, and have a simple "next step" the reader can take.

A few low-effort options that work well:

- **A companion PDF** (a worksheet, a checklist, a resource list) offered free in exchange for an email address. Converts readers to subscribers.
- **A recorded workshop** (sixty to ninety minutes) that walks through the core framework of the book. Sells for twenty to fifty dollars. Minimal production required.
- **An annual cohort** (four to eight weeks) for readers who want to apply the book with guidance. Small groups. Higher price. Deep impact.

The ecosystem is not a growth hack. It is a service extension. Build only the pieces that solve a real next problem for the reader who finished the book and asked "what now?"

### Step 48: Protect the Author You Just Became

You proved you can finish a book. Do not let anyone, including yourself, take that back. A few quiet habits that protect the identity shift:

- **Say "I am an author" out loud.** In conversation, in bios, on forms that ask for occupation.
- **Keep a copy of the printed book somewhere you see it every day.** On your desk. On the shelf behind your video calls.
- **Reread your first chapter every six months.** Not for errors. For the reminder that you did this.
- **Start the next one before the dopamine from the first one wears off.** Momentum is a currency. Spend it.

The manual ends here. The writing life begins.

> **Do This Now — Phase 13 Workbook**
> 1. Order a physical proof copy and post your launch announcement.
> 2. Send five targeted review requests in the first 72 hours.
> 3. Pick one platform (site, newsletter, or social) and set it up this week.
> 4. Open a new project folder for book two before the first one is a month old.
> **Success signal:** You own the identity "author," you have reviews accruing, and book two is in planning.

---

## 16. Quick Reference: Complete File Inventory

### Root Files

| File | Purpose |
|------|---------|
| `progress.md` | Status dashboard with word counts and task list |
| `<project>_Tasks.xlsx` | Master task tracker |
| `run_scan.py` | Automated style guide compliance scanner |
| `gen_full_pdf.py` | Full PDF generation (reportlab + PyMuPDF) |
| `gen_preview.py` | Preview PDF (first few chapters) |
| `create_tasklist.py` | Creates the Excel task tracker |
| `update_tasklist.py` | Updates task statuses |
| `create_review_checklist.py` | Generates review checklist files |

### Planning Files (`00-planning/`)

| File | Purpose |
|------|---------|
| `thesis.md` | Core argument, problem statement, transformation |
| `audience.md` | Target reader profile |
| `style-guide.md` | Master style authority (11 sections) |
| `chapter-structures.md` | Beat-by-beat blueprints per chapter |
| `outline.md` | Book outline (v1 through v5) |
| `author-stories.md` | Personal story seeds organized by theme |

### Manuscript Files (`01-manuscript/`)

| File | Content |
|------|---------|
| `00-preface.md` | Preface |
| `00a-dedication.md` | Dedication |
| `00b-epigraph.md` | Epigraph |
| `00c-toc.md` | Table of Contents |
| `00d-copyright.md` | Copyright page |
| `01-introduction.md` | Introduction |
| `02-ch01.md` through `15-ch14.md` | Chapters 1-14 |
| `16-app-a.md` through `22-app-g.md` | Appendices A-G |
| `23-glossary.md` | Glossary of Key Terms |
| `24-discussion-guide.md` | Discussion Guide |
| `<Your_Book>_Full_Manuscript.md` | Combined full manuscript (single file) |
| `<Your_Book>_Final.pdf` | Final PDF output |
| `Images/` | Chapter illustrations (PNG), if applicable |
| `pages_final/` | Exported page PNGs for visual QA |

### Review Checklists (`00-planning/Review Checklists/`)

22 text files, numbered 01 through 22, each a self-contained agent prompt. Checklists 01-18 are the core REVIEW set (flag issues). 19-21 cover outline review, AI-detection, and an AI-smell reality check. Checklist 22 (Final Layout Editor) is an EXECUTION role — it acts on the PDF pipeline to fix widow/orphan, spacing, header/footer, and appendix formatting after Checklist 01 has flagged the issues.

---

## 17. Quick Reference: Python Dependencies

Install all dependencies before starting:

```bash
pip install reportlab pymupdf openpyxl
```

| Package | Version Used | Purpose |
|---------|-------------|---------|
| reportlab | 4.x | PDF generation with professional typesetting |
| PyMuPDF (fitz) | 1.24.x | PDF post-processing, bookmarks, page export |
| openpyxl | 3.1.x | Excel spreadsheet creation and updates |

No other external dependencies are required. All other tools (re, os, math) are Python standard library.

---

## Appendix A: Python Scripts Quick Reference

Every Python script discussed in this manual is collected here for quick reference. The full working code for each lives in the phase where it is first introduced. This appendix exists so that readers — especially non-coders — can see all the machinery at a glance without reading the intervening narrative.

**If you do not code:** You do not need the code. Paste the one-line prompt next to each script into Claude Code. It will produce a working version and run it for you.

| # | Script | Phase | What It Does | Prompt To Give Claude Code |
|---|--------|-------|--------------|----------------------------|
| 1 | `create_tasklist.py` | Phase 3 | Creates the Excel task tracker with prebuilt columns and phase rows | *"Build create_tasklist.py as described in Phase 3 and run it to create my project tracker."* |
| 2 | `update_tasklist.py` | Phase 3 | Updates task status, date, and notes in the Excel tracker | *"Build update_tasklist.py so I can update task status from the command line."* |
| 3 | `run_scan.py` | Phase 5 | Scans manuscript for banned words, em dashes, semicolons, and sentence-variety metrics | *"Build run_scan.py from Phase 5 and run it against my 01-manuscript folder."* |
| 4 | `create_review_checklist.py` | Phase 6 | Generates the 19 review checklist files as templates | *"Build create_review_checklist.py and generate all 19 checklist files."* |
| 5 | `gen_preview.py` | Phase 8 | Renders a short preview PDF (first few chapters) for fast visual checking | *"Build gen_preview.py from Phase 8 and render a preview of my first three chapters."* |
| 6 | `gen_full_pdf.py` | Phase 8 | Full book PDF with fonts, front matter, chapter openers, headers, TOC, bookmarks | *"Build gen_full_pdf.py from Phase 8 with my book's fonts and metadata, then render the full PDF."* |
| 7 | Widow/orphan detector | Phase 12 | Uses PyMuPDF to flag single lines stranded at top/bottom of pages | *"Run the widow/orphan detection script from Phase 12 on my final PDF."* |
| 8 | Word-spacing analyzer | Phase 12 | Flags lines with excessive inter-word gaps caused by justification | *"Run the word-spacing analyzer from Phase 12 and tell me which lines to fix."* |

**Operating principle:** Treat every script like a kitchen appliance. You do not need to understand the wiring. You need to know what it does, when to use it, and what to do when it makes a weird noise. For weird noises, paste the error into Claude Code and ask for a plain-English explanation.

---

## Your Final Checklist

Before declaring your book publication-ready, verify every item below:

- [ ] **Scan script passes clean:** 0 em dashes, 0 semicolons, 0 banned words, 0 banned phrases
- [ ] **Every chapter meets sentence variety targets:** std >= 8, fragments >= 3, And/But/So starts >= 3
- [ ] **All review checklists run:** 0 Critical issues, 0 High issues remaining
- [ ] **PDF bookmarks present:** One entry per chapter/section
- [ ] **Visual QA complete:** Every page exported as PNG and inspected
- [ ] **Contrast ratios verified:** All text passes WCAG AA (4.5:1 minimum)
- [ ] **Text selectable:** Copy/paste works in the final PDF
- [ ] **Copyright page placed at end** (not in front matter)
- [ ] **Title propagated everywhere:** Copyright page, PDF metadata, running headers, review checklists, KDP metadata
- [ ] **Attributions complete:** Every borrowed idea credited in-text
- [ ] **Fact-check complete:** Every named claim, statistic, and quote verified
- [ ] **Sensitivity review complete:** Gender, economic, cultural assumptions checked
- [ ] **KDP metadata package ready:** Title, subtitle, keywords, categories, description, pricing
- [ ] **AI disclosure added** (if applicable, per KDP requirements)
- [ ] **Word spacing scan passes:** No lines above 10pt average gap
- [ ] **Illustrations reviewed** (if applicable): No AI art bugs (extra fingers, garbled text)
- [ ] **Progress tracker updated:** Final word count, page count, completion status

---

*This manual documents a complete, reusable procedure for producing a publication-ready book using Claude Code. Adapt it to your genre, your voice, and your project.*

---

## A Note On Editions

This manual is intended to be a living document. The Waves Method is stable. The tools it runs on are not.

Expect, and plan for, the following:

- **Tool updates.** Claude models improve every few months. PDF libraries evolve. KDP adds and removes features. When a step in this manual fails because a tool changed, the Waves Method still works — swap the tool, keep the wave.
- **Workbook edition.** A companion workbook (expanded exercises, fill-in templates, chapter planning sheets) is a natural next artifact. Build it for yourself first; publish it if others ask.
- **Audio edition.** The Introduction, Mindset Reset, and Phase 13 read especially well aloud. An audio version of those sections is a useful standalone asset.
- **Genre editions.** The core is genre-agnostic, but specialised editions — fiction, memoir, business, academic — sharpen examples for each. The present manual is the seed. Genre editions are the branches.
- **Team edition.** For small publishers, agencies, or in-house content teams running this method at scale, a team edition can add multi-author style governance, shared checklist libraries, and cross-project tracking.
- **Annual revision cadence.** Plan to update the manual at least once a year. Tag each version. Keep a `CHANGELOG.md` beside it. Readers who buy v1 should see clear upgrade paths to v2.

The method outlives the manual. Edit the manual freely. Do not edit the method lightly.

