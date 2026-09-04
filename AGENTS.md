# Working on plithos.org

This file is for any agent that is not the editor, which reads `docs/REPOSITORY_GUIDE.md`.
Both are welcome here and the work is arranged so that either can do any of
it: whichever one is running takes the next job and the other picks up where
it was left. Nothing is assigned to a name.

## Read first, and do not duplicate here

`docs/REPOSITORY_GUIDE.md` is the canonical guide - the architecture, and the editorial,
translation, source, cache, publication and validation rules. Every one of them
binds you. `docs/LOOP.md` is how the translation work is run. `docs/<LANGUAGE>.md`
is the authority for a language, and is read before a word of it is written.

Those rules are written down once. Do not restate them in this file; a second
copy is a copy that goes stale and then contradicts the first.

The four that are most often broken by an agent in a hurry:

- Never invent, paraphrase, modernise or silently correct liturgical text,
  Scripture, or a saint's life, date, jurisdiction or relics. If something
  looks wrong, say so; do not fix it.
- Do not escalate an editorial question about a language. Settle it from what
  this site already publishes, write the decision into `docs/<LANGUAGE>.md`,
  and carry on. Deletion is the exception: ask about that.
- Hyphens, not dashes. Straight quotes, not typographic ones.
- Nothing in `tools/`, `docs/` or this file is served to a reader, and nothing
  in a served file may mention a script, a build or a pipeline.

## Taking work

No worker is assigned a language. Ask what is next and you will be told:

    git pull --rebase origin the integration branch
    python3 tools/next_job.py --slot <your name>

`--slot` is your name in `docs/lane-claims.json`, and it is the whole name, not
its first letter. Claude's five standing lanes are `A` through `E`. **the editor uses
`EDITOR-B1`, `EDITOR-B2`** and so on. Pick one and keep it; it is how the claim you
already hold is found again.

`next_job.py` derives the queue from what the branch holds, hands you a job and
the exact batch command for it, and writes your claim to the shared branch
before it answers. It fails rather than guess: if it cannot publish the claim
you do not get the job, because two workers on one file is worse than an idle
one. You keep a claim until the job is finished. `--claims` shows who holds
what, `--slot <name> --release` gives a job back.

## Which branch

`the integration branch` is the shared branch and the name is
historical - it is not Claude's branch, it is the one everything integrates
into. The five lanes and any the editor worker push translation batches to it
directly; that is what the claims file makes safe.

Anything that is not a translation batch - a change to `tools/`, a check, this
file - goes on a topic branch named for the change, and is merged. the editor has
used `codex/<topic>` and that reads well; keep it.

## Where the notes go

`docs/HANDOFF.md`, and nowhere else. Not issues, not pull request threads, not
a second file. It is short on purpose: read the rule at the top of it before
adding anything.

The branch is the record. Commit messages carry what was done and why; the
handoff carries only what the branch cannot say by itself.

## What you must not do without being asked

- Run a builder with `--write`, run `tools/stamp_build.py`, or touch anything
  under `/data`, unless the task says to publish. The lanes write `tools/` and
  publishing is done in one place.
- Delete a page, restructure a directory, rewrite history, force-push, or
  change DNS or Cloudflare configuration.
- Open or merge a pull request.
