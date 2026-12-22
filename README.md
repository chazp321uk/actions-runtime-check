# actions-runtime-check

Lists the GitHub Actions in a repository that still declare a removed Node runtime (`node12`, `node16`, `node20`).

It reads each action's own `action.yml` at the exact ref your workflow pins, so the answer is what that version
really declares, not what its latest release does. Composite actions are followed, which catches the common case
where an action looks current but calls an old one inside.

## Use

As a workflow step (after `actions/checkout`):

```yaml
- uses: actions/checkout@v5
- uses: chazp321uk/actions-runtime-check@v1
```

The findings appear in the job log and the run summary. Set `fail-on-findings: false` to report without failing the job.

Or run it on your own machine:

```
python3 check.py /path/to/your/repo
```

Python 3.8 or later, standard library only. It reads public repositories over HTTPS and changes nothing.

```
REMOVED RUNTIME  node16  .github/workflows/ci.yml: actions/checkout@v3
REMOVED RUNTIME  node20  .github/workflows/ci.yml: actions/setup-node@v4

3 action references read, 2 on a removed runtime (node12, node16, node20), 0 not checked.
```

The exit code is 1 when anything is found, so it can run as a CI step.

## What it does not do

- It does not edit your workflows.
- Private actions, Docker actions and reusable workflows are listed as "not checked". They are never guessed.
- It reads what an action declares. It does not run your workflows.

## If you want the fix as well

Finding the old references is the quick part. Choosing the version to move to takes longer: the next release that
is off the removed runtime may rename an input, require a new one, or change behaviour (`upload-artifact` v3 to v4
is the usual one that bites).

[Proven Fix](https://proven-fix.cinder457345.workers.dev/s/actions?ref=gh-check) does that part. Paste a workflow
file and the free check shows what it found. The paid report (GBP 15, one-off, no account) returns a patch that
changes only the version in each `uses:` line, re-checked so that every input you pass still exists in the new
version and every input it requires is supplied. Anything that could not be proved is listed for you to decide.

## Licence

MIT
