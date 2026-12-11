# ai-skill — Probo's AI skill library (AWS Quick)

Repo: https://github.com/ngprobo/ai-skill · local: `~/Downloads/quick-plugins` · v0.3 · updated 2026-12-10

**36 own skills in 11 plugins + 3 third-party skills.** Each plugin folder has `.quick-plugin/plugin.json` and `skills/<skill>/SKILL.md` (+ `scripts/`, `references/`, `formats/`), layout after [cursor/plugins](https://github.com/cursor/plugins).
Full descriptions: **[CATALOG.md](CATALOG.md)** (what · when · say · output per skill).

> ⚠️ Keep this repo **PRIVATE**: skills contain internal CPI process, CGK site codes, a Procore company ID and aliases.

## How the skills connect
```
                    ┌──────────────── probo-mode (router) ────────────────┐
in-your-own-words ◀─┤ restate goal → pick skill → verify → stop before      ├─▶ work-documentation
(clarify first)     │ outbound action → document                          │   (CPI-Kiro tracker, auto)
backlog-md ◀────────┤ big work → tasks with spec → plan → result checkpoints│
                    └──┬──────────┬───────────┬────────────┬─────────┬────┘
            cpi-safety-stack  cpi-delivery-kit  cpi-engineering-kit  writing-kit  pmo-kit
            monthly safety    assurance · MoM ·  P&ID / SLD → KG,     docs ·       RoB · Kingpin ·
                              schedule · vendor  system description   emails       scope of role
                       │
       presentation-kit · career-stack · prototype-kit · design-extractor-kit · seller-central-kit
                       │
               eval-playbook (test any skill: runner + separate grader)
```

## Skill map
| Plugin | Skill | What it does | When to use | Say |
|---|---|---|---|---|
| probo-stack | **probo-mode** | Router for all work: restates the goal, picks the right skill (15 playbooks), applies pmstack principles, verifies, stops before any outbound action, then runs Work Documentation. | Start of any multi-step CPI/PM task, or when you want rigour. | "probo-mode …", "kerjakan dengan rigor" |
| probo-stack | **in-your-own-words** | Restates your intent (goal, assumptions, open questions, out of scope) before anything is built. | Long, ambiguous or costly requests; redoing work you called wrong. | "in your own words", "klarifikasi dulu" |
| probo-stack | **backlog-md** | Markdown task board: one task = one file with acceptance criteria, Definition of Done, dependencies and 3 review checkpoints (spec → plan → result). | Work too big for one session; tracking open items across CPI, skills, career. | "backlog", "buat task", "board", "kerjakan CPI-1", "apa yang ready" |
| probo-stack | **eval-playbook** | Tests any skill with a rubric: runner sub-agent executes, separate grader scores with evidence, then improvement advice. | After creating/changing a skill, or when output quality drops. | "eval skill X", "uji skill" |
| probo-stack | **work-documentation** | Keeps every piece of work documented in ~/Downloads/CPI-Kiro: tracker, per-project README + chat-log, case studies. | Automatically at the end of every session; or when you ask where a project's files are. | "dokumentasikan", "update tracker", "buat case study" |
| cpi-safety-stack | **cpi-uor-report** | Kingpin Unsafe Observation Rate (#1115956) from the Procore observations export, tied to DCCD hours. | Monthly, when a new observations breakout arrives. | "refresh UOR report" |
| cpi-safety-stack | **select-top-safety-observations** | Picks the monthly Top 5 safety observations + one recognition with a locked scoring model. | Monthly bulletin / review. | "select top safety observations" |
| cpi-safety-stack | **cpi-vendor-audit-coverage** | Vendor safety audit coverage (#1061688) with RetroWSU construction-start check. | Monthly Kingpin update; checking slipped starts. | "refresh vendor audit coverage" |
| cpi-safety-stack | **safety-vendor-audit-tentative-list** | Projects > USD 750k with construction start in a target year (DCCP Redshift). | Planning next year's vendor audits. | "update tentative vendor audit list" |
| cpi-safety-stack | **list-overdue-safety-observations** | Observations open past N days + per-PM reminder email with Procore deep links. | Weekly/monthly close-out chase. | "list overdue safety observations" |
| cpi-safety-stack | **cpi-monthly-safety-review** | Monthly CPI APJC Safety Review DOCX in the locked layout (Kingpin, UOR, observations, PM of the month, audits, asks). | Month end, before sending to Prasad / CPI APJC. | "build monthly CPI safety review" |
| cpi-delivery-kit | **delivery-assurance-scorecard** | Evidence-based project health on 4 pillars (Schedule, Delivery, Quality, Safety), 20 rules (8 automated), NO-DATA = Amber. | Gate reviews, steering packs, 'which project is red'. | "delivery assurance", "health check proyek", "gate review" |
| cpi-delivery-kit | **minutes-of-meeting-writer** | MoM DOCX + email; compares what was said with SOW/contract/BOQ and flags gaps. | After bid clarification, battery limit, kick-off or progress meetings. | "buat MoM", "notulen" |
| cpi-delivery-kit | **schedule-visual-timeline** | One-page HTML timeline from vendor schedules: zone phases, overlap bands, critical milestones. | Combining several schedules into one picture. | "get visual", "timeline html" |
| cpi-delivery-kit | **cpi-vendor-offer-comparison** | Vendor bids vs main BQ and 3-point parametric estimate; cost drivers, target price per line, CAR position. | Bid evaluation and negotiation prep. | "vendor offer comparison", "bandingkan penawaran vendor" |
| cpi-engineering-kit | **pid-to-kg-quick** | P&ID / PFD / schematic PDF → process knowledge graph (flow, instruments, loops), DuckDB, DEXPI; system check (engineering standard + field) and system description with sequence of operation and automatic contingency. | Digitising fire, hydrant, chiller or pump-room drawings; 'what is upstream of X'; writing a process description. | "P&ID ke knowledge graph", "buat system description dari PID", "deskripsi proses", "sequence of operation" |
| cpi-engineering-kit | **sld-to-kg** | MV/LV single-line diagram → electrical knowledge graph (sources, switchboards, breakers with normal state, RMU ring, transformers, CT/VT, relays, interlocks), energisation QA and system description with contingency. | Reading SLDs, 'what goes dead if breaker X opens', normally-open points, writing an electrical system description. | "baca SLD", "single line diagram", "buat system description dari SLD" |
| writing-kit | **technical-writing** | 14 locked document formats: GSU, WSU, SOW, MOP/SOP, narrative/decision memo, PRFAQ, one-pager/flash, MBR/QBR/LL, bulletin, field report, proposal/BAST. | Any formal document or re-creating one from a template. | "tulis GSU", "buat SOW", "buat MOP", "decision memo" |
| writing-kit | **email-writing** | 42 email case types from real mail: project ops, cross-team approvals, leadership/org announcements, responding, bigger-scope reports, launch announcements, OP1/OP2. | Any email or reply, from vendor follow-up to org-wide launch. | "draft email", "balas email", "launch announcement", "email OP2" |
| pmo-kit | **program-manager-pmo** | Runs PMO mechanisms: rhythm of business, team goals & Kingpin, scope of role & level guideline, safety & quality guidelines, office hours. | Designing forums, consolidating goals, writing standards, preparing for a bigger role. | "PMO", "Kingpin", "scope of role", "office hours" |
| presentation-kit | **blueprint-explainer** | Patent-sheet style animated explainers (ID/EN) → HTML/MP4/GIF. | Explaining how a system or process works, visually. | "buat blueprint", "explainer animasi" |
| presentation-kit | **video-explainer-router** | Picks Motion, Illustrated or 3D style for a ~1-minute explainer video, then runs it with media, voiceover and captions. | When you want an explainer video and the style is not chosen yet. | "buat video explainer", "video penjelasan" |
| presentation-kit | **explainer-video-html-tts** | Narrated 1080p explainer the HTML way: manuscript → local TTS (Kokoro) → seekable HTML scenes → MP4 (from eisbaw/mped-skills). | Longer narrated concept videos. | "buat explainer video", "video animasi konsep" |
| presentation-kit | **explainer-video-hyperframes** | ~60 s motion/illustrated explainer (16:9 or 9:16) with Kokoro narration, word captions, BGM/SFX, rendered in HyperFrames (from philipkang-io). | Short reels/shorts or architecture-flow explainers. | "motion explainer", "explainer 60 detik" |
| presentation-kit | **recordly-demo** 🆕 | Plan, record and polish a screen demo with Recordly (auto-zoom, cursor polish, styled frame, MP4/GIF); agent plans and checks, you record. | Quick demo of a prototype, skill or tool without slides. | "rekam demo recordly", "screen recording", "GIF demo" |
| presentation-kit | **recorded-demo-video** | Recorded demo with PresentationKit: plan → script → slides → record → final, own voice or AI voice. | Launch reviews, feature demos, narrated walkthroughs. | "buat recorded demo", "demo video" |
| career-stack | **work-contribution-drafting** 🆕 | Draft A to Z Work Contributions from your own evidence (email, meetings, Slack, Procore, Kingpin, CPI-Kiro), framed at your level, per 'What Good Looks Like' v2.0.0. | Before talent review / promotion; self-review. | "draft work contribution", "A to Z contribution" |
| career-stack | **development-tracker-update** | Development plan & progress tracker from evidence (email, meetings, Slack, Procore, MCM) + 1:1 summary for the manager. | Before 1:1 with Ade; weekly development progress. | "update development tracker", "siapkan 1:1" |
| prototype-kit | **design-voice-html-prototype** | Pick a design voice, build a single-file interactive HTML prototype (mobile-first + web). | New business/app ideas, iterations v2, v3 … | "buat prototipe html interaktif" |
| prototype-kit | **feature-map** | FEATURE_MAP.md that tells agents where each screen, function and state lives. | Before editing a large prototype or handing it to Kiro/Claude Code. | "buat feature map" |
| design-extractor-kit | **pptx-design-extractor** | Design system / DESIGN.md from PPTX/POTX templates; brand adherence checks. | Making slides match a template. | "extract design from template" |
| design-extractor-kit | **docx-design-extractor** | DOCX design extraction (scripts only, SKILL.md pending). | — | — |
| design-extractor-kit | **html-design-extractor** | HTML design extraction (scripts only, SKILL.md pending). | — | — |
| seller-central-kit | **seller-central-account-setup** | Amazon Seller Central account setup workflow. | Seller account onboarding. | "seller central setup" |
| seller-central-kit | **seller-central-listing-issues** | Diagnose and fix Seller Central listing issues. | Suppressed or broken listings. | "listing issues" |
| seller-central-kit | **seller-central-fba-inbound** | FBA inbound shipment management. | Planning FBA shipments. | "FBA inbound" |

## Examples (tested 2026-12-10)
| Folder | Input | Result |
|---|---|---|
| `cpi-engineering-kit/examples/cgk062_fh_test/` | CGK062-SD-M-1008 fire hydrant schematic | 55 nodes / 68 edges, DEXPI valid; system check 21 PASS / 5 WARN; system description |
| `cpi-engineering-kit/examples/cgk065_mv_sld_test/` | CGK065-TATA-RFA-SD-E-111-R1 MV SLD | MV-1A/1B + bus-tie, 6 RMUs, 6 × 750 kVA; loss of one PLN incomer → 3 transformers restored by closing ring NOP |
| `cpi-engineering-kit/docs/pid-to-kg-process.html` | — | Process diagram (PresentationKit layout) |

Engineering outputs are machine-extracted **drafts**: FRE/FE review before design, switching, LOTO, MOP or safety use.

## Third party (original licenses)
| Folder | Source | License |
|---|---|---|
| `third_party/pid-to-kg/` | ScottDuncanAI/PID-to-Knowledge-Graph | MIT (DEXPI files CC BY 4.0) |
| `third_party/mattpocock-skills/` | mattpocock/skills (wayfinder, setup-matt-pocock-skills) | see upstream |

Adapted ideas (no code copied): MrLesk/Backlog.md (task format, review checkpoints), cursor/plugins pstack (router + principles), synergycodes/ng-diagram-single-line-diagram (IEC 60617 vocabulary). Recordly (webadderallorg/Recordly, **AGPLv3**) is used as an external app only — not bundled. Video skills adapted from eisbaw/mped-skills and philipkang-io/explainer-video; blueprint from intincrab/blueprint (MIT) — check each upstream license before making this repo public.

## Related
`~/Downloads/pmstack` — public-safe PM principles, end-to-end workflow, Rhythm of Business, delivery assurance.

## Install a skill in Quick
Ask Quick: *"install skill from ~/Downloads/quick-plugins/<plugin>/skills/<skill>"*, or copy the folder into Quick's skills folder.

## Push
```
cd ~/Downloads/quick-plugins
git init && git branch -M main            # first time only
git remote add origin https://github.com/ngprobo/ai-skill.git   # or: git remote set-url origin …
git add .
git commit -m "ai-skill v0.4: 36 skills in 11 plugins + catalog"
git push -u origin main
```
