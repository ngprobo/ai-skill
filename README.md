# ai-skill — Probo's AI skill library (AWS Quick)

Repo: https://github.com/ngprobo/ai-skill · local: `~/Downloads/quick-plugins` · v0.4 · updated 2026-12-11

**39 own skills in 11 plugins + 3 third-party skills.** Each plugin: `.quick-plugin/plugin.json` + `skills/<skill>/SKILL.md` (+ `scripts/`, `references/`, `formats/`). Full per-skill detail: **[CATALOG.md](CATALOG.md)**.

> ⚠️ Keep this repo **PRIVATE** — internal CPI process, CGK site codes, a Procore company ID and aliases.

## How the skills connect
```
                    ┌──────────────── probo-mode (router) ────────────────┐
in-your-own-words ◀─┤ restate goal → pick skill → verify → stop before      ├─▶ work-documentation
backlog-md ◀────────┤ outbound action → document                          │   (CPI-Kiro, auto)
                    └──┬──────────┬───────────┬────────────┬─────────┬────┘
            cpi-safety-stack  cpi-delivery-kit  cpi-engineering-kit  writing-kit  pmo-kit
                       │
   presentation-kit (explainers · demos · data animation · illustration) · career-stack
   prototype-kit · design-extractor-kit · seller-central-kit
                       │
               eval-playbook (test any skill)
```

## Skill map
| Plugin | Skill | What it does | When to use | Say |
|---|---|---|---|---|
| probo-stack | **probo-mode** | Router for all work: restates the goal, picks the right skill, applies pmstack principles, verifies, stops before outbound actions, then documents. | Start of any multi-step task, or when you want rigour. | "probo-mode …" |
| probo-stack | **in-your-own-words** | Restates your intent (goal, assumptions, open questions, out of scope) before anything is built. | Long, ambiguous or costly requests; redoing work you called wrong. | "in your own words", "klarifikasi dulu" |
| probo-stack | **backlog-md** | Markdown task board: one task = one file with acceptance criteria, Definition of Done, dependencies, 3 review checkpoints (spec → plan → result); board + decisions. After MrLesk/Backlog.md. | Work too big for one session; tracking open items. | "backlog", "buat task", "kerjakan CPI-1", "apa yang ready" |
| probo-stack | **eval-playbook** | Tests any skill with a rubric: runner sub-agent executes, separate grader scores with evidence. | After creating/changing a skill, or when quality drops. | "eval skill X" |
| probo-stack | **work-documentation** | Documents every piece of work in ~/Downloads/CPI-Kiro: tracker, per-project README + chat-log, case studies. | Automatically at the end of every session. | "dokumentasikan", "update tracker" |
| cpi-safety-stack | **cpi-uor-report** | Kingpin Unsafe Observation Rate (#1115956) from Procore observations, tied to DCCD hours. | Monthly, when a new observations export arrives. | "refresh UOR report" |
| cpi-safety-stack | **select-top-safety-observations** | Monthly Top 5 safety observations + one recognition with a locked scoring model. | Monthly bulletin / review. | "select top safety observations" |
| cpi-safety-stack | **cpi-vendor-audit-coverage** | Vendor safety audit coverage (#1061688) with RetroWSU construction-start check. | Monthly Kingpin update. | "refresh vendor audit coverage" |
| cpi-safety-stack | **safety-vendor-audit-tentative-list** | Projects > USD 750k with construction start in a target year (Redshift). | Planning next year's audits. | "update tentative vendor audit list" |
| cpi-safety-stack | **list-overdue-safety-observations** | Observations open past N days + per-PM reminder email with Procore links. | Close-out chase. | "list overdue safety observations" |
| cpi-safety-stack | **cpi-monthly-safety-review** | Monthly CPI APJC Safety Review DOCX in the locked layout. | Month end, before sending to leadership. | "build monthly CPI safety review" |
| cpi-delivery-kit | **delivery-assurance-scorecard** | Evidence-based health on Schedule, Delivery, Quality, Safety; 20 rules (8 automated); NO-DATA = Amber. | Gate reviews, steering packs. | "delivery assurance", "gate review" |
| cpi-delivery-kit | **minutes-of-meeting-writer** | MoM DOCX + email; compares statements with SOW/contract/BOQ and flags gaps. | After bid clarification, battery limit, kick-off, progress meetings. | "buat MoM" |
| cpi-delivery-kit | **schedule-visual-timeline** | One-page HTML timeline: zone phases, overlaps, critical milestones. | Combining vendor schedules into one picture. | "get visual", "timeline html" |
| cpi-delivery-kit | **cpi-vendor-offer-comparison** | Bids vs main BQ + 3-point parametric; cost drivers, target price, CAR position. | Bid evaluation, negotiation prep. | "vendor offer comparison" |
| cpi-engineering-kit | **pid-to-kg-quick** | P&ID/PFD/schematic → process knowledge graph, DuckDB, DEXPI; system check (standard + field) and system description with sequence of operation and contingency. | Digitising fire/hydrant/chiller drawings; process descriptions. | "P&ID ke knowledge graph", "buat system description dari PID" |
| cpi-engineering-kit | **sld-to-kg** | MV/LV single-line → electrical knowledge graph, energisation QA, system description with contingency. | Reading SLDs; what goes dead if a breaker opens. | "baca SLD", "buat system description dari SLD" |
| writing-kit | **technical-writing** | 14 locked formats: GSU, WSU, SOW, MOP/SOP, narrative, PRFAQ, one-pager, MBR/QBR/LL, bulletin, field report, proposal/BAST. | Any formal document or template re-creation. | "tulis GSU", "buat SOW" |
| writing-kit | **email-writing** | 42 email case types from real mail, incl. leadership/org announcements, responding, bigger-scope reports, OP1/OP2. | Any email or reply. | "draft email", "launch announcement" |
| pmo-kit | **program-manager-pmo** | Rhythm of business, team goals & Kingpin, scope of role & level guideline, safety & quality guidelines, office hours. | Designing forums, goals, standards; bigger-role prep. | "PMO", "Kingpin", "office hours" |
| presentation-kit | **blueprint-explainer** | Patent-sheet style animated explainers (ID/EN) → HTML/MP4/GIF. | Explaining how a system or process works. | "buat blueprint" |
| presentation-kit | **video-explainer-router** | Picks Motion, Illustrated or 3D for a ~1-minute explainer video, then builds it. | Explainer video when style is not chosen yet. | "buat video explainer" |
| presentation-kit | **explainer-video-html-tts** | Narrated 1080p explainer: manuscript → local TTS → HTML scenes → MP4. | Longer narrated concept videos. | "buat explainer video" |
| presentation-kit | **explainer-video-hyperframes** | ~60 s motion/illustrated explainer (16:9 or 9:16) with narration, captions, BGM/SFX. | Short reels or architecture-flow explainers. | "motion explainer" |
| presentation-kit | **recorded-demo-video** | Recorded demo with PresentationKit: plan → script → slides → record → final. | Launch reviews, narrated walkthroughs with slides. | "buat recorded demo" |
| presentation-kit | **recordly-demo** | Shot list, safe-screen checklist, record & edit recipe, export check for the Recordly app (AGPLv3, used as external app). | Short screen demos or GIFs without slides. | "rekam demo recordly", "GIF demo" |
| presentation-kit | **generative-illustration** | Small AI-generated elements animated by code into motion poems / visual metaphors; Python render. | 6–10 s concept visuals for LinkedIn, decks, Slack. | "animasi ilustrasi", "motion poem" |
| presentation-kit | **data-animation** | Data → MP4/GIF with exact numbers every frame: line vs target, bar race, count-up, KPI cards. | Animated KPIs for newsletters, reviews, LinkedIn. | "animasikan data", "bar chart race" |
| presentation-kit | **book-illustration** | Manuscript markers → style-locked, character-consistent scenes via Quick image generation; judge, upscale, proof sheet, resumable. Free edition of book-illustration-engine. | Illustrating books or stories with recurring characters. | "ilustrasikan buku", "karakter konsisten" |
| career-stack | **work-contribution-drafting** | A to Z Work Contributions from your own evidence, per official steering v2.0.0: one project each, verbs match evidence, numbers from artifacts, ≤200 words, LPs as tags, work samples. | Self-review, talent review, promotion prep. | "draft work contribution" |
| career-stack | **development-tracker-update** | Development plan & progress tracker from evidence + 1:1 summary for the manager. | Before 1:1s; weekly development progress. | "update development tracker" |
| prototype-kit | **design-voice-html-prototype** | Design voice → single-file interactive HTML prototype (mobile-first + web); optional Intelligent UI cards (timeline, form, compare, estimate, checklist, approve) for assistant-style prototypes. | New app/business ideas, iterations. | "buat prototipe html" |
| prototype-kit | **feature-map** | FEATURE_MAP.md so agents edit the right screen, function and state. | Before editing a large prototype or handoff. | "buat feature map" |
| design-extractor-kit | **pptx-design-extractor** | Design system / DESIGN.md from PPTX/POTX; brand adherence checks. | Making slides match a template. | "extract design from template" |
| design-extractor-kit | **docx-design-extractor** | DOCX design extraction (scripts only, SKILL.md pending). | — | — |
| design-extractor-kit | **html-design-extractor** | HTML design extraction (scripts only, SKILL.md pending). | — | — |
| seller-central-kit | **seller-central-account-setup** | Seller Central account setup. | Seller onboarding. | "seller central setup" |
| seller-central-kit | **seller-central-listing-issues** | Diagnose and fix listing issues. | Suppressed or broken listings. | "listing issues" |
| seller-central-kit | **seller-central-fba-inbound** | FBA inbound shipment management. | Planning FBA shipments. | "FBA inbound" |

## New in v0.4 (2026-12-11)
work-contribution-drafting · recordly-demo · generative-illustration · data-animation · book-illustration (+ backlog-md, video explainers from v0.3).

## Examples (tested)
| Folder | Result |
|---|---|
| `cpi-engineering-kit/examples/cgk062_fh_test/` | Fire hydrant P&ID → 55 nodes/68 edges; system check 21 PASS/5 WARN; system description |
| `cpi-engineering-kit/examples/cgk065_mv_sld_test/` | MV SLD → MV-1A/1B, 6 RMUs, 6×750 kVA; contingency via ring NOP |
| `cpi-engineering-kit/docs/pid-to-kg-process.html` | Process diagram |

Engineering outputs are drafts — FRE/FE review before design, switching, LOTO, MOP or safety use.

## Licenses
| Source | Use | License |
|---|---|---|
| ScottDuncanAI/PID-to-Knowledge-Graph | `third_party/pid-to-kg/`, adapted in pid-to-kg-quick | MIT (DEXPI files CC BY 4.0) |
| iart-ai/generative-illustration-skills, iart-ai/data-animation-skills | adapted, upstream files in `references/` | MIT |
| ayushnagvanshi101098-ship-it/book-illustration-engine | ideas adapted (free Quick edition; original needs paid FAL/Gemini/Anthropic APIs) | MIT |
| intincrab/blueprint | blueprint-explainer scripts | MIT |
| webadderallorg/Recordly | external app only, not bundled | AGPLv3 |
| mattpocock/skills | `third_party/mattpocock-skills/` | see upstream |
| MrLesk/Backlog.md, cursor/plugins pstack, synergycodes/ng-diagram-single-line-diagram | ideas only, no code copied | — |
| Highcharts (schedule-visual-timeline) | licensed via Quick; needs own license outside Quick | commercial |
| Amazon Polly (recorded-demo-video, AI voice) | pay-per-use AWS service | — |

## Push
```
cd ~/Downloads/quick-plugins
git add .
git commit -m "ai-skill v0.4: 39 skills — book-illustration, data-animation, generative-illustration, recordly-demo, work-contribution-drafting"
git push
```
