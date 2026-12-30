# Qido ☯

**Your coding journey, measured in Qi.**

> The path to immortality is long. So is the path to finishing that one project you started three months ago.

Qido is a lightweight coding activity tracker with a cultivation-inspired CLI experience. It watches changes in your project files, turns detected active coding time into Qi, and lets you progress through cultivation realms.

Instead of staring at another productivity dashboard, cultivate your Qi one line at a time.

**Status: Heavy development.** Core tracking, cultivation progression, Elder Encounters, and Qi Deviation are implemented, but the project is still actively evolving. Automated tests cover cultivation progression, local storage, CLI behavior, and tracker timing. Passing tests do not yet mean that all real-world tracking edge cases have been resolved.

## Cultivation Paths

Choose the path that suits your journey. Both paths use the same Qi thresholds; only the realm names are different.

### Cultivator Path

| Total Qi | Cultivation Realm |
|---:|---|
| 0–99 | Qi Refining |
| 100–499 | Foundation Establishment |
| 500–1,499 | Core Formation (Golden Core) |
| 1,500–4,999 | Nascent Soul |
| 5,000–9,999 | Soul Formation |
| 10,000–19,999 | Void Refinement |
| 20,000–39,999 | Body Integration |
| 40,000–79,999 | Mahayana |
| 80,000+ | Tribulation Transcendence |

### Martial Artist Path

Inspired by the martial progression found in Murim stories.

| Total Qi | Martial Realm |
|---:|---|
| 0–99 | Third-Rate |
| 100–499 | Second-Rate |
| 500–1,499 | First-Rate |
| 1,500–4,999 | Peak Realm |
| 5,000–9,999 | Supreme Peak (Transcendent) |
| 10,000–19,999 | Evolutionary Realm |
| 20,000–39,999 | Mystic Realm (Profound Realm) |
| 40,000–79,999 | Life and Death Realm |
| 80,000+ | Nature Realm |

## Installation

Qido is currently in development and has not yet been published on PyPI.

Installation through `pip` or `pipx` will be available in a future release.

For now, you can clone this repository and install Qido locally in editable mode.

```bash
git clone https://github.com/POKUNZ/Qido.git
cd Qido
python -m venv .venv
```

Activate the virtual environment:

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

Install Qido and its dependencies:

```bash
python -m pip install -e .
```

After installation, navigate to the project directory you want Qido to monitor:

```powershell
cd path\to\your\project
qido start
```

Qido will monitor the current working directory, so make sure you navigate to the correct project folder before starting a session.

On the first run, Qido will ask you to choose your cultivation path: **Cultivator** or **Martial Artist**. Your choice will be saved locally and reused in future sessions.

Qido monitors the current working directory. Press `Ctrl+C` to stop the session.

## CLI Commands

| Command | Description |
|---|---|
| `qido start` | Start tracking coding activity in the current directory. |
| `qido status` | Display your total Qi, cultivation path, current realm, and progress toward the next realm. |
| `qido path` | Change your cultivation path. Your accumulated Qi is preserved. |

## How It Works

- **File activity:** Qido watches the current project directory recursively. File creation, modification, deletion, moves, and write-close events count as activity. Opening or reading a file without changing it does not.
- **Qi accumulation:** Every 60 seconds of detected active time earns **1 Qi**.
- **Idle detection:** If no qualifying file activity is detected for approximately 2 minutes, the tracker stops counting active time. Counting resumes when another qualifying file event occurs.
- **Session timer:** The CLI displays detected active time for the current session, Qi earned in the session, and the countdown to the next Qi.
- **Persistent progress:** Qido saves progress locally as Qi is earned and when the session stops, so previously saved progress remains available between sessions.
- **Local-first:** Your progress is stored locally. No account or cloud service is required.

File-system events are activity signals, not a perfect measurement of keyboard time. Work that does not change files may not be counted, while changes made by AI coding agents can count as activity too. The sect has a sense of humor about this:

> The disciple has summoned a spirit beast to assist in cultivation. The sect shall not question its contribution.

## Development Notes

Qido is still under heavy development, and tracking accuracy has known limitations. At the moment, activity inside generated, dependency, virtual-environment, and version-control directories (such as `.git`, `node_modules`, `.venv`, `venv`, and `__pycache__`) may be counted as project activity. This can result in Qi being awarded for background file changes rather than direct coding work.

Ignoring these directories is a known improvement that has not yet been implemented. Until then, treat Qi totals as an approximation of detected file activity, not a precise measure of coding time.

## Elder Encounters

Cultivation can bring unexpected encounters. Whenever Qido awards 1 Qi, it has a **1-in-7 chance** to trigger an Elder Encounter.

- Each encounter displays a short ASCII animation of a disciple climbing a mountain.
- An elder then shares one randomly selected line from a collection of **60 unique messages**.
- Encounters are purely for atmosphere and do not award bonus Qi.

A little wisdom for the journey, without changing the measure of your progress.

## Qi Deviation

Cultivation requires balance. During a tracking session, Qido monitors how long you have been actively working without a sufficient break.

- **Trigger:** Qi Deviation activates after **3 hours of detected active time** without a qualifying break of at least **5 minutes**.
- **Effect:** Qi accumulation is paused. Your existing Qi and partial progress toward the next Qi are preserved.
- **Recovery:** A qualifying break is detected from a gap of at least **5 minutes between file activity events**. Qi accumulation resumes when file activity starts again, and the continuous-work timer resets.
- **Session-based:** The continuous-work timer starts fresh for each new Qido tracking session.

Qi Deviation uses the same file-activity signals as the main tracker, so it cannot reliably distinguish a real rest from a period in which you simply did not save or change files.

Take a proper break before continuing your journey. Even cultivators need to rest.

## Current Scope

Qido intentionally focuses on:

1. Monitoring file activity in the current project directory.
2. Calculating detected active time and accumulating Qi.
3. Saving progress locally in JSON.
4. Displaying total Qi and cultivation progress through the CLI.
5. Supporting two cultivation paths with distinct realm names.
6. Adding atmosphere through ASCII art and random Elder Encounters.
7. Encouraging breaks through Qi Deviation.

## Running Tests

Qido uses Python's built-in `unittest` framework for its automated tests. From the repository root, run:

```powershell
python -m unittest discover -s tests -v
```

The tests use simulated time for tracker behavior, so they do not require waiting for real minutes or hours.

## Future Ideas

Possible additions for later versions:

- Session and cultivation history.
- A compact desktop dashboard.
- Editor integrations.
- More cultivation flavor and visual feedback.

These are ideas for the future, not requirements for the current scope.

## Inspirations

Qido takes inspiration from cultivation and martial-arts fiction:

- **Return of the Crazy Demon** — chaotic humor and ridiculous cultivation moments.
- **Nano Machine** — martial progression and the Murim setting.
- **Myst, Might, Mayhem** — cultivation and martial hierarchy.
- **The Absolute Sword Sense** — martial world and progression themes.

Qido does not recreate their stories or characters. It only borrows the spirit of cultivation fiction and brings it into the coding journey.

## License

Qido is licensed under the [MIT License](LICENSE).

---

## Design Philosophy

- Keep it lightweight.
- Make progress easy to understand.
- Add some fun without getting in the way.
- Avoid accounts, unnecessary metrics, and complicated setup.

---

**Qido — One line at a time, one Qi at a time.**
