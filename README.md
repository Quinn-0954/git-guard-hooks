# git-guard-hooks

Three hooks for the git mistakes that lose work, as an installable Claude Code plugin.

The mistakes are boring and expensive. A key pasted into a config file and committed. A
`git push --force` typed from memory that overwrites a colleague's branch. `--no-verify` because
a hook was slow once. A JSON file written with a byte order mark that then fails to parse. Each
one is easy to catch at the moment it happens and annoying to find afterwards.

## Install

```
/plugin marketplace add omarelshamy25x/git-guard-hooks
/plugin install git-guard-hooks@git-guard-hooks
```

Python 3 is required on your `PATH` as `python3`, because the hooks are Python scripts.

## The hooks

| Hook | Event | What it does |
| --- | --- | --- |
| `block_secrets.py` | `PreToolUse` on `Bash` | When a `git add` or `git commit` command line, or a file it names, holds something shaped like a credential (an OpenAI-style key, a GitHub token, an AWS access key, a Slack token, a Google API key, a private key block), it blocks the command and says what it found. The finding shows the first twelve characters only, so the hook's own output never repeats a key. |
| `guard_push.py` | `PreToolUse` on `Bash` | Blocks a bare `git push --force` (or `-f`), telling you to use `--force-with-lease`, which refuses when the branch moved since your last fetch. Blocks `--no-verify` on a commit, push, merge or rebase, because it skips the hooks the repository runs on purpose. |
| `check_written_file.py` | `PostToolUse` on `Write\|Edit` | Flags a file that was just written with a UTF-8 byte order mark where a parser reads it (`.py`, `.json`, `.toml`, `.yml`, `.sh`, ...), or with an indentation line that mixes tabs and spaces, and names the line numbers. |

A hook that exits 2 blocks the action and shows its message to the model, so the model can change
course in the same turn instead of repeating the command.

## What this does not do

- **`block_secrets.py` is a shape test, not a secret scanner.** Six patterns, on the command line
  and on files named in it. It will miss a key in an unusual format, and it will miss anything
  already staged when the command is a plain `git commit`. Use a real scanner in CI as well.
- **It cannot stop a force-push you run outside the session.** A hook sees the commands the agent
  runs, not the ones you type in another terminal. Configure branch protection too.
- **The wiring is not tested end to end here.** The three scripts are tested by running them the
  way Claude Code runs them, with a JSON event on standard input and the exit code read back, and
  `hooks.json` is checked for documented event names, real matchers and scripts that exist. That
  Claude Code loads and fires them is checked by installing the plugin and running
  `claude plugin validate .`; it needs the CLI, which the test suite does not have.
- **It is not official.** Independent plugin, not made or endorsed by Anthropic, and it uses no
  Anthropic name or logo.

## Use the scripts without the plugin

Each script is a standalone command. It reads the event on standard input:

```
echo '{"tool_input": {"command": "git push --force origin main"}}' | python3 plugins/git-guard-hooks/hooks/guard_push.py
echo "exit: $?"
```

That prints the reason on standard error and exits 2. Wire it into `.claude/settings.json` yourself
if you prefer not to install the plugin.

## Tests

```
python -m pip install pytest
pytest -q
```

## License

MIT.
