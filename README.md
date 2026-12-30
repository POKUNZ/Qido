# Qido ☯

**Your coding journey, measured in Qi.**

> The path to immortality is long. So is the path to finishing that one project you started three months ago.

Qido is a tiny coding activity tracker disguised as a cultivation journey. It watches changes in your project files, turns active coding time into Qi, and lets you progress through cultivation realms.

Instead of staring at another productivity dashboard, cultivate your Qi one line at a time.

**Status: early development. The first CLI commands are implemented; testing is in progress.**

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

## Getting Started

Install Qido from the repository in your Python environment, then start cultivating in the directory you want to track:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
qido start
```

On the first run, Qido will ask you to choose your cultivation path: **Cultivator** or **Martial Artist**. Your choice will be saved locally and reused in future sessions.

Qido monitors the current working directory. Press `Ctrl+C` to stop the session.

Check your cultivation progress at any time:

```bash
qido status
```

## How It Works

- **File activity:** Qido watches project files for changes to detect coding activity.
- **Qi accumulation:** Every active coding minute earns **1 Qi**.
- **Idle time:** Periods of more than 5 minutes without detected file activity are excluded.
- **Persistent progress:** Qido saves progress to local JSON storage every minute, not only when the session is stopped. If the terminal closes unexpectedly or the laptop shuts down, previously saved Qi will remain.
- **Local-first:** Your progress is stored locally. No account or cloud service is required.

Because activity is detected through file changes, work performed by AI coding agents may also generate Qi. The sect has a sense of humor about this:

> The disciple has summoned a spirit beast to assist in cultivation. The sect shall not question its contribution.

## Qi Deviation

Cultivation requires balance. The planned Qi Deviation mechanic will stop Qi accumulation if you go **3 consecutive hours** without taking a break of at least **5 minutes**. This mechanic is not implemented in the current early build yet.

Take a proper break before continuing your journey. Even cultivators need to rest.

## The CLI Experience

The initial CLI experience will include a simple status display, ASCII banners, and occasional messages from senior cultivators.

Example status display:

```text
       QIDO ☯
  Your coding journey, measured in Qi.

  Current Realm : Qi Refining
  Total Qi      : 42
  Path          : Cultivator
```

When Qi Deviation occurs, the display will make it clear:

```text
  !!! QI DEVIATION !!!

  Your cultivation has become unstable.
  Take a break, disciple.
```

## Initial Scope

Qido is intentionally small. The first version focuses on:

1. Monitoring file activity in the current project directory.
2. Calculating active coding minutes and accumulating Qi.
3. Saving progress locally in JSON.
4. Displaying total Qi and the current realm through `qido status`.
5. Adding a little personality through ASCII art, random elder messages, and Qi Deviation.

The project is designed with separate modules for tracking, Qi calculation, storage, and presentation without unnecessary complexity.

## Future Ideas

Possible additions for later versions:

- Session and cultivation history.
- A compact desktop dashboard.
- Editor integrations.
- More cultivation flavor and visual feedback.

These are ideas for the future, not requirements for the initial version.

## Inspirations

Qido takes inspiration from cultivation and martial-arts fiction:

- **Return of the Crazy Demon** — chaotic humor and ridiculous cultivation moments.
- **Nano Machine** — martial progression and the Murim setting.
- **Myst, Might, Mayhem** — cultivation and martial hierarchy.
- **The Absolute Sword Sense** — martial world and progression themes.

Qido does not recreate their stories or characters. It only borrows the spirit of cultivation fiction and brings it into the coding journey.

## Design Philosophy

- Keep it lightweight.
- Make progress easy to understand.
- Add some fun without getting in the way.
- Avoid accounts, unnecessary metrics, and complicated setup.

---

**Qido — One line at a time, one Qi at a time.**
