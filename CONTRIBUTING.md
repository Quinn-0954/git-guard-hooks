# Contributing

Thanks for looking. This repository is a Claude Code plugin whose components are hook scripts.

## Setting up

```
git clone https://github.com/omarelshamy25x/git-guard-hooks.git
cd git-guard-hooks
python -m pip install pytest
pytest -q
```

Python 3.8 and up, standard library only. A hook that needs a package is a hook that fails on
someone else's machine.

## What makes a good change

1. **One hook or one rule per pull request.**
2. **A test that runs the script the way Claude Code does**: a JSON event on standard input, and
   the exit code read back. Test the block and the allow, not only the block.
3. **Never block without explaining.** The message goes to the model, so it has to say what to do
   instead. "Blocked" alone makes the agent retry the same thing.
4. **Say what you did not run.** If you could not install the plugin and see a hook fire, say so.

## What will not be merged

- A hook that needs the network, a package, or more than a second or two.
- A rule that fires on ordinary work. A noisy guard rail gets switched off, and then it guards
  nothing.
- Copied script text from another project, whatever its licence.
- Anything that implies Anthropic made, reviewed or endorsed this.

## After you open a pull request

It gets reviewed the same day. The owner merges working pull requests with a merge commit, so
your commit stays under your name.

Prepared with AI assistance.
