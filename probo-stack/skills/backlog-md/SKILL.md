---
name: backlog-md
display_name: "Backlog — Task Board Markdown dengan 3 Checkpoint Review (pola Backlog.md)"
description: "Kelola pekerjaan Probo (CPI, skill, prototipe, karier, konsultasi IP) sebagai task Markdown di ~/Downloads/CPI-Kiro/backlog: satu task = satu file .md dengan acceptance criteria, Definition of Done, dependensi, dan tiga checkpoint review (spec → plan → result) sebelum agent mengeksekusi. Board kanban board.md + board.html, decision log, filter 'ready'. Diadaptasi dari MrLesk/Backlog.md (MIT). Gunakan saat user bilang 'backlog', 'buat task', 'pecah jadi task', 'tambah ke backlog', 'board', 'kanban', 'apa yang ready dikerjakan', 'kerjakan CPI-3', 'rencanakan task X', 'tandai selesai', 'archive task', atau ketika pekerjaan besar perlu dipecah sebelum dieksekusi."
icon: "🗂️"
trigger: backlog
inputs:
  - name: request
    description: "Apa yang dikerjakan di backlog: ide untuk dipecah, task ID untuk dikerjakan, atau permintaan board/daftar"
    type: string
    required: true
tools: [run_python_on_device_with_write, run_python_on_device, open_in_session_tab, file_read]
depends-on: [3f8b98dd158b4b0994e93cbfaa8a468e, 2e3ae7463ca34db0b382b1588586e1bd]
---

## Overview
Pola Backlog.md: perhatian manusia adalah hambatan, jadi review dilakukan pada **spec** dan **plan** sebelum ada hasil, lalu pada **result**; satu task = satu sesi agent = satu deliverable kecil; task selesai tetap tersimpan sebagai catatan permanen. Diadaptasi untuk Quick dan pekerjaan non-kode: tidak perlu npm/git; semua file Markdown di `~/Downloads/CPI-Kiro/backlog/` (di samping tracker Work Documentation), dikelola oleh `scripts/backlog.py` (salinan kerja di `backlog/tools/backlog.py`).

Struktur:
```
CPI-Kiro/backlog/
├── tasks/<ID> - <slug>.md     ← YAML front matter + Description, Acceptance Criteria, Implementation Plan, Notes, Final Summary, Definition of Done
├── archive/                   ← task selesai/batal (read-only, ID tetap)
├── decisions/DEC-N - ….md     ← decision log (Context, Decision, Consequences)
├── docs/                      ← catatan pendukung
├── board.md · board.html      ← kanban (Draft · To Do · In Progress · Review · Done)
├── config.json                ← status, prefix ID per area, DoD default
└── tools/backlog.py
```
Prefix ID per area: CPI · IPC (ip-consulting) · PRO (prototypes) · CAR (career) · LRN (learning) · SKL (skills).
Field: id, title, status, area, project (= folder proyek CPI-Kiro), owner, priority, milestone, depends_on, due, labels, links, checkpoint (spec → plan → plan-review → execute → result → closed).

## Workflow

### Step 1: Muat alat
- **Mode**: `deterministic`
- **Tool**: `run_python_on_device_with_write`
- **Input**: —
- **Output**: fungsi `create, approve_spec, plan, approve_plan, move, note, check_ac, check_dod, to_review, done, archive, ls, board, decision`
- **Validate**: `init()` mengembalikan path backlog
```python
import os; exec(open(os.path.expanduser("~/Downloads/CPI-Kiro/backlog/tools/backlog.py")).read()); init()
```
- **On failure**: file tools belum ada → tulis `scripts/backlog.py` dari skill ini ke path tersebut

### Step 2: Checkpoint 1 — Spec (pecah ide jadi task)
- **Mode**: `agentic`
- **Input**: `{{request}}`
- **Output**: task berstatus Draft, masing-masing kecil (selesai dalam satu sesi), dengan description, acceptance criteria terukur, priority, project, dependensi, due
- **Validate**: tampilkan daftar task ke user; user menyetujui → `approve_spec(id)` (status To Do)
- **On failure**: ide ambigu → In Your Own Words dulu

### Step 3: Checkpoint 2 — Plan (sebelum eksekusi)
- **Mode**: `agentic`
- **Input**: satu task ID ("kerjakan CPI-1 saja")
- **Output**: `plan(id, [langkah…])` berdasarkan kondisi terkini (file, drawing, data); playbook/skill yang akan dipakai disebut di plan
- **Validate**: user menyetujui → `approve_plan(id)`; `move(id, "In Progress")` ditolak bila plan belum disetujui

### Step 4: Eksekusi satu task
- **Mode**: `agentic`
- **Input**: plan yang disetujui
- **Output**: deliverable via skill yang sesuai (probo-mode router); `note()` untuk temuan; `check_ac(id, n)` setiap kriteria terpenuhi
- **Validate**: satu task per sesi; jangan memperluas scope — scope baru = task baru

### Step 5: Checkpoint 3 — Result
- **Mode**: `agentic`
- **Input**: deliverable
- **Output**: `to_review(id, ringkasan)`; DoD dicek (`check_dod`): AC lengkap, verified vs sumber, tanpa aksi keluar tanpa approval, Work Documentation dijalankan
- **Validate**: user menyetujui → `done(id)` (ditolak bila ada AC terbuka); output kurang baik → kosongkan plan/notes, perbaiki AC, jalankan ulang di sesi baru

### Step 6: Board & housekeeping
- **Mode**: `deterministic`
- **Tool**: `run_python_on_device_with_write`, `open_in_session_tab`
- **Input**: —
- **Output**: `board()` → board.md + board.html; `ls(ready=True)` = To Do yang semua dependensinya Done; `archive(id)` untuk Done/batal; `decision(...)` untuk keputusan penting
- **Validate**: board di-regenerate setiap kali status berubah

## Output
Task file yang dapat direview, board kanban, decision log; selaras dengan tracker dan chat-log CPI-Kiro.

## Lessons Learned
### Do
- Task kecil dengan AC yang bisa dicentang (bukan "rapikan X").
- Hubungkan task ke `project` CPI-Kiro agar Work Documentation mencatat ke chat-log yang sama.
- Pakai `depends_on` untuk urutan; kerjakan yang `ready` dulu.
- Catat keputusan lintas-task di `decisions/`.
### Don't
- Jangan mengeksekusi sebelum plan disetujui (dijaga oleh `move`).
- Jangan menandai Done dengan AC terbuka (dijaga oleh `done`).
- Jangan edit field YAML manual — pakai fungsi agar format konsisten.
- Jangan menaruh data sensitif (password, harga vendor lain) di task.
### When to Ask the User
- Persetujuan spec, plan, dan result (tiga checkpoint).
- Prioritas dan due bila tidak disebut.
