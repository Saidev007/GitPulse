# GitPulse

Create labeled test commits to see how Git history looks across dates, weekdays, and repeated runs. Use a disposable repository to experiment with calendar views or test a Git dashboard.

**Python 3.10+ · Git · No Python dependencies**

## Quick start

Start with a trusted test repository you own. It needs a clean `main` branch, an initial commit, and a working `origin/main` with push access. Configure your Git name and email first. Keep GitPulse and your test clone in separate folders.

From the folder containing `gitpulse.py`, replace the example path with your local test clone.

```powershell
python gitpulse.py --setup "C:\Projects\test-repo"
python gitpulse.py
```

Setup saves the path and origin URL in `~/.gitpulse/config.json`. Keep this file private. Use Git's credential manager or SSH for authentication.

## Choose a mode

| Key | Operation | Example |
| --- | --- | --- |
| 1 | Specific author date | 2025-01-15 |
| 2 | Today | One entry by default |
| 3 | Inclusive range | Enter 1,3,5 for Monday, Wednesday and Friday |
| 4 | Schedule a daily test on Windows | 8 PM local time starting tomorrow |
| 5 | Remove the Windows task | Stops future runs |
| 0 | Exit | Leaves the repository unchanged |

For a first preview, choose **2**, press Enter for one commit, then press Enter again to cancel. Typing **PUSH** instead creates the commits and pushes them to the selected repository's main branch.

## What changes?

Each generated commit appends a line to `gitpulse-tests.txt`. The author date reflects your selection. The committer date and the timestamp inside the file record when the entry was created. Use these fixtures for testing and keep generated history clearly identified.

GitPulse checks the branch, origin and working tree before writing. If a push fails, local commits may remain. Review `git status` and `git log -5` in the target before retrying.

## Windows scheduling

Option 4 requires confirmation and registers **GitPulseDailyTest** under your Windows account. It copies the script to `~/.gitpulse/gitpulse_daily.py`. Keep Python and Git installed, stay signed in, and make sure Git can push without prompting. A missed run can start later when Windows is available. The job skips a second daily entry for the same date. See `~/.gitpulse/daily.log` for results.

Disable scheduling before changing repositories or upgrading. After disabling, move the saved config and script copy aside before setting up a different target.

## Development

Run `python -m unittest -v` from this directory. Tests use disposable local Git repositories and require no GitHub account. They exercise date selection, cancellation, dirty working trees and daily duplicate prevention. Windows task registration needs a separate Windows check.

Bug reports are welcome. Include your operating system, Python version, Git version and steps to reproduce. Remove private paths, tokens and remote URLs before posting.
