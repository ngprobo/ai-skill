# Skill catalog — what each skill does and when to use it

Updated 2026-12-10 · 36 own skills in 11 plugins. Ask Quick with the trigger phrase, or start with `probo-mode …` and let it route.


## probo-stack
_Core operating system: router, intent clarification, task backlog, skill evaluation, work documentation_

### probo-mode
- **What:** Router for all work: restates the goal, picks the right skill (15 playbooks), applies pmstack principles, verifies, stops before any outbound action, then runs Work Documentation.
- **When to use:** Start of any multi-step CPI/PM task, or when you want rigour.
- **Say:** "probo-mode …", "kerjakan dengan rigor"
- **Output:** Chosen playbook output + PASS/FAIL check + chat-log entry
- **Path:** `probo-stack/skills/probo-mode/SKILL.md`

### in-your-own-words
- **What:** Restates your intent (goal, assumptions, open questions, out of scope) before anything is built.
- **When to use:** Long, ambiguous or costly requests; redoing work you called wrong.
- **Say:** "in your own words", "klarifikasi dulu"
- **Output:** Restatement + decision card; locked decisions
- **Path:** `probo-stack/skills/in-your-own-words/SKILL.md`

### backlog-md
- **What:** Markdown task board: one task = one file with acceptance criteria, Definition of Done, dependencies and 3 review checkpoints (spec → plan → result). Board + decision log. After MrLesk/Backlog.md.
- **When to use:** Work too big for one session; tracking open items across CPI, skills, career.
- **Say:** "backlog", "buat task", "board", "kerjakan CPI-1", "apa yang ready"
- **Output:** CPI-Kiro/backlog/tasks/*.md, board.md/html, decisions/
- **Path:** `probo-stack/skills/backlog-md/SKILL.md`

### eval-playbook
- **What:** Tests any skill with a rubric: runner sub-agent executes, separate grader scores with evidence, then improvement advice.
- **When to use:** After creating/changing a skill, or when output quality drops.
- **Say:** "eval skill X", "uji skill"
- **Output:** Scored eval report + recommended fixes
- **Path:** `probo-stack/skills/eval-playbook/SKILL.md`

### work-documentation
- **What:** Keeps every piece of work documented in ~/Downloads/CPI-Kiro: tracker, per-project README + chat-log, case studies.
- **When to use:** Automatically at the end of every session; or when you ask where a project's files are.
- **Say:** "dokumentasikan", "update tracker", "buat case study"
- **Output:** project-tracker.md, projects/<area>-<slug>/chat-log.md
- **Path:** `probo-stack/skills/work-documentation/SKILL.md`


## cpi-safety-stack
_CPI APJC monthly safety rhythm: UOR, top observations, vendor audit, overdue chase, monthly review_

### cpi-uor-report
- **What:** Kingpin Unsafe Observation Rate (#1115956) from the Procore observations export, tied to DCCD hours.
- **When to use:** Monthly, when a new observations breakout arrives.
- **Say:** "refresh UOR report"
- **Output:** UOR PDF + GSU text
- **Path:** `cpi-safety-stack/skills/cpi-uor-report/SKILL.md`

### select-top-safety-observations
- **What:** Picks the monthly Top 5 safety observations + one recognition with a locked scoring model.
- **When to use:** Monthly bulletin / review.
- **Say:** "select top safety observations"
- **Output:** Ranked list + write-ups
- **Path:** `cpi-safety-stack/skills/select-top-safety-observations/SKILL.md`

### cpi-vendor-audit-coverage
- **What:** Vendor safety audit coverage (#1061688) with RetroWSU construction-start check.
- **When to use:** Monthly Kingpin update; checking slipped starts.
- **Say:** "refresh vendor audit coverage"
- **Output:** Coverage PDF + GSU text
- **Path:** `cpi-safety-stack/skills/cpi-vendor-audit-coverage/SKILL.md`

### safety-vendor-audit-tentative-list
- **What:** Projects > USD 750k with construction start in a target year (DCCP Redshift).
- **When to use:** Planning next year's vendor audits.
- **Say:** "update tentative vendor audit list"
- **Output:** Project list
- **Path:** `cpi-safety-stack/skills/safety-vendor-audit-tentative-list/SKILL.md`

### list-overdue-safety-observations
- **What:** Observations open past N days + per-PM reminder email with Procore deep links.
- **When to use:** Weekly/monthly close-out chase.
- **Say:** "list overdue safety observations"
- **Output:** Overdue table + draft email
- **Path:** `cpi-safety-stack/skills/list-overdue-safety-observations/SKILL.md`

### cpi-monthly-safety-review
- **What:** Monthly CPI APJC Safety Review DOCX in the locked layout (Kingpin, UOR, observations, PM of the month, audits, asks).
- **When to use:** Month end, before sending to Prasad / CPI APJC.
- **Say:** "build monthly CPI safety review"
- **Output:** Safety Review DOCX
- **Path:** `cpi-safety-stack/skills/cpi-monthly-safety-review/SKILL.md`


## cpi-delivery-kit
_Project delivery: assurance scorecard, MoM, schedule timeline, vendor offer comparison_

### delivery-assurance-scorecard
- **What:** Evidence-based project health on 4 pillars (Schedule, Delivery, Quality, Safety), 20 rules (8 automated), NO-DATA = Amber.
- **When to use:** Gate reviews, steering packs, 'which project is red'.
- **Say:** "delivery assurance", "health check proyek", "gate review"
- **Output:** Interactive scorecard + exceptions
- **Path:** `cpi-delivery-kit/skills/delivery-assurance-scorecard/SKILL.md`

### minutes-of-meeting-writer
- **What:** MoM DOCX + email; compares what was said with SOW/contract/BOQ and flags gaps.
- **When to use:** After bid clarification, battery limit, kick-off or progress meetings.
- **Say:** "buat MoM", "notulen"
- **Output:** MoM DOCX + email body
- **Path:** `cpi-delivery-kit/skills/minutes-of-meeting-writer/SKILL.md`

### schedule-visual-timeline
- **What:** One-page HTML timeline from vendor schedules: zone phases, overlap bands, critical milestones.
- **When to use:** Combining several schedules into one picture.
- **Say:** "get visual", "timeline html"
- **Output:** HTML timeline
- **Path:** `cpi-delivery-kit/skills/schedule-visual-timeline/SKILL.md`

### cpi-vendor-offer-comparison
- **What:** Vendor bids vs main BQ and 3-point parametric estimate; cost drivers, target price per line, CAR position.
- **When to use:** Bid evaluation and negotiation prep.
- **Say:** "vendor offer comparison", "bandingkan penawaran vendor"
- **Output:** Comparison workbook + negotiation points
- **Path:** `cpi-delivery-kit/skills/cpi-vendor-offer-comparison/SKILL.md`


## cpi-engineering-kit
_Engineering drawings to data: P&ID and SLD to knowledge graph, system check, system description_

### pid-to-kg-quick
- **What:** P&ID / PFD / schematic PDF → process knowledge graph (flow, instruments, loops), DuckDB, DEXPI; system check (engineering standard + field) and system description with sequence of operation and automatic contingency. Quick adaptation of pid-to-kg (MIT).
- **When to use:** Digitising fire, hydrant, chiller or pump-room drawings; 'what is upstream of X'; writing a process description.
- **Say:** "P&ID ke knowledge graph", "buat system description dari PID", "deskripsi proses", "sequence of operation"
- **Output:** kg/ (graph, DuckDB, summary, QA, DEXPI), system_check.md, system_description.md/.docx
- **Path:** `cpi-engineering-kit/skills/pid-to-kg-quick/SKILL.md`

### sld-to-kg
- **What:** MV/LV single-line diagram → electrical knowledge graph (sources, switchboards, breakers with normal state, RMU ring, transformers, CT/VT, relays, interlocks), energisation QA and system description with contingency.
- **When to use:** Reading SLDs, 'what goes dead if breaker X opens', normally-open points, writing an electrical system description.
- **Say:** "baca SLD", "single line diagram", "buat system description dari SLD"
- **Output:** kg_sld/ (graph, DuckDB, summary, QA, Mermaid), system_description.md/.docx
- **Path:** `cpi-engineering-kit/skills/sld-to-kg/SKILL.md`


## writing-kit
_Technical writing (14 formats) and email writing (42 case types incl. OP1/OP2)_

### technical-writing
- **What:** 14 locked document formats: GSU, WSU, SOW, MOP/SOP, narrative/decision memo, PRFAQ, one-pager/flash, MBR/QBR/LL, bulletin, field report, proposal/BAST.
- **When to use:** Any formal document or re-creating one from a template.
- **Say:** "tulis GSU", "buat SOW", "buat MOP", "decision memo"
- **Output:** Paste-ready text or DOCX
- **Path:** `writing-kit/skills/technical-writing/SKILL.md`

### email-writing
- **What:** 42 email case types from real mail: project ops, cross-team approvals, leadership/org announcements, responding, bigger-scope reports, launch announcements, OP1/OP2.
- **When to use:** Any email or reply, from vendor follow-up to org-wide launch.
- **Say:** "draft email", "balas email", "launch announcement", "email OP2"
- **Output:** Draft email (never sent without approval)
- **Path:** `writing-kit/skills/email-writing/SKILL.md`


## pmo-kit
_Program Manager / PMO: rhythm of business, Kingpin, scope of role, safety & quality guidelines, office hours_

### program-manager-pmo
- **What:** Runs PMO mechanisms: rhythm of business, team goals & Kingpin, scope of role & level guideline, safety & quality guidelines, office hours.
- **When to use:** Designing forums, consolidating goals, writing standards, preparing for a bigger role.
- **Say:** "PMO", "Kingpin", "scope of role", "office hours"
- **Output:** RoB calendar, goal summary, guidelines, invites
- **Path:** `pmo-kit/skills/program-manager-pmo/SKILL.md`


## presentation-kit
_Explainers, explainer videos and recorded demos_

### blueprint-explainer
- **What:** Patent-sheet style animated explainers (ID/EN) → HTML/MP4/GIF.
- **When to use:** Explaining how a system or process works, visually.
- **Say:** "buat blueprint", "explainer animasi"
- **Output:** HTML + exports
- **Path:** `presentation-kit/skills/blueprint-explainer/SKILL.md`

### video-explainer-router
- **What:** Picks Motion, Illustrated or 3D style for a ~1-minute explainer video, then runs it with media, voiceover and captions.
- **When to use:** When you want an explainer video and the style is not chosen yet.
- **Say:** "buat video explainer", "video penjelasan"
- **Output:** ~60–75 s video + review page
- **Path:** `presentation-kit/skills/video-explainer-router/SKILL.md`

### explainer-video-html-tts
- **What:** Narrated 1080p explainer the HTML way: manuscript → local TTS (Kokoro) → seekable HTML scenes → MP4 (from eisbaw/mped-skills).
- **When to use:** Longer narrated concept videos.
- **Say:** "buat explainer video", "video animasi konsep"
- **Output:** MP4
- **Path:** `presentation-kit/skills/explainer-video-html-tts/SKILL.md`

### explainer-video-hyperframes
- **What:** ~60 s motion/illustrated explainer (16:9 or 9:16) with Kokoro narration, word captions, BGM/SFX, rendered in HyperFrames (from philipkang-io).
- **When to use:** Short reels/shorts or architecture-flow explainers.
- **Say:** "motion explainer", "explainer 60 detik"
- **Output:** MP4
- **Path:** `presentation-kit/skills/explainer-video-hyperframes/SKILL.md`

### recordly-demo
- **What:** Shot list, safe-screen checklist, recording guide, edit recipe (auto-zoom, trims, speed, annotations, webcam bubble, styled frame) and export check for Recordly. The agent plans and checks; you record in the app.
- **When to use:** Short screen demos (60–120 s) of a prototype, Quick skill, dashboard or tool, without slides; GIFs for README/Slack.
- **Say:** "rekam demo recordly", "screen recording", "demo video cepat", "GIF demo"
- **Output:** demo-plan.md, .recordly project, checked MP4/GIF
- **Path:** `presentation-kit/skills/recordly-demo/SKILL.md`
- **License note:** Recordly is AGPLv3 — use the app; do not bundle or ship modified code.

### recorded-demo-video
- **What:** Recorded demo with PresentationKit: plan → script → slides → record → final, own voice or AI voice.
- **When to use:** Launch reviews, feature demos, narrated walkthroughs.
- **Say:** "buat recorded demo", "demo video"
- **Output:** MP4 + live deck
- **Path:** `presentation-kit/skills/recorded-demo-video/SKILL.md`


## career-stack
_Development plan evidence and 1:1 prep_

### work-contribution-drafting
- **What:** Drafts A to Z Work Contributions (EN) from your own work evidence — one project per contribution, verbs matched to evidence, numbers only from artifacts, ≤200 words (aim ~180), LPs as tags, work samples with online links, safe to publish. Based on the official steering file v2.0.0 (bundled in references/).
- **When to use:** Self-review, talent review, promotion prep, 'what were my biggest contributions this year'.
- **Say:** "draft work contribution", "buat work contribution", "A to Z contribution", "self-review"
- **Output:** Contribution i of N (name, dates, description, LPs, collaborators, work samples) + notes; paste into A to Z manually
- **Path:** `career-stack/skills/work-contribution-drafting/SKILL.md`

### development-tracker-update
- **What:** Development plan & progress tracker from evidence (email, meetings, Slack, Procore, MCM) + 1:1 summary for the manager.
- **When to use:** Before 1:1 with Ade; weekly development progress.
- **Say:** "update development tracker", "siapkan 1:1"
- **Output:** Tracker + 1-page 1:1 summary
- **Path:** `career-stack/skills/development-tracker-update/SKILL.md`


## prototype-kit
_Design-voice HTML prototypes and feature maps_

### design-voice-html-prototype
- **What:** Pick a design voice, build a single-file interactive HTML prototype (mobile-first + web).
- **When to use:** New business/app ideas, iterations v2, v3 …
- **Say:** "buat prototipe html interaktif"
- **Output:** HTML prototype
- **Path:** `prototype-kit/skills/design-voice-html-prototype/SKILL.md`

### feature-map
- **What:** FEATURE_MAP.md that tells agents where each screen, function and state lives.
- **When to use:** Before editing a large prototype or handing it to Kiro/Claude Code.
- **Say:** "buat feature map"
- **Output:** FEATURE_MAP.md
- **Path:** `prototype-kit/skills/feature-map/SKILL.md`


## design-extractor-kit
_Extract design systems from PPTX/DOCX/HTML templates_

### pptx-design-extractor
- **What:** Design system / DESIGN.md from PPTX/POTX templates; brand adherence checks.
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
- **What:** Amazon Seller Central account setup workflow.
- **When to use:** Seller account onboarding.
- **Say:** "seller central setup"
- **Output:** Steps/checklist
- **Path:** `seller-central-kit/skills/seller-central-account-setup/SKILL.md`

### seller-central-listing-issues
- **What:** Diagnose and fix Seller Central listing issues.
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
