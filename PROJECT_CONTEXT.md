# PROJECT CONTEXT — Remind Me Again (`Again.`)

**Repository:** `https://github.com/szqiel/remind-me-again.git`  
**Application ID:** `com.szqiel.again`  
**Platform:** Native Android (`minSdk 31` / Android 12+, 100% On-Device)  
**Document Purpose:** Canonical single source of truth for any human developer or AI agent working in this repository. Every specification in this document was explicitly chosen by the project owner.

---

## 0. Governance Rule for Humans & AI Agents (CRITICAL)

> **STRICT OWNER-DRIVEN DECISIONS:**  
> Every UI, UX, visual token, mascot detail, interaction gesture, copy direction, data rule, and system architecture choice in this project **must come from the project owner's explicit decision**.  
> - **Never silently invent, alter, or assume** features, layouts, thresholds, colors, fonts, gestures, or technical behaviors not specified here.  
> - Whenever a new detail, edge case, or screen layout needs a design or technical decision, **stop and present clear options to the owner**, wait for their selection, and update this document so `PROJECT_CONTEXT.md` always stays accurate.

---

## 1. Origin, Problem & Core Vision

### The Problem
1. **Zero Urgency Until Too Late:** Standard to-do apps and passive phone notifications get swiped away effortlessly out of muscle memory. College assignments feel distant until last-minute panic hits hours before the deadline.
2. **UNDIP Kulon2 Auto-Logout Friction:** Universitas Diponegoro's Moodle LMS (`https://kulon2.undip.ac.id/`) sits behind centralized institutional SSO with short web session timeouts. Having to repeatedly log back in just to check due dates creates enough friction that assignments slip out of mind.
3. **Scattered Assignment Channels:** Alongside formal Kulon2 tasks, lecturers and assistants drop assignments informally across WhatsApp groups, Google Classroom, and Microsoft Teams.
4. **Phone-First Daily Habit:** Because the owner is constantly on their Android phone, the solution must live directly on the phone—staring back from the Home Screen and actively invading open apps when deadlines close in.

### The Vision
A **hyper-minimalist, Apple × OKC Media (`okc.media`) Android deadline instrument** paired with **PSHT / The Dawgs**—an 8-member crew of **real-time 3D knitted-balaclava × glass-visor mascots** running daily rolling shifts, invading your screen over *any* open app, escalating in crowd size and snooze friction as time runs out, and syncing Kulon2 deadlines forever without ever logging out.

---

## 2. Identity & Naming

* **Full Project Name:** `Remind Me Again`
* **Android Launcher Display Name:** `Again.` *(short single word with period so Android home screens never truncate it)*
* **Android Package ID (`applicationId`):** `com.szqiel.again`
* **Mascot Crew Collective Name:**
  * **Indonesian:** `PSHT` (*Pasukan Skena Hantam Tugas*)
  * **English:** `Dawgs`
* **The 8-Mascot Roster (`01` – `08`):**

| ID | Name | 3D Hood & Spike Geometry | Visor LED Expression |
| :--- | :--- | :--- | :--- |
| `01` | **Ucup** | Off-white ribbed knit, curved floppy droopy ram-ears | Calm vertical white pill eyes |
| `02` | **Bambang** | Grass-green ribbed knit, red single-file centerline dino crest spikes | Curious wide oval white eyes |
| `03` | **Jaka** | Red/black/teal color-block knit, upright black & teal twin horns, white visor ring | Unimpressed flat squint (`-_-`) |
| `04` | **Cici** | Dusty mauve-pink ribbed knit, white top horns + slate-grey side fin-spikes | Happy curved arc eyes (`^ ^`) |
| `05` | **Lala** | Pastel baby-pink ribbed knit, 5 radial pure-white star cones | Wide vertical white pill eyes |
| `06` | **Dodo** | Mustard-gold ribbed knit, dark slate-green visor rim & green-tipped stubby crown spikes | Intense wide circular white eyes |
| `07` | **Raka** | Midnight-navy ribbed knit, single-file centerline lime-green punk mohawk crest | Sharp angled mischievous white eyes |
| `08` | **Banaspati** | Obsidian charcoal ribbed knit, chaotic **uneven-length** Signal-Red (`#FF3B30`) shock spikes | Frantic white + crimson-halo eyes |

---

## 3. Data Sources, Kulon2 Sync & Task Lifecycle

* **Zero-Logout Kulon2 Bypass (Moodle `.ics` Feed):**
  * Uses Kulon2's built-in Moodle Calendar Export URL (`Calendar → Export calendar → Get calendar URL`), which embeds a persistent `userid` and `authtoken` requiring **zero web session cookies or SSO re-logins**.
* **Sync Cadence:**
  * **Background:** Every **`1 hour`** via `WorkManager`.
  * **Foreground / Manual:** Auto-refreshes whenever `Again.` is opened, plus instant manual **`Sync`** triggers inside the app and on the Home Screen Widget.
* **Smart Moodle Event Filter + Safety Hatch:**
  * *Auto-Tracked:* Assignment due dates (`is due`), Quiz closing deadlines (`closes`), and actionable submission events (extracting course names/codes from `CATEGORIES` / `SUMMARY`).
  * *Filtered Noise:* Attendance entries (`Attendance`) and redundant `"opens"` events.
  * *Filtered Events Drawer:* Tucked-away drawer inside the app allowing 1-tap promotion of any filtered calendar event into an active deadline so unusual lecturer entries can never get lost.
* **Lecturer Deadline Extensions:**
  * Keyed by stable Moodle `UID`. If a lecturer updates/extends a due date on Kulon2, `Again.` automatically updates the deadline; tasks already marked `Done` stay `Done` unless manually reopened.
* **Manual Tasks (WhatsApp / GClassroom / Teams):**
  * Unified into the exact same database, widget, and urgency engine alongside Kulon2 tasks.
* **Semester Archive & JSON Backup:**
  * Tasks marked `Done` or `Missed` move into a tucked-away **Completed / Missed Archive** preserving full semester history (with `Undo` / `Reopen` anytime until manually cleared between semesters).
  * Includes **1-tap JSON Backup Export / Import** in Settings so manual tasks, settings, and semester history survive APK reinstalls or device switches.

---

## 4. Urgency Engine, Quiet Hours & Overdue Rules

### 4.1 Escalation Matrix

| Tier | Time Remaining | Ambush Cadence | Max Snooze | PSHT / Dawgs Active | Quiet Hours (`00:00–07:00`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Safe** | `> 72h` | Hidden (`0` pop-ups) | — | `0` | Respected |
| **Chill** | `24h – 72h` | Phone unlock + max every `4h` | `3h` | `1` (Daily Shift Dawg) | Respected |
| **Warning** | `12h – 24h` | Phone unlock + every `2h` | `1h` | `1` (Daily Shift Dawg) | Respected |
| **Danger** | `6h – 12h` | Phone unlock + every `60m` | `30m` | `2` (`1` Main + `1` Peeker) | Respected |
| **PANIC** | `1h – 6h` | Phone unlock + every `20m` | `15m` | `4` (`1` Main + `2` Peekers + `1` Mosh Jumper) | **BYPASSED** |
| **PSHT RAID** | `< 1h` | Phone unlock + every `20m` | `15m` | **ALL `8` DAWGS** (`1` Main + `3` Peekers + `4` 3D Mosh/Crowd-Surf) | **BYPASSED** |

### 4.2 Overdue, Sleep & Pileup Rules
* **Post-Deadline Grace Check-In (`0h` to `+6h` overdue):**
  * Displays *"Udah submit apa pasrah dawg?"* with explicit **`Submitted`** and **`Missed`** buttons visible immediately.
  * Once answered—or automatically after `+6h` post-deadline—ambushes stop for that item (moving it to Overdue/Missed) so it never blocks the next upcoming assignment.
* **Smart Quiet Hours:**
  * User-editable in Settings, defaulting to **`00:00 – 07:00`**.
  * **Automatic `< 6h` Override:** Whenever any unfinished deadline drops below `6h`, Quiet Hours are bypassed completely.
* **Screen-Off Handling:**
  * If an ambush fires while the screen is locked/off, `Again.` sends a high-priority lock-screen notification + haptic pattern instead of drawing an invisible overlay, queuing the visual ambush for the next phone unlock (`ACTION_USER_PRESENT`).
* **Multi-Deadline Pileups (UTS / UAS Week):**
  * Spotlights the **#1 closest unfinished deadline** in the speech card while displaying a compact **`+N more urgent`** indicator that can be tapped to peek/cycle through other active `< 72h` tasks.

---

## 5. Floating Overlay Mechanics, Gestures & 3D Staging

### 5.1 Screen Placement & 3D Depth Composition
* **Primary Anchor:** **Side-Edge Peek + Floating Frosted Capsule**. Today's Daily-Shift Dawg slides out from the screen edge (rotating in 3D from `3/4 Side` peek to `0° Front` eye contact) alongside the frosted speech capsule; vertically draggable along the screen edge.
* **3D Perspective Crowd Staging (`1 → 2 → 4 → 8`):**
  * `> 12h` (`1` Dawg): `1` Main Daily-Shift Dawg in the foreground plane.
  * `6h – 12h` (`2` Dawgs): `1` Main Dawg + `1` random Bezel Peeker peering in from a screen edge.
  * `1h – 6h` (`4` Dawgs): `1` Main Dawg + `2` random Bezel Peekers + `1` random Dawg jumping in the 3D background mosh arena.
  * `< 1h` PSHT Raid (`8` Dawgs): `1` Main Dawg + `3` Bezel Peekers + `4` Dawgs in a chaotic **receding 3D perspective crowd-surf & mosh pit** behind/above the main Dawg, forming a diagonal visual leading line pointing straight into the deadline card.

### 5.2 Zero-Button-Clutter Gesture System
To keep the overlay hyper-minimal, **action buttons are hidden by default** during all active countdowns:
* **Reveal `Done Submitting` / `Open Kulon2`:**
  * **Press-and-hold the Main Dawg for `6.0 seconds`** at any active tier to reveal `Done Submitting` and `Open Kulon2`.
  * *(Exception: During the `0h` to `+6h` post-deadline check-in, `Submitted` and `Missed` buttons are shown immediately without holding).*
* **Snooze Gesture Escalation (Zero Collision with 6s Dawg Hold):**
  * **`> 12h` (`Chill` & `Warning`):** **1-tap** on the Main Dawg snoozes immediately.
  * **`6h – 12h` (`Danger`):** **5.0-second press-and-hold on the Speech Card** (progressive surface fill across the card; releasing early resets to `0%`).
  * **`< 6h` (`PANIC` & `PSHT RAID`):** **8.0-second press-and-hold on the Speech Card fill-bar** (*"Hold: Gue milih nunda tugas"* / *"I choose to procrastinate"*; releasing early snaps back to `0%`).

---

## 6. Mascot Art Direction, Rolling Shift & Real-Time 3D Pipeline

* **Art Direction (Concept A — 3D Tactile Knit × Grok Bot Glass Visor):**
  * Pure floating spherical 3D orbs (**strictly NO keychains, metal rings, chains, arms, legs, bodies, human skin, or mouths**).
  * Inspired by **Dongker / Balada Gehel** horned/spiked knitted balaclava silhouettes (used as creative reference, never a 1:1 copy) wrapped around **Grok Bot's** sleek glossy curved pitch-black glass visor with **glowing LED eyes only**.
  * Visual references in repo:
    * Master Turnaround Sheet (`Front 0°` + `3/4 Side`): `assets/mascot/concepts/full_mascot_reference_sheet.jpg`
    * Individual Row Sheets: `assets/mascot/concepts/sheet_1_refs_1_2.jpg` – `sheet_4_ref_7_hero.jpg`
    * Original Crochet Inspiration Refs: `assets/mascot/1.webp` – `assets/mascot/7.webp`
* **Daily Rolling Shift + Randomized Crowd:**
  * **Rolling Daily Shift (`epochDay % 8`):** Cycles through `01 Ucup` → `08 Banaspati` day-by-day. Because `8` and `7` are coprime, weekday assignments shift naturally every week.
  * **Randomized Backup:** Extra crowd Dawgs in `Danger` (`+1`) and `PANIC` (`+3`) are drawn randomly from the remaining off-shift Dawgs; `PSHT RAID` (`< 1h`) summons the entire 8-Dawg crew.
* **Voice & Copywriting:**
  * Chaotic bestie / roaster mixing **casual English + Indonesian college slang**.
* **Hybrid Real-Time 3D `.glb` Engine (`SceneView / Google Filament`):**
  * Rendered in real-time 3D using **SceneView / Google Filament** (`PerspectiveCamera` with transparent skybox for overlays and in-app headers).
  * **Asset Pipeline (`assets/mascot/models/01_ucup.glb` … `08_banaspati.glb`):**
    1. **Real-yarn knit, baked for phone (`scripts/dawgs/`, Blender 5.3 headless):**
       * Every Dawg is knitted stitch by stitch from twisted-yarn geometry plus wool fuzz, with proportions, horns and spikes solved from the front and 3/4 views of the reference sheets. This full-quality model is the visual master.
       * The phone `.glb` is a light displaced mesh carrying the baked yarn, individual fibres, crease shading and soft overhead shadow, plus fuzz cards on the outline. One plain wool material: **no specular, sheen or occlusion extensions** (they doubled GPU cost and greyed the wool).
       * Lighting comes from one shared light set for all Dawgs: `studio_ibl.ktx` (visor window reflections) + `studio_light.json` (soft wool light). **No real-time light or shadow map is needed.**
       * The visor is an opaque glossy black dome with the LED eyes sitting just proud of it. `eye_gaze` is **rotated** to look around; `eye_*` / `eye_halo_*` are scaled in Y to blink. Full node contract: `assets/mascot/models/README.md`.
    2. Fully modular so any `.glb` slot can be overwritten anytime with custom sculpted meshes from Blender, Meshy, Tripo3D, or Rodin.
    3. *(Home Widget Note: Since Android `AppWidget` `RemoteViews` do not allow live Vulkan/OpenGL surfaces, the Home Screen Widget displays crisp rendered PNG/WebP snapshots of Today's Shift Dawg matching the 3D models).*

---

## 7. Main App Information Architecture & UX

* **Single-Canvas Editorial Screen + Bottom Sheets:**
  * **Zero bottom tab bar.** One clean vertical canvas containing:
    1. **Top Header & Today's Shift Dawg** — tapping Today's Shift Dawg opens the **PSHT Roster & Live Ambush Tester Sheet** (inspect all 8 3D Dawgs, see the rolling shift schedule, and test-fire any overlay tier including the 8-Dawg PSHT Raid without adding extra clutter buttons to the main screen).
    2. **#1 Hero Urgent Countdown** spotlight.
    3. **Upcoming Deadlines List** in hairline-separated rows (`Course` + `Title` + `Tabular Countdown`).
    4. Minimal corner triggers opening crisp bottom sheets for **`+ Add Task`**, **`Archive / Filtered Events`**, and **`Settings`**.
* **Task Row Interactions:**
  * **Tap Row:** Opens a minimal **Task Detail Sheet** (full Moodle description/notes, `Open Kulon2`, `Mark Done`, and Edit/Delete for manual tasks).
  * **Swipe-Right Row:** Quick-completes (`Mark Done`) with an instant `Undo` toast.
* **`+ Add Manual Task` Sheet (Smart 4-Field):**
  1. `Title` (required)
  2. `Course / Tag` (with **1-tap quick chips** auto-extracted from synced Kulon2 courses, plus custom input)
  3. `Due Date & Time` (required)
  4. `Link / Notes` (optional)
* **First-Launch Onboarding (Minimal 2-Step):**
  * **Step 1:** Guided 1-tap switches for *Display over other apps*, *Notifications*, and *Exact Alarms / Unrestricted Battery*.
  * **Step 2:** Paste Kulon2 `.ics` Calendar URL (with a collapsible *"How to get your Kulon2 URL"* guide + *"Skip for now / Manual tasks only"*).

---

## 8. Visual Design System Tokens (Apple × OKC Media)

* **Design Philosophy:** *Evolved Simplicity* (**Apple** precision × **OKC Media `okc.media`** editorial minimalism). Zero decorative noise so time and the 3D Dawgs command 100% of visual focus.
* **Theme Mode:**
  * **Dark-First Default** (OLED Obsidian matching the Dawgs' dark visors) + **Crisp Light Mode** (*"Warm Paper"*), with a `System Auto / Dark / Light` selector in Settings.
* **Strict Single-Accent Monochrome Palette:**
  * **Everything `> 6h`:** **100% pure monochrome** (deep obsidian/black, crisp off-white, and cool neutral greys).
  * **Surgical Urgency Accent:** **Signal Red (`#FF3B30`)** is the **sole non-monochrome accent color in the entire app** and appears **strictly inside `< 6h`** (`PANIC` & `PSHT RAID`).
* **Typography:**
  * **100% Pure Geometric Sans-Serif** across the entire product (Apple SF–style geometric grotesque for display titles, UI labels, body copy, and `tnum` tabular-numeral countdowns).
  * **Strictly zero monospace or serif fonts.**
* **Surface & Container Rules:**
  * **In-App:** **Hairline Grid** — zero bulky drop-shadow box cards; structured purely through generous negative space and crisp `1dp` hairline rules.
  * **Floating Overlay:** **Frosted Translucent Capsule** using Android 12+ hardware background blur + subtle `1dp` specular border.

---

## 9. Home Screen Widget Exact Spec

* **Launcher Grid Optimization (`5×6` Home Screen):**
  * Supports picking and resizing across **`2×2`**, **`3×2`**, **`4×2`**, and full-width **`5×2`**:
    * **`2×2`:** Square Hero card (`#1` closest task + Today's Shift Dawg + adaptive timer + Sync).
    * **`3×2`:** Hero `#1` + Next `1` upcoming task.
    * **`4×2` & `5×2`:** Wide Hero `#1` + Next `2` upcoming tasks cleanly balanced across the row.
* **Adaptive Countdown Precision:**
  * Shows calm relative units (`"2d 14h"`, `"08h 30m"`) when `> 6h` remains.
  * Switches to a **live ticking countdown + Signal Red (`#FF3B30`) accent** when `< 6h` remains.
* **Ultra-Minimal Read + Sync Interaction:**
  * **No `Done` button on the widget** (eliminates clutter and accidental pocket/swipe completions).
  * Provides a subtle **`Sync`** tap icon; tapping anywhere on the widget card opens `Again.`.

---

## 10. System Architecture & Local Build Stack

* **Target SDKs:** `minSdk = 31` (Android 12+, unlocking native `WindowManager` hardware frosted blur & modern rounded widget APIs), `compileSdk = 34` / `35`.
* **Core Android Stack (100% On-Device, Zero Backend):**
  * **UI & Theme:** Kotlin + Jetpack Compose (custom monochrome design system)
  * **3D Engine:** SceneView / Google Filament (`.glb` PBR rendering with transparent skybox)
  * **Home Widget:** Jetpack Glance (`AppWidget` + native `<Chronometer countDown="true">` for `<6h` live ticking)
  * **Database & Settings:** Room SQLite (`tasks` keyed by `uid`) + Jetpack DataStore Preferences + kotlinx.serialization JSON Backup Export/Import
  * **Networking & Parsing:** OkHttp + custom RFC 5545 Moodle `.ics` parser
  * **Background & System Hooks:** `WorkManager` (`1h` sync), `AlarmManager` (exact ambush milestones), `BroadcastReceiver` (`ACTION_USER_PRESENT` phone unlock & `BOOT_COMPLETED`), `ForegroundService` + `WindowManager` (`TYPE_APPLICATION_OVERLAY` interactive Compose + Filament host)
* **Local Build Toolchain:**
  * Built directly on Windows using installed **JDK 17** (`Eclipse Adoptium 17`) + standalone **Android Command-Line SDK** (`cmdline-tools`, `platforms;android-34`, `build-tools;34.0.0`).
