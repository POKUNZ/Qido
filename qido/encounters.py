"""Random elder encounters and their mountain-ascent animation."""

import random
import sys
import time

ENCOUNTER_CHANCE = 1 / 7
ANIMATION_FRAME_DELAY = 0.16

ELDER_MESSAGES = [
    "An old elder watches your work in silence. 'The foundation of a great art is patience.'",
    "A passing elder nods at you. 'One step at a time. Even mountains are climbed that way.'",
    "From the corner of the sect hall, an elder says, 'Do not mistake speed for progress.'",
    "An elder pauses beside your desk. 'A disciplined mind makes an ordinary tool extraordinary.'",
    "A quiet voice reaches you: 'When the path grows difficult, return to the reason you began.'",
    "An elder chuckles. 'The young always seek shortcuts. The wise learn which steps cannot be skipped.'",
    "A wandering elder offers a small nod. 'Consistency is a talent that anyone can cultivate.'",
    "The library elder closes an ancient book. 'A question understood is worth more than an answer copied.'",
    "An elder glances at your work. 'Leave room for mistakes. They are where understanding takes root.'",
    "A weathered cultivator remarks, 'The smallest improvement, repeated, becomes a formidable technique.'",
    "An elder speaks without looking up: 'Rest is not retreat. Even a blade must leave the whetstone.'",
    "A mysterious elder smiles. 'Do not compare your first chapter with another's final volume.'",
    "The sect's old instructor says, 'Clarity before complexity. Remember that, young one.'",
    "An elder taps the table. 'If the result is wrong, examine the process before blaming the tool.'",
    "A wandering master observes, 'A calm mind sees the bug that an impatient mind overlooks.'",
    "An elder leaves you with a thought: 'Knowledge grows when you put it to use.'",
    "A sleepy elder opens one eye. 'You have made progress. Do not let pride make you careless.'",
    "A senior disciple relays the elder's words: 'The path is long. There is no need to sprint every mile.'",
    "An elder laughs softly. 'Even the strongest technique began as an awkward first attempt.'",
    "A quiet elder says, 'Keep your work simple enough that your future self can understand it.'",
    "The keeper of the archives advises, 'Name things well. A clear name saves a thousand explanations.'",
    "An elder watches the screen. 'When you are stuck, make the problem smaller.'",
    "A passing master says, 'Do not fear rewriting what no longer serves the path.'",
    "An elder offers a rare compliment: 'You returned to the work. That matters more than you think.'",
    "From the courtyard comes a reminder: 'A good craft is built through attention, not haste.'",
    "An elder murmurs, 'Know what your code does, and know why it does it.'",
    "A travelling cultivator grins. 'Today's breakthrough may simply be understanding yesterday's mistake.'",
    "An old voice says, 'Protect your focus. The world is full of techniques that lead nowhere.'",
    "The elder of the eastern hall advises, 'Finish a small task well before gathering ten new ones.'",
    "A mysterious figure disappears after saying, 'The best tool is the one that helps you think clearly.'",    "An elder studies the code. 'A sturdy bridge is built by testing every plank, not admiring the river.'",
    "A mountain hermit says, 'The answer often appears after you have described the question clearly.'",
    "An elder sets down a cup of tea. 'Do not let a small error convince you that the whole journey is lost.'",
    "The master of the western hall advises, 'Understand the old technique before you attempt to improve it.'",
    "An elder smiles faintly. 'A clean desk is pleasant, but a clear thought is worth far more.'",
    "A travelling sage remarks, 'When two paths seem equal, choose the one you can explain.'",
    "An elder points to the first line. 'Every great formation begins with one deliberate stroke.'",
    "The archive keeper whispers, 'Write for the disciple who must read your work tomorrow.'",
    "A quiet master says, 'Patience is not waiting. It is continuing with care.'",
    "An elder watches the terminal. 'An error message is a clue wearing an unfriendly face.'",
    "A wandering cultivator advises, 'Change one thing at a time, and learn what each change teaches.'",
    "An elder nods toward the mountain. 'A steady pace carries you farther than a burst of haste.'",
    "The old instructor says, 'If you cannot explain a step, pause before making it permanent.'",
    "A sage laughs. 'Even the finest sword needs maintenance; even good code needs revision.'",
    "An elder closes a scroll. 'Do not collect techniques. Practice the ones that solve your problem.'",
    "A calm voice says, 'The first solution is a beginning, not a binding oath.'",
    "An elder offers a reminder. 'A useful question can save a day of wandering.'",
    "The gatekeeper observes, 'Small habits guard the entrance to great achievements.'",
    "A senior cultivator says, 'When the path is unclear, make the next step unmistakable.'",
    "An elder taps an old manuscript. 'Keep a record of what you learn, or you may have to learn it twice.'",
    "A wandering master smiles. 'The tool serves the hand; the hand serves the intention.'",
    "An elder says softly, 'Do not polish a feature that has not yet learned to stand.'",
    "The garden elder advises, 'Give your ideas room to grow, but prune what takes light from the rest.'",
    "A weathered master remarks, 'A reliable foundation is quiet work, but every floor depends on it.'",
    "An elder looks toward the summit. 'Progress is not always visible from the step you are taking.'",
    "A patient instructor says, 'Read the whole message before you answer the first line.'",
    "A sage raises one finger. 'Simplicity is earned by understanding what can safely be left out.'",
    "An elder chuckles. 'Never underestimate the wisdom of taking a short walk before returning to a stubborn problem.'",
    "The keeper of the eastern gate says, 'Finish what you can, document what you cannot, and return with a clear mind.'",
    "A mysterious elder fades into the mist. 'May your curiosity outlast your frustration.'",
]

# The path marker climbs from the foot of the mountain to the summit.
_MOUNTAIN = (
    "                         /\\",
    "                        /  \\",
    "                       / /\\ \\",
    "                      / /  \\ \\",
    "             ________/ /    \\ \\",
    "            /        _/      \\  \\",
    "           /   ____/          \\  \\",
    "          /___/                \\__\\",
)
_PATH_MARKERS = (
    (7, 9), (6, 10), (5, 11), (4, 12), (3, 14), (3, 17),
    (3, 20), (2, 21), (1, 22), (0, 23),
)


def show_mountain_ascent() -> None:
    """Animate a small ASCII climber moving up a mountain trail."""
    if not sys.stdout.isatty():
        print("\nA narrow trail winds up the mountain...")
        return

    height = len(_MOUNTAIN)
    for frame, (row, column) in enumerate(_PATH_MARKERS):
        lines = list(_MOUNTAIN)
        line = lines[row]
        if column >= len(line):
            line = line.ljust(column + 1)
        sprite = "o/" if frame % 2 == 0 else "o\\"
        lines[row] = line[:column - 1] + sprite + line[column + 1:]
        if frame == 0:
            print("\n[The mountain path]")
        else:
            sys.stdout.write(f"\033[{height}A")
        for mountain_line in lines:
            sys.stdout.write(f"\033[2K{mountain_line}\n")
        sys.stdout.flush()
        time.sleep(ANIMATION_FRAME_DELAY)


def maybe_encounter() -> str | None:
    """Print a random elder message with a one-in-seven chance."""
    if random.random() >= ENCOUNTER_CHANCE:
        return None

    show_mountain_ascent()
    message = random.choice(ELDER_MESSAGES)
    print("\n[Elder Encounter]")
    print(message)
    return message
