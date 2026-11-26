# Product Requirements Document (PRD) — Remind Me Again

**Repository:** `https://github.com/szqiel/remind-me-again.git`  
**Platform:** Native Android (100% On-Device)  
**Status:** Draft v1.0 (Pre-Implementation)

---

## 1. Problem Statement

1. **Zero Sense of Urgency:** Passive to-do apps and standard calendar notifications are effortlessly swiped away in half a second. Deadlines feel distant and harmless until panic finally hits hours before `23:59`.
2. **UNDIP Kulon2 Auto-Logout Friction:** Universitas Diponegoro's Moodle LMS (`https://kulon2.undip.ac.id/`) sits behind centralized SSO with aggressive session timeouts. Checking upcoming assignments manually requires repeatedly re-authenticating, creating enough friction that assignments go forgotten.
3. **Fragmented College Deadlines:** While most formal assignments live on Kulon2, lecturers also drop tasks informally via WhatsApp groups, Google Classroom, or Microsoft Teams.

---

## 2. Product Vision & Goals

Build a **hyper-minimalist, impossible-to-ignore Android deadline companion** that syncs Kulon2 assignments automatically without ever logging out, tracks manual college tasks alongside them, puts a stark live countdown on the Android Home Screen, and **ambushes you directly over other apps** with your custom animated mascot whenever procrastination sets in.

### Goals
* **Zero-Login Continuous Sync:** Poll Kulon2 deadlines indefinitely without SSO session drops using Moodle's secret `.ics` Calendar Export token URL.
* **Manufactured Urgency:** Escalate frequency, tone, and dismissal friction as deadlines approach so muscle-memory swiping stops working.
* **Calm UI, Chaotic Mascot:** Pair an ultra-clean, Apple / OKC Media–inspired typographic interface with an expressive, roasting mascot that commands attention precisely because the surrounding UI has zero clutter.
* **100% On-Device & Offline-Resilient:** Zero backend servers to host or pay for; your Kulon2 token never leaves your phone, and cached countdowns work even offline.

### Non-Goals (v1)
* Full Moodle LMS replacement (file uploads/quiz taking still open directly in Kulon2 via deep link).
* Cloud account registration or multi-device backend sync.
* iOS support (relies on Android's native `SYSTEM_ALERT_WINDOW` screen overlay capability).

---

## 3. Core User Flows

1. **2-Minute Setup:**
   * Copy the permanent `.ics` Calendar URL once from Kulon2 (`Calendar → Export calendar → All events → Get calendar URL`) and paste it into the app.
   * Grant 3 guided Android permissions: *Display over other apps*, *Notifications*, and *Exact Alarms / Unrestricted Battery*.
2. **Passive Awareness (Home Screen):**
   * Every phone unlock reveals the **Hero + Next Up Home Widget**, showing the #1 closest deadline in stark tabular typography alongside the mascot's current mood.
3. **Active Ambush (Screen Overlay):**
   * Inside 72 hours of an unfinished deadline, unlocking the phone (or hitting escalating time intervals) spawns the animated mascot right over whatever app is open (TikTok, Instagram, games, browser) with a chaotic English + Indonesian speech bubble.
4. **Anti-Procrastination Friction:**
   * Early on (`>12h`), snoozing takes 1 tap. Inside `12h`, snoozing requires **pressing and holding `"I choose to procrastinate"` for 5 full seconds** while watching a progress bar fill—or tapping `Mark Done` / `Open Kulon2`.
5. **Completion Payoff:**
   * Marking a task `Done` triggers a brief mascot celebration animation, persists completion against the Moodle event `UID` (so future syncs never undo it), and immediately promotes the next upcoming deadline.

---

## 4. Functional Requirements

### FR-1: Kulon2 `.ics` Sync & Smart Event Filtering
* **Background Polling:** Syncs the `.ics` feed automatically every 30 minutes via `WorkManager`, plus instant manual `Sync` from both the app and Home Screen Widget.
* **RFC 5545 Parser:** Handles folded lines, `UID`, `SUMMARY`, `DESCRIPTION`, `CATEGORIES` (course name/code), `URL`, and UTC/local `DTSTART`/`DTEND` timestamps.
* **Smart Moodle Classifier:**
  * *Auto-Included:* Assignment deadlines (`is due`), Quiz closing deadlines (`closes`), and submission events.
  * *Auto-Filtered Noise:* Attendance entries (`Attendance`) and redundant `"opens"` events when a closing event exists.
  * *Safety Hatch:* Filtered events remain viewable and promotable inside a secondary *"Ignored Calendar Events"* view so unusual lecturer entries are never lost.

### FR-2: Unified Manual Tasks
* Minimalist bottom sheet to create non-Kulon2 deadlines (WhatsApp, Google Classroom, Teams, lab reports) with:
  * **Title** (required)
  * **Course / Tag** (optional)
  * **Due Date & Time** (required)
  * **External URL / Notes** (optional)
* Manual tasks participate identically in the Urgency Engine, Home Screen Widget, and Mascot Overlay.

### FR-3: Escalating Urgency & Ambush Engine

| Tier | Time Remaining | Overlay Trigger Cadence | Snooze Friction | Max Snooze | Quiet Hours (`00:00–07:00`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Safe** | `> 72h` | Hidden (0 pop-ups) | — | — | Respected |
| **Heads-Up** | `24h – 72h` | Phone unlock (throttled to `4h`) | 1-Tap Snooze | `3h` | Respected |
| **Warning** | `12h – 24h` | Phone unlock + every `2h` | 1-Tap Snooze | `1h` | Respected |
| **Danger** | `6h – 12h` | Phone unlock + every `60m` | **5s Hold** (*"I choose to procrastinate"*) | `30m` | Respected |
| **PANIC** | `< 6h` (and recent overdue) | Phone unlock + every `20m` | **5s Hold** (*"I choose to procrastinate"*) | `15m` | **Bypassed** |

### FR-4: Floating Mascot Screen Overlay (`SYSTEM_ALERT_WINDOW`)
* ** Rendering:** Hosted via Android `WindowManager` (`TYPE_APPLICATION_OVERLAY`) using Jetpack Compose without hijacking text focus when unnecessary; vertically draggable along screen edges.
* **Mascot Asset Support:**
  * Supports custom mascot sprites/GIFs/WebP/PNG mapped across 4 mood slots: `chill` (Heads-Up), `judging` (Warning), `panic` (Danger/Panic), and `celebrate` (Done).
  * Enhances static or animated sprites with procedural Compose motion (edge slide-in, idle float, side-eye tilt, high-frequency panic jitter + subtle crimson pulse, celebration bounce).
  * Includes an in-app **Custom Mascot Picker** to swap mood images directly on the device at any time.
* **Voice & Copywriting (Chaotic Bestie — English + Indo Slang):**
  * Dynamic templates injecting `{course}`, `{title}`, and `{timeLeft}`:
    * *Heads-Up:* `"Yo dawg, {title} masih {timeLeft} sih. Cicil dikit kek biar besok gak nangis."`
    * *Warning:* `"Bro masih santai aja?? {title} sisa {timeLeft} lho. Buka Kulon gih."`
    * *Danger:* `"SERIUS MASIH SCROLLING?! {title} tinggal {timeLeft} dawg, jangan sampe mepet 23:59!"`
    * *PANIC:* `"WOI DARURAT 🔥 {title} TINGGAL {timeLeft} LAGI!! KERJAIN SEKARANG DAWG 😭"`
* **Overlay Controls:**
  * `Done` — marks task completed, triggers celebration animation, updates widget.
  * `Open` — deep-links to the Kulon2 assignment URL (or `https://kulon2.undip.ac.id/`).
  * `Snooze` / `Hold 5s: I choose to procrastinate` — tactile hold button with live fill bar and haptic ticks; releasing early resets progress.

### FR-5: Home Screen Widget (`Hero + Next Up`)
* Built with **Jetpack Glance**, supporting responsive resizing on the Android launcher:
  * **Hero Focus:** #1 closest unfinished assignment, course code label, large tabular countdown (`04h 18m`), mascot mood thumbnail, and 1-tap `Done` + `Sync` triggers.
  * **Next Up Queue:** Compact hairline-separated rows for the next 1–2 upcoming deadlines underneath.
  * **All-Clear State:** Clean minimal empty state when zero deadlines exist within the upcoming window.

### FR-6: Screen-Off Alerts & Smart Quiet Hours
* **Screen-Off Handling:** If an ambush timer fires while the display is off/locked, the app posts a high-priority lock-screen notification + vibration pattern instead of drawing an unseen overlay, queuing the visual mascot ambush for the very next unlock (`ACTION_USER_PRESENT`).
* **Smart Quiet Hours:** Configurable sleep window (default `00:00–07:00`) suppresses notifications and overlays **unless** an unfinished task has `< 6h` left, in which case Quiet Hours are overridden automatically.

### FR-7: Mascot Playground / Preview Mode
* Dedicated in-app test bar allowing 1-tap live triggers of *Heads-Up*, *Warning*, *Panic (5s Shame Hold)*, and *Celebration* overlays so mascot animations and permissions can be verified immediately regardless of current Kulon2 deadlines.

---

## 5. Design Direction & Visual Language

**Philosophy:** *Evolved Simplicity (Apple × OKC Media × Swiss Editorial Typography)* — zero decorative clutter so time and your mascot carry 100% of the visual weight.

### Core Aesthetic Principles
1. **Content & Typography as UI:** No heavy drop shadows, bloated gradients, or nested rounded boxes. Hierarchy is built with generous negative space, crisp `1dp` hairline dividers, and extreme typographic scale contrast.
2. **Tabular Monospace Time:** Countdowns (`05:42:19`) use tabular figures (`tnum`) so digits never jitter horizontally as seconds tick down, treated like a precision Braun/Apple instrument.
3. **Strict Monochromatic Base + Surgical Color:**
   * **Dark Mode (Default):** True Obsidian `#0A0A0A` surface, `#141414` elevated sheet, `#F5F5F7` primary ink, `#86868B` secondary metadata, `#222224` `1dp` hairlines.
   * **Light Mode:** Warm Paper `#FAFAFA` surface, `#FFFFFF` sheet, `#111111` primary ink, `#6E6E73` secondary metadata, `#E5E5EA` hairlines.
   * **Functional Urgency Accent Only:** Color appears *exclusively* to communicate urgency—Amber `#F59E0B` (`6h–24h`) and Swiss Signal Red `#FF3B30` (`<6h`). Everything else stays monochrome.
4. **Frosted Minimalist Overlay Bubble:** When the mascot invades another app, its speech card uses an Apple-style translucent dark/light surface with a subtle `1dp` specular border, clean sans-serif body copy, and a flat high-contrast fill bar for the 5-second shame hold.

---

## 6. Mascot Asset Drop-In Specification

Place mascot files inside `assets/mascot/` (or `app/src/main/assets/mascot/` once scaffolded):
* **Supported Formats:** Transparent `PNG`, `WebP`, or animated `GIF` / `WebP`.
* **Recommended Slots (Flexible):**
  * `mascot_chill.(png|webp|gif)` — Casual / calm reminder (`24h–72h`)
  * `mascot_judging.(png|webp|gif)` — Side-eye / unimpressed (`12h–24h`)
  * `mascot_panic.(png|webp|gif)` — Sweating / chaotic / on fire (`<12h` & `<6h`)
  * `mascot_celebrate.(png|webp|gif)` — Happy / victory (`Done` state)
* *Single-Image Fallback:* If only 1 mascot image is provided, procedural animations (float, tilt, panic shake, crimson pulse, bounce) automatically differentiate all 4 moods.

---

## 7. Technical Architecture Summary

* **Language & UI:** Kotlin, Jetpack Compose (Material 3 customized to monochrome editorial tokens), Jetpack Glance (AppWidget).
* **Persistence:** Room SQLite (`tasks` table keyed by `uid`) + Jetpack DataStore Preferences (`.ics` URL, quiet hours, sync status, custom mascot URIs).
* **Background & System Integration:**
  * `WorkManager` (`KulonSyncWorker` periodic sync)
  * `AlarmManager` (`AmbushAlarmReceiver` exact milestone triggers)
  * `BroadcastReceiver` (`ACTION_USER_PRESENT` phone unlock & `BOOT_COMPLETED` reschedule)
  * `Service` (`MascotOverlayService` foreground overlay host via `WindowManager`)
* **Build Toolchain:** JDK 17 + standalone Android Command-Line SDK (`compileSdk 34`, `minSdk 26`).
