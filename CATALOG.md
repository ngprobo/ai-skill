# Skill catalog — what each skill does and when to use it

Updated 2026-12-11 · 39 own skills in 11 plugins. Use the trigger phrase, or start with `probo-mode …` and let it route.


## probo-stack
_Core operating system: router, intent clarification, task backlog, skill evaluation, work documentation_

### probo-mode
- **What:** Router for all work: restates the goal, picks the right skill, applies pmstack principles, verifies, stops before outbound actions, then documents.
- **When to use:** Start of any multi-step task, or when you want rigour.
- **Say:** "probo-mode …"
- **Output:** Playbook output + PASS/FAIL check + chat-log entry
- **Path:** `probo-stack/skills/probo-mode/SKILL.md`

### in-your-own-words
- **What:** Restates your intent (goal, assumptions, open questions, out of scope) before anything is built.
- **When to use:** Long, ambiguous or costly requests; redoing work you called wrong.
- **Say:** "in your own words", "klarifikasi dulu"
- **Output:** Restatement + decision card
- **Path:** `probo-stack/skills/in-your-own-words/SKILL.md`

### backlog-md
- **What:** Markdown task board: one task = one file with acceptance criteria, Definition of Done, dependencies, 3 review checkpoints (spec → plan → result); board + decisions. After MrLesk/Backlog.md.
- **When to use:** Work too big for one session; tracking open items.
- **Say:** "backlog", "buat task", "kerjakan CPI-1", "apa yang ready"
- **Output:** CPI-Kiro/backlog/ tasks, board.md/html, decisions
- **Path:** `probo-stack/skills/backlog-md/SKILL.md`

### eval-playbook
- **What:** Tests any skill with a rubric: runner sub-agent executes, separate grader scores with evidence.
- **When to use:** After creating/changing a skill, or when quality drops.
- **Say:** "eval skill X"
- **Output:** Scored eval report + fixes
- **Path:** `probo-stack/skills/eval-playbook/SKILL.md`

### work-documentation
- **What:** Documents every piece of work in ~/Downloads/CPI-Kiro: tracker, per-project README + chat-log, case studies.
- **When to use:** Automatically at the end of every session.
- **Say:** "dokumentasikan", "update tracker"
- **Output:** Tracker + chat-log entries
- **Path:** `probo-stack/skills/work-documentation/SKILL.md`


## cpi-safety-stack
_CPI APJC monthly safety rhythm: UOR, top observations, vendor audit, overdue chase, monthly review_

### cpi-uor-report
- **What:** Kingpin Unsafe Observation Rate (#1115956) from Procore observations, tied to DCCD hours.
- **When to use:** Monthly, when a new observations export arrives.
- **Say:** "refresh UOR report"
- **Output:** UOR PDF + GSU text
- **Path:** `cpi-safety-stack/skills/cpi-uor-report/SKILL.md`

### select-top-safety-observations
- **What:** Monthly Top 5 safety observations + one recognition with a locked scoring model.
- **When to use:** Monthly bulletin / review.
- **Say:** "select top safety observations"
- **Output:** Ranked list + write-ups
- **Path:** `cpi-safety-stack/skills/select-top-safety-observations/SKILL.md`

### cpi-vendor-audit-coverage
- **What:** Vendor safety audit coverage (#1061688) with RetroWSU construction-start check.
- **When to use:** Monthly Kingpin update.
- **Say:** "refresh vendor audit coverage"
- **Output:** Coverage PDF + GSU text
- **Path:** `cpi-safety-stack/skills/cpi-vendor-audit-coverage/SKILL.md`

### safety-vendor-audit-tentative-list
- **What:** Projects > USD 750k with construction start in a target year (Redshift).
- **When to use:** Planning next year's audits.
- **Say:** "update tentative vendor audit list"
- **Output:** Project list
- **Path:** `cpi-safety-stack/skills/safety-vendor-audit-tentative-list/SKILL.md`

### list-overdue-safety-observations
- **What:** Observations open past N days + per-PM reminder email with Procore links.
- **When to use:** Close-out chase.
- **Say:** "list overdue safety observations"
- **Output:** Overdue table + draft email
- **Path:** `cpi-safety-stack/skills/list-overdue-safety-observations/SKILL.md`

### cpi-monthly-safety-review
- **What:** Monthly CPI APJC Safety Review DOCX in the locked layout.
- **When to use:** Month end, before sending to leadership.
- **Say:** "build monthly CPI safety review"
- **Output:** Safety Review DOCX
- **Path:** `cpi-safety-stack/skills/cpi-monthly-safety-review/SKILL.md`


## cpi-delivery-kit
_Project delivery: assurance scorecard, MoM, schedule timeline, vendor offer comparison_

### delivery-assurance-scorecard
- **What:** Evidence-based health on Schedule, Delivery, Quality, Safety; 20 rules (8 automated); NO-DATA = Amber.
- **When to use:** Gate reviews, steering packs.
- **Say:** "delivery assurance", "gate review"
- **Output:** Interactive scorecard + exceptions
- **Path:** `cpi-delivery-kit/skills/delivery-assurance-scorecard/SKILL.md`

### minutes-of-meeting-writer
- **What:** MoM DOCX + email; compares statements with SOW/contract/BOQ and flags gaps.
- **When to use:** After bid clarification, battery limit, kick-off, progress meetings.
- **Say:** "buat MoM"
- **Output:** MoM DOCX + email body
- **Path:** `cpi-delivery-kit/skills/minutes-of-meeting-writer/SKILL.md`

### schedule-visual-timeline
- **What:** One-page HTML timeline: zone phases, overlaps, critical milestones.
- **When to use:** Combining vendor schedules into one picture.
- **Say:** "get visual", "timeline html"
- **Output:** HTML timeline
- **Path:** `cpi-delivery-kit/skills/schedule-visual-timeline/SKILL.md`

### cpi-vendor-offer-comparison
- **What:** Bids vs main BQ + 3-point parametric; cost drivers, target price, CAR position.
- **When to use:** Bid evaluation, negotiation prep.
- **Say:** "vendor offer comparison"
- **Output:** Comparison workbook + negotiation points
- **Path:** `cpi-delivery-kit/skills/cpi-vendor-offer-comparison/SKILL.md`


## cpi-engineering-kit
_Engineering drawings to data: P&ID and SLD to knowledge graph, system check, system description_

### pid-to-kg-quick
- **What:** P&ID/PFD/schematic → process knowledge graph, DuckDB, DEXPI; system check (standard + field) and system description with sequence of operation and contingency.
- **When to use:** Digitising fire/hydrant/chiller drawings; process descriptions.
- **Say:** "P&ID ke knowledge graph", "buat system description dari PID"
- **Output:** kg/, system_check.md, system_description.md/.docx
- **Path:** `cpi-engineering-kit/skills/pid-to-kg-quick/SKILL.md`

### sld-to-kg
- **What:** MV/LV single-line → electrical knowledge graph, energisation QA, system description with contingency.
- **When to use:** Reading SLDs; what goes dead if a breaker opens.
- **Say:** "baca SLD", "buat system description dari SLD"
- **Output:** kg_sld/, system_description.md/.docx
- **Path:** `cpi-engineering-kit/skills/sld-to-kg/SKILL.md`


## writing-kit
_Technical writing (14 formats) and email writing (42 case types incl. OP1/OP2)_

### technical-writing
- **What:** 14 locked formats: GSU, WSU, SOW, MOP/SOP, narrative, PRFAQ, one-pager, MBR/QBR/LL, bulletin, field report, proposal/BAST.
- **When to use:** Any formal document or template re-creation.
- **Say:** "tulis GSU", "buat SOW"
- **Output:** Paste-ready text or DOCX
- **Path:** `writing-kit/skills/technical-writing/SKILL.md`

### email-writing
- **What:** 42 email case types from real mail, incl. leadership/org announcements, responding, bigger-scope reports, OP1/OP2.
- **When to use:** Any email or reply.
- **Say:** "draft email", "launch announcement"
- **Output:** Draft email (never sent without approval)
- **Path:** `writing-kit/skills/email-writing/SKILL.md`


## pmo-kit
_Program Manager / PMO: rhythm of business, Kingpin, scope of role, safety & quality guidelines, office hours_

### program-manager-pmo
- **What:** Rhythm of business, team goals & Kingpin, scope of role & level guideline, safety & quality guidelines, office hours.
- **When to use:** Designing forums, goals, standards; bigger-role prep.
- **Say:** "PMO", "Kingpin", "office hours"
- **Output:** RoB calendar, goal summary, guidelines
- **Path:** `pmo-kit/skills/program-manager-pmo/SKILL.md`


## presentation-kit
_Visual storytelling: explainers, explainer videos, recorded/screen demos, data animation, generative and book illustration_

### blueprint-explainer
- **What:** Patent-sheet style animated explainers (ID/EN) → HTML/MP4/GIF.
- **When to use:** Explaining how a system or process works.
- **Say:** "buat blueprint"
- **Output:** HTML + exports
- **Path:** `presentation-kit/skills/blueprint-explainer/SKILL.md`

### video-explainer-router
- **What:** Picks Motion, Illustrated or 3D for a ~1-minute explainer video, then builds it.
- **When to use:** Explainer video when style is not chosen yet.
- **Say:** "buat video explainer"
- **Output:** ~60–75 s video
- **Path:** `presentation-kit/skills/video-explainer-router/SKILL.md`

### explainer-video-html-tts
- **What:** Narrated 1080p explainer: manuscript → local TTS → HTML scenes → MP4.
- **When to use:** Longer narrated concept videos.
- **Say:** "buat explainer video"
- **Output:** MP4
- **Path:** `presentation-kit/skills/explainer-video-html-tts/SKILL.md`

### explainer-video-hyperframes
- **What:** ~60 s motion/illustrated explainer (16:9 or 9:16) with narration, captions, BGM/SFX.
- **When to use:** Short reels or architecture-flow explainers.
- **Say:** "motion explainer"
- **Output:** MP4
- **Path:** `presentation-kit/skills/explainer-video-hyperframes/SKILL.md`

### recorded-demo-video
- **What:** Recorded demo with PresentationKit: plan → script → slides → record → final.
- **When to use:** Launch reviews, narrated walkthroughs with slides.
- **Say:** "buat recorded demo"
- **Output:** MP4 + live deck
- **Path:** `presentation-kit/skills/recorded-demo-video/SKILL.md`

### recordly-demo
- **What:** Shot list, safe-screen checklist, record & edit recipe, export check for the Recordly app (AGPLv3, used as external app).
- **When to use:** Short screen demos or GIFs without slides.
- **Say:** "rekam demo recordly", "GIF demo"
- **Output:** demo-plan.md, MP4/GIF
- **Path:** `presentation-kit/skills/recordly-demo/SKILL.md`

### generative-illustration
- **What:** Small AI-generated elements animated by code into motion poems / visual metaphors; Python render.
- **When to use:** 6–10 s concept visuals for LinkedIn, decks, Slack.
- **Say:** "animasi ilustrasi", "motion poem"
- **Output:** MP4/GIF
- **Path:** `presentation-kit/skills/generative-illustration/SKILL.md`

### data-animation
- **What:** Data → MP4/GIF with exact numbers every frame: line vs target, bar race, count-up, KPI cards.
- **When to use:** Animated KPIs for newsletters, reviews, LinkedIn.
- **Say:** "animasikan data", "bar chart race"
- **Output:** MP4/GIF + source line
- **Path:** `presentation-kit/skills/data-animation/SKILL.md`

### book-illustration
- **What:** Manuscript markers → style-locked, character-consistent scenes via Quick image generation; judge, upscale, proof sheet, resumable. Free edition of book-illustration-engine.
- **When to use:** Illustrating books or stories with recurring characters.
- **Say:** "ilustrasikan buku", "karakter konsisten"
- **Output:** bible.json, manifest, final/*.png, proof sheet
- **Path:** `presentation-kit/skills/book-illustration/SKILL.md`


## career-stack
_Career: A to Z work contributions, development plan evidence and 1:1 prep_

### work-contribution-drafting
- **What:** A to Z Work Contributions from your own evidence, per official steering v2.0.0: one project each, verbs match evidence, numbers from artifacts, ≤200 words, LPs as tags, work samples.
- **When to use:** Self-review, talent review, promotion prep.
- **Say:** "draft work contribution"
- **Output:** Contribution i of N + notes
- **Path:** `career-stack/skills/work-contribution-drafting/SKILL.md`

### development-tracker-update
- **What:** Development plan & progress tracker from evidence + 1:1 summary for the manager.
- **When to use:** Before 1:1s; weekly development progress.
- **Say:** "update development tracker"
- **Output:** Tracker + 1-page summary
- **Path:** `career-stack/skills/development-tracker-update/SKILL.md`


## prototype-kit
_Design-voice HTML prototypes and feature maps_

### design-voice-html-prototype
- **What:** Design voice → single-file interactive HTML prototype (mobile-first + web); optional Intelligent UI cards (timeline, form, compare, estimate, checklist, approve) for assistant-style prototypes.
- **When to use:** New app/business ideas, iterations.
- **Say:** "buat prototipe html"
- **Output:** HTML prototype
- **Path:** `prototype-kit/skills/design-voice-html-prototype/SKILL.md`

### feature-map
- **What:** FEATURE_MAP.md so agents edit the right screen, function and state.
- **When to use:** Before editing a large prototype or handoff.
- **Say:** "buat feature map"
- **Output:** FEATURE_MAP.md
- **Path:** `prototype-kit/skills/feature-map/SKILL.md`


## design-extractor-kit
_Extract design systems from PPTX/DOCX/HTML templates_

### pptx-design-extractor
- **What:** Design system / DESIGN.md from PPTX/POTX; brand adherence checks.
- **When to use:** Making slides match a template.
- **Say:** "extract design from template"
- **Output:** DESIGN.md + tokens
- **Path:** `design-extractor-kit/skills/pptx-design-extractor/SKILL.md`

### docx-design-extractor
- **What:** DOCX design extraction (scripts only, SKILL.md pending).
- **When to use:** —
- **Say:** —
- **Output:** —
- **Path:** `design-extractor-kit/skills/docx-design-extractor/SKILL.md`

### html-design-extractor
- **What:** HTML design extraction (scripts only, SKILL.md pending).
- **When to use:** —
- **Say:** —
- **Output:** —
- **Path:** `design-extractor-kit/skills/html-design-extractor/SKILL.md`


## seller-central-kit
_Amazon Seller Central workflows_

### seller-central-account-setup
- **What:** Seller Central account setup.
- **When to use:** Seller onboarding.
- **Say:** "seller central setup"
- **Output:** Checklist
- **Path:** `seller-central-kit/skills/seller-central-account-setup/SKILL.md`

### seller-central-listing-issues
- **What:** Diagnose and fix listing issues.
- **When to use:** Suppressed or broken listings.
- **Say:** "listing issues"
- **Output:** Fix plan
- **Path:** `seller-central-kit/skills/seller-central-listing-issues/SKILL.md`

### seller-central-fba-inbound
- **What:** FBA inbound shipment management.
- **When to use:** Planning FBA shipments.
- **Say:** "FBA inbound"
- **Output:** Shipment plan
- **Path:** `seller-central-kit/skills/seller-central-fba-inbound/SKILL.md`
