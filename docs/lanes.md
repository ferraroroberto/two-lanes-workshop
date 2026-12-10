# Workshop lanes

What `setup.bat` puts on a participant's laptop, and which VS Code settings make lane A an autopilot lane and lane B an asking one.

## On disk

```
%USERPROFILE%\two-lanes\
  lane-a\     a copy of starter/, its own git repository, one commit: starter
  lane-b\     the same
  .venv\      the app's packages, for both lanes
  .keys       vault passwords already typed (never inside a lane or the clone)
```

The lanes are outside the clone, so neither agent can read the vault. A lane commits with the person's own git identity, hooks and signing; only a laptop with no identity gets a fallback one. A commit hook that rejects these commits stops `setup.bat` with the hook's own message.

`setup.bat --force` renames the old lanes to `lane-a.old-<time>` and `lane-b.old-<time>`; nothing is deleted.

## Settings written to each lane

`setup.bat` writes `.vscode/settings.json` in each lane, and `rescue.bat` writes lane B's again.

| Key | Lane A | Lane B | What it does |
|---|---|---|---|
| `chat.agent.enabled` | `true` | `true` | Agent mode is available (the default; a machine-level setting can switch it off) |
| `chat.newSession.defaultMode` | `agent` | `agent` | A new chat opens in agent mode |
| `chat.permissions.default` | `autopilot` | `autoApprove` | The permission level of a new chat: **Autopilot** or **Allow all** (called Bypass Approvals in the settings editor) |
| `terminal.integrated.env.windows` | `VIRTUAL_ENV`, `PATH` | the same | `python` in the lane's terminal is the one in `two-lanes\.venv` |

The one difference between the lanes is the permission level. Both levels run tools and terminal commands without asking. Autopilot also answers the agent's own questions and keeps going until the work is done, while the other level leaves a question waiting for the person.

## Keys, and how far each is verified

Checked on **VS Code 1.137.0** with the built-in **Copilot Chat 0.65.0**.

- **Applied** means a running VS Code, started on a folder with the setting in `.vscode/settings.json`, reported that value as the effective one.
- **Ignored** means the same run reported the default instead.
- No chat was started in those runs, so what a setting makes the agent *do* is a separate column.

| Key | From workspace settings | Behaviour in a chat |
|---|---|---|
| `chat.agent.enabled` | applied | **not confirmed** |
| `chat.newSession.defaultMode` | applied | **not confirmed** |
| `chat.permissions.default` | applied | **not confirmed**. The build's code skips the question tool under `autopilot` and shows no first-use warning for a level that comes from settings |
| `terminal.integrated.env.windows` | applied | **not confirmed** for the agent's terminal |
| `chat.tools.global.autoApprove` | **ignored** (user settings only), so it is not written | not used |
| `chat.autoReply` | **ignored** (user settings only), so it is not written | not used |
| `chat.autopilot.enabled` | not a setting in this version | not used |

Behaviour is confirmed by running both lanes in a real VS Code with Copilot: lane A runs a prompt with no approval click, and lane B can ask a question before it builds.

## What the workspace cannot control

- **Trust.** VS Code asks "Do you trust the authors of the files in this folder?" on first open. Until the answer is yes, the folder is in Restricted Mode and the agent is off. Ticking "trust the parent folder" covers both lanes.
- **`chat.autoReply`.** If a person has switched it on in their user settings, lane B stops asking. It is off by default, and `selfcheck.bat` fails its line when it is on.
- **Machine-level settings.** Where a machine-level setting disables auto-approval, a new chat falls back to Default Permissions in both lanes.
- **The model.** Each person picks it in both windows.

## Rescue zips

Entries in each rescue zip in `vault/` are paths from the lane's root (`app/main.py`, `docs/layout.md`). A rescue removes the lane's tracked files and writes the zip's, then lane B's settings. Zip N opens with the password of step N−1, and a password already typed for `judge-0(N−1).zip` is tried first.
