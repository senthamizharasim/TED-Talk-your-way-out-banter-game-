# Ted: Talk Your Way Out of Trouble

A turn-based comedic dialogue battler built with **Python** and **Pygame**, set in 1993 Framingham, Massachusetts. Play as Ted and talk your way out of escalating confrontations with **Matty Bennett**, **Blaire Bennett**, and **Principal Bernard** before their anger meter hits `100` or the response timer runs out.
<img width="481" height="277" alt="Screenshot 2026-12-10 194559" src="https://github.com/user-attachments/assets/609fed36-1a0f-44fa-8c98-f31f2da1368c" />


---

## Gameplay & Mechanics

Instead of traditional HP bars and physical attacks, combat revolves around **reading the room** and choosing the right comedic deflection under pressure:

* **Win & Lose Conditions:** Each opponent starts at a set anger threshold (`55`–`65`). Drop their anger to `0`—or survive every round of the conversation without reaching `100`—to talk your way out.
* **Timed Response Bar (`8.0s`):** Every turn gives you 8 seconds to pick a comeback once the opponent finishes speaking.
  * **Quick-Witted Bonus (`-5` Anger):** Picking a smart deflection in under 3 seconds (`> 5.0s` remaining) awards a speed bonus.
  * **Freeze-Up Penalty (`+20` Anger):** Letting the timer expire triggers a panicked silence and spikes the opponent's anger.
* **Dynamic Mood Multipliers:** Opponents shift between four mood states (`SUSPICIOUS`, `RANTING`, `DISTRACTED`, `SOFTENED`) based on your answers. Every choice carries a **Tactic Tag** (`DEADPAN`, `BLAME_JOHN`, `POP_CULTURE`, `SINCERE`) that multiplies its base anger impact depending on the speaker's current mood:
<img width="485" height="284" alt="Screenshot 2026-12-10 194613" src="https://github.com/user-attachments/assets/26518332-3915-4a5d-9b49-8837cf6b8ec4" />

| Speaker Mood | Tactic | Multiplier | Effect |
| :--- | :--- | :---: | :--- |
| `SUSPICIOUS` | `POP_CULTURE` | **1.5x** | Derails their train of thought |
| `SUSPICIOUS` | `BLAME_JOHN` | **1.25x** | Redirects initial skepticism |
| `RANTING` | `DEADPAN` | **1.5x** | Undercuts their lecture |
| `RANTING` | `SINCERE` | **2.0x** | **Backfires** — triggers massive anger spike |
| `DISTRACTED` | `BLAME_JOHN` | **2.0x** | Shifts blame completely while their guard is down |
| `DISTRACTED` | `POP_CULTURE` | **1.5x** | Keeps them off-topic |
| `SOFTENED` | `SINCERE` | **1.5x** | Seals the truce |

---

## Features

* **Data-Driven Branching Dialogue Engine:** All episodes live in standalone JSON files (`data/encounters/`), decoupling comedy writing and branching dialogue trees from core game logic.
* **Auto-Cropping Portrait System:** `PortraitBox` loads character reaction stills from `assets/portraits/`, automatically center-crops rectangular screenshots into `1:1` squares without stretching, and falls back to procedural expression faces if an image is missing.
* **1993 VHS Title Screen & Save Persistence:** Features a custom poster frame (`assets/ted_poster.png`) and tracks cleared episodes plus lowest-anger records locally in `data/save_data.json`.
* **Sitcom Juice & Procedural Audio:** Includes word-wrapped typewriter text reveal, screen shake on anger spikes, and synthesized retro sound effects (`engine/sound_fx.py`) with optional `.wav` overrides.

---
<img width="485" height="294" alt="Screenshot 2026-12-10 194642" src="https://github.com/user-attachments/assets/1efc5d61-6ed7-4cb4-9910-dbd816fd5f6f" />
<img width="487" height="275" alt="Screenshot 2026-12-10 194701" src="https://github.com/user-attachments/assets/7acf840f-0334-494c-ba5e-dde70e1480a5" />


## Controls

| Input | Action |
| :--- | :--- |
| `ENTER` / `SPACE` / Left-Click | Start game from Title Screen |
| `1`, `2`, `3` or Left-Click | Select episode or dialogue choice |
| `SPACE` or Click Dialogue Box | Skip typewriter animation / advance reaction |
| `R` or Left-Click | Replay encounter on Victory or Game Over screen |
| `ESC` | Return to Episode Select / Title Screen |

---

## Getting Started

### Prerequisites
* Python **3.11+**
* [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`

### Run with `uv`
```bash
git clone [https://github.com/](https://github.com/)<YOUR_USERNAME>/talk-your-way-out.git
cd talk-your-way-out
uv sync
uv run main.py
```

### Run with `pip`
```bash
git clone [https://github.com/](https://github.com/)<YOUR_USERNAME>/talk-your-way-out.git
cd talk-your-way-out
python -m venv .venv
source .venv/bin/activate      # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install pygame
python main.py
```

---

## Project Structure

```text
talk_your_way_out/
├── main.py                     # Master Pygame loop, state routing, and screen shake
├── constants.py                # Screen dimensions, color palette, FPS, and timers
├── engine/
│   ├── encounter.py            # JSON tree loader, mood matrix math, and win/loss checks
│   ├── save_manager.py         # Persistent JSON progress and best-score tracker
│   └── sound_fx.py             # In-memory retro waveform synthesizer + WAV loader
├── ui/
│   ├── choice_menu.py          # Hoverable/clickable response cards with tactic badges
│   ├── dialogue_box.py         # Pre-wrapped typewriter dialogue renderer
│   ├── meter_bar.py            # Dynamic color-shifting bar for Anger and Turn Timer
│   ├── portrait_box.py         # Auto-square-cropping character portrait frame
│   ├── select_menu.py          # Episode Select screen with difficulty & clear badges
│   └── title_screen.py         # 1993 poster start screen with procedural fallback
├── data/
│   └── encounters/
│       ├── matty_curfew.json
│       ├── blaire_coverup.json
│       └── principal_office.json
└── assets/
    ├── ted_poster.png          # Title screen poster image (.png/.jpg/.webp)
    ├── portraits/              # Character mood stills (<prefix>_<mood>.png)
    └── sfx/                    # Optional custom .wav overrides (blip, good, bad, win)
```

---

## Adding Custom Episodes & Portraits
<img width="498" height="298" alt="Screenshot 2026-12-10 194714" src="https://github.com/user-attachments/assets/bf0c56f3-ff63-4b62-8a0a-4e795a740e27" />


1. **Create a new JSON encounter** in `data/encounters/` following this node schema:
   ```json
   {
     "encounter_id": "custom_episode",
     "opponent_name": "Character Name",
     "portrait_prefix": "char",
     "starting_anger": 55,
     "max_anger": 100,
     "start_node": "node_1",
     "nodes": {
       "node_1": {
         "speaker_mood": "SUSPICIOUS",
         "line": "Dialogue line shown in the typewriter box.",
         "choices": [
           {
             "text": "Player comeback option",
             "tactic": "DEADPAN",
             "base_anger_delta": -15,
             "reaction": "Opponent's reply",
             "reaction_mood": "DISTRACTED",
             "next_node": null
           }
         ]
       }
     }
   }
   ```
2. **Add matching portraits** in `assets/portraits/` named `<prefix>_suspicious.png`, `<prefix>_ranting.png`, `<prefix>_distracted.png`, and `<prefix>_softened.png`.
3. **Register the episode** inside the `EPISODES` list in `ui/select_menu.py`.
