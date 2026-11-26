# design-modern

A [Claude Code](https://claude.com/claude-code) skill that makes the agent pick a visual direction before it writes any UI code, and strips the usual AI look from the result before handing it over. Left alone, a model drifts to the average of everything it has seen: a purple gradient, Inter, a centred hero, three feature cards. This skill blocks that path at the start and checks for it at the end.

![Claude Code](https://img.shields.io/badge/Claude_Code-skill-D97757)
![License](https://img.shields.io/badge/license-MIT-1F1F21)

The skill text is written in Russian, because that is the language it was built and measured in. Claude reads it fine and answers in whatever language you write to it.

## What the agent does with it

The skill routes the task first. A landing page, a dashboard, a mobile screen, a deck, a redesign of an existing layout, a Telegram Mini App, an OG card, CLI output and a README each have their own profile file with the rules for that medium.

Then comes a short brief: who looks at the screen, what single job it has, what is off limits. The agent pulls this from the request and the project files and asks only about what is missing, at most two rounds.

Before choosing a direction the agent searches for references in two passes. First it goes to the showcases where designers post their work: `scripts/find_concepts.py` takes cards from Dribbble and Cosmos for a few words about the subject and lays them out on one numbered sheet. Concepts are often impossible to build as drawn, so the agent takes only hypotheses from them ("dark roast, a large grotesque over a photo of beans"). Then it builds a moodboard of live sites in the same category (`scripts/find_refs.py` collects them from Awwwards, Recent, One Page Love and Httpster) and checks which of those hypotheses real products actually use. You get both sheets. Only after that does it write the gate, nine lines in the chat before any file is touched:

```
Предмет: what this is, for whom, the one job of the screen
Направление: a direction id from the catalogue, or a new one built from two references
Носитель иерархии: what marks "important" on this screen
Спека: a named hex palette and font roles, taken from a style search
Signature: the one element the work will be remembered by
Диски: V/M/D dials for variance, motion and density
Механика: an interaction mechanic allowed at that motion level
Отступ от дефолта категории: the genre default and the axis on which this design breaks it
Профиль: the profile file in use
```

An empty line in the gate means the agent does not start. After the gate it builds static HTML mockups of every screen and state (empty, loading, error), takes screenshots at 1440×900 and 390×844, and waits for your answer on the contact sheets before it touches application code. At the end `scripts/check_slop_counts.py` counts known tells in the HTML or JSX, and one round of fixes follows.

## What is inside

`SKILL.md` holds the route, the gate and the order of work. The rest is reference material the agent opens on demand:

- `references/directions/` has 24 direction cards (swiss-minimal, e-ink-paper, neubrutalism, japandi-calm, data-ledger and others), each with a core spec, where it fits and where it breaks.
- `references/mechanics/` has 12 interaction mechanics (scroll-driven reveal, sticky stacked cards, view transitions, number counters) with timings, fallbacks and a reduced-motion branch.
- `references/anti-slop-catalog.md` lists the tells a reader uses to spot generated design, and `anti-slop.md` is the check run before handover.
- `references/refs/sources.md` lists about 300 galleries and catalogues by segment, for when the moodboard script finds too little.
- `scripts/` has the concept and moodboard search, screenshot, contact sheet, contrast and tell-counting tools.
- `evals/` has trigger cases and behaviour scenarios for testing the skill itself.

## Install

```bash
git clone https://github.com/Socialpranker/design-modern-skill ~/.claude/skills/design-modern
```

The spec line of the gate is filled from the style search of [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), so install it next to this one in `~/.claude/skills/ui-ux-pro-max`. Without it the agent has to name every hex value itself, and the skill tells it not to. The skill was used with its v2.15 release, including the `gsap` search domain the mechanics cards query.

The scripts need Python 3 with Pillow and numpy, and Node for screenshots and the moodboard. Install the rest once:

```bash
python3 -m pip install pillow numpy
cd ~/.claude/skills/design-modern && npm install --no-save playwright
npx @puppeteer/browsers install chrome-headless-shell@stable --path ~/.cache/puppeteer
```

Playwright installed in the skill folder is found from any working directory. If yours lives elsewhere, set `PW_PATH` to its `node_modules/playwright/index.mjs`. `motion_probe.py` also needs `ffmpeg`, and `check_urls.py` needs `curl`.

On macOS, Claude Code's sandbox stops chrome-headless-shell from starting (`mach_port_rendezvous ... Permission denied`). Screenshots, the concept sheet, the moodboard and `trend_pulse.py` have to run outside the sandbox.

Remote pages are opened through a small proxy in `scripts/browser.mjs`, shared by `shot.mjs` and `concepts.mjs`, that refuses loopback, private and link-local addresses on every request and redirect. Gallery pages are third-party markup, and without the proxy a listed site could redirect the browser to a service on your machine and the screenshot would land in your project.

### The gate hook

In testing, the model often read the skill and then wrote the HTML anyway, printing the gate only in its final report. `hooks/design-gate-enforce.sh` stops that. When the skill was loaded in the session and the chat has no `Предмет:` and `Направление:` lines yet, the hook blocks writes to UI files (`.html`, `.css`, `.tsx`, `.vue`, `.swift` and similar) up to three times per session. It needs `jq` and `python3`. To turn it on, copy it to `~/.claude/hooks/` and add it to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [{ "type": "command", "command": "bash ~/.claude/hooks/design-gate-enforce.sh" }]
      }
    ]
  }
}
```

### Your own taste

`references/refs/taste.md` ships empty. After each round where you pick between several variations, the agent records what you chose and what the chosen ones had in common, and reads it before the next direction line. If you keep a folder of examples you like and dislike, put them in `~/Design_References/good/` and `bad/` with an index in `refs.md`; the format is in `references/refs/README.md`.

## Optional companions

The skill hands work to other skills when they are installed and skips the step when they are not: `dataviz` for charts, `diagram-design` for diagrams, `claro` or `pptx` for assembling slide decks, `humanizer-ru` for the text of long reading documents, `web-platform` for choosing the web API behind a component.

The V/M/D dial thresholds come from taste-skill and have not been measured separately.

## License

MIT
