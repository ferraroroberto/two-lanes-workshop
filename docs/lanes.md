# Workshop lanes

What a participant's laptop holds for the two rounds, Day 1 and Day 180, and which VS Code settings make lane A an autopilot lane and lane B an asking one.

That difference is the one the workshop's message rests on. Lane A settles in silence whatever the change request leaves open, and lane B can ask the person first. In three recorded runs asking caught 8 to 12 more of 57 unwritten rules, for twice the premium requests and about one more minute of agent time per change. Neither lane is shown to age worse. The runs and their limits (three runs, one light model, request 54's wording) are in [what asking caught, and what it cost](dry-run.md#what-asking-caught-and-what-it-cost).

## On disk

```
%USERPROFILE%\two-lanes\                  the participant's folder: the rounds, and nothing sealed
  day1\                                   made by `scripts\open.bat day1`, from data/starter/
    A\        lane A's sandbox: its own git repository (one commit, starter) and its own .venv
    B\        lane B's sandbox, the same
    GUIDE.md  the round's short guide, beside the sandboxes, so neither agent reads it
  day180\                                 unlocked by `scripts\open.bat day180`, from the vault
    A\  B\    the aged apps, with their git history; the aged commit is tagged day-180
    GUIDE.md
  results.jsonl  judge-N.md               what the judge records
%LOCALAPPDATA%\two-lanes\                 kept out of reach of every sandbox
  keys.json   vault passwords already typed
  wheels\     the app's packages, downloaded once by `setup.bat`
```

Each sandbox is a self-contained project. A participant opens the agent session **inside one sandbox**, so the agent sees that context only. What it can reach by walking up is the round's folder and the participant's folder, and neither holds a later round, a judge pack, a solution or a password: a round exists on disk only once it is opened, and the typed passwords live in a folder that is not a parent of any sandbox. `tests/unit/repo/test_no_spoilers.py` opens Day 1 in a temporary user folder and proves it. It also fails if any public file names which Day 180 step is the control, which is sealed with the facilitator's material. An agent with a terminal can still read anywhere on the disk; the guide asks people not to point it elsewhere.

The rounds are outside the clone, so neither agent can read the vault. A sandbox commits with the person's own git identity, hooks and signing; only a laptop with no identity gets a fallback one. A commit hook that rejects these commits stops `scripts\open.bat` with the hook's own message.

## Opening a round

- `setup.bat` is the one-time install: the clone's `.venv` and the app's packages, downloaded into `wheels\`. It needs the network; nothing after it does.
- `scripts\open.bat day1` makes Day 1 from `data/starter/`. Day 1 is not sealed: all of it is already in the clone.
- `scripts\open.bat day180` asks for the password on the Day 180 slide, opens `day180.zip` from the vault, and checks that every entry sits under `A/` or `B/` and that both carry a git history.
- Either way the round is built in a hidden folder beside it and renamed into place only once complete, so a wrong password or a broken zip leaves nothing on disk.
- Each sandbox then gets its own `.venv`, installed from `wheels\` with no network, and its settings. Run again, `scripts\open.bat` only installs what is missing and reopens the two windows; it never replaces a sandbox.
- `scripts\reset.bat a` (or `b`) puts a Day 180 sandbox back at its aged commit, the tag `day-180`. What was there is committed first and kept on a `before-reset-<time>` branch.

Commands that take a step find its round: steps 0 to 3 are Day 1, steps 4 to 7 and `final` are Day 180.

## Settings written to each lane

`scripts\open.bat` writes `.vscode/settings.json` in each sandbox, and `scripts\rescue.bat` writes lane B's again. The settings name this laptop's paths, so git ignores them along with `.venv` (`.git/info/exclude`).

| Key | Lane A | Lane B | What it does |
|---|---|---|---|
| `chat.agent.enabled` | `true` | `true` | Agent mode is available (the default; a machine-level setting can switch it off) |
| `chat.newSession.defaultMode` | `agent` | `agent` | A new chat opens in agent mode |
| `chat.permissions.default` | `autopilot` | `autoApprove` | The permission level of a new **Local** chat: **Autopilot** or **Allow all** (called Bypass Approvals in the settings editor) |
| `chat.defaultConfiguration` | `autopilot`, `allowAll` | `interactive`, `allowAll` | The mode and the approvals of a new **Copilot** chat, the kind VS Code 1.151 opens by default. It ignores the level above |
| `terminal.integrated.env.windows` | `VIRTUAL_ENV`, `PATH` | the same | `python` in the sandbox's terminal is the one in its own `.venv` |

The one difference between the lanes is whether a chat runs on Autopilot, written once for each kind of chat. Both lanes run tools and terminal commands without asking. Autopilot also answers the agent's own questions and keeps going until the work is done, while lane B leaves a question waiting for the person.

## Keys, and how far each is verified

Checked on **VS Code 1.137.0** with the built-in **Copilot Chat 0.65.0**, and `chat.defaultConfiguration` on **VS Code 1.151.1** with **Copilot Chat 0.79.0**.

- **Applied** means a running VS Code, started on a folder with the setting in `.vscode/settings.json`, reported that value as the effective one.
- **Ignored** means the same run reported the default instead.
- **Shown** means a signed-out VS Code, in a clean profile with the folder trusted, displayed that value in every new chat, also after the window was reopened.
- No prompt was sent in those runs, so what a setting makes the agent *do* is a separate column.

| Key | From workspace settings | Behaviour in a chat |
|---|---|---|
| `chat.agent.enabled` | applied | **not confirmed** |
| `chat.newSession.defaultMode` | applied | **not confirmed** |
| `chat.permissions.default` | applied | **not confirmed**. The build's code skips the question tool under `autopilot` and shows no first-use warning for a level that comes from settings |
| `chat.defaultConfiguration` | shown: Autopilot and Allow all in lane A, Interactive and Allow all in lane B | **not confirmed** |
| `terminal.integrated.env.windows` | applied | **not confirmed** for the agent's terminal |
| `chat.tools.global.autoApprove` | **ignored** (user settings only), so it is not written | not used |
| `chat.autoReply` | **ignored** (user settings only), so it is not written | not used |
| `chat.autopilot.enabled` | not a setting in this version | not used |

Behaviour is confirmed by running both lanes in a real VS Code with Copilot: lane A runs a prompt with no approval click, and lane B can ask a question before it builds.

## What the workspace cannot control

- **Trust.** A folder opens in Restricted Mode, with the agent off, until the person trusts it: **Restricted Mode** in the bottom bar, then **Trust**, in each window. Current VS Code does not ask first (`security.workspace.trust.startupPrompt` is `never` by default); one that does is answered "Yes, I trust the authors". **Add Folder** on the same page, with the round's folder, covers both sandboxes.
- **A chat that is already open.** The settings reach new chats only.
- **`chat.autoReply`.** If a person has switched it on in their user settings, lane B stops asking. It is off by default, and `scripts\selfcheck.bat` fails its line when it is on.
- **Machine-level settings.** Where a machine-level setting disables auto-approval, a new chat falls back to Default Permissions in both lanes.
- **The model.** Each person picks it in both windows.

## Rescue zips

Entries in each rescue zip in `data/vault/` are paths from the lane's root (`app/main.py`, `docs/layout.md`). A rescue removes the lane's tracked files and writes the zip's, then lane B's settings. Zip N opens with the password of step N−1, and a password already typed for `judge-0(N−1).zip` is tried first.
