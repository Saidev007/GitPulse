"""GitPulse | Create clearly labeled Git history fixtures."""
import argparse
import json
import os
import shutil
import subprocess as sp
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

BASE = Path.home() / ".gitpulse"
CONFIG = BASE / "config.json"
FILE = "gitpulse-tests.txt"
AUTO = False


def configure(folder):
    repo = Path(folder).expanduser().resolve(strict=True)
    url = sp.check_output(["git", "remote", "get-url", "--push", "--all", "origin"],
                          cwd=repo, text=True).strip()
    if not url or "\n" in url or ("://" in url and "@" in url.split("://", 1)[1].split("/")[0]):
        raise ValueError("Use a single origin without embedded credentials.")
    if repo == Path(__file__).resolve().parent:
        raise ValueError("Choose a separate test repository.")
    if CONFIG.exists():
        raise ValueError("Already configured. Disable scheduling and review ~/.gitpulse/config.json first.")
    BASE.mkdir(exist_ok=True)
    with CONFIG.open("x", encoding="utf-8") as out:
        json.dump(dict(repo=str(repo), url=url), out, indent=2)
    print("Saved local settings. Run GitPulse again to open the menu.")



def git(*args, env=None):
    return sp.run(["git", *args], cwd=REPO, check=True, text=True,
                  stdout=sp.PIPE, env=env).stdout.strip()


def check():
    if Path(git("rev-parse", "--show-toplevel")).resolve() != REPO.resolve():
        raise ValueError("Unexpected repository.")
    if git("remote", "get-url", "--push", "--all", "origin") != URL:
        raise ValueError("Unexpected destination. Check origin.")
    if git("branch", "--show-current") != "main" or git("status", "--porcelain"):
        raise ValueError("Use a clean main branch. Check git status first.")
    if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
        raise ValueError("Local and origin/main differ. Review git status before pushing.")
    if (REPO / FILE).is_symlink():
        raise ValueError("Refusing a linked file.")


def schedule(enable):
    if os.name != "nt":
        raise ValueError("Scheduling requires Windows.")
    ps = "$ErrorActionPreference='Stop'; $name='GitPulseDailyTest'; "
    if enable:
        target = BASE / "gitpulse_daily.py"
        if target.exists() and target.read_bytes() != Path(__file__).read_bytes():
            raise ValueError(f"Another file exists at {target}. Review it first.")
        if not target.exists():
            shutil.copyfile(__file__, target)
        ps += """
$a=New-ScheduledTaskAction -Execute $env:LOOP_PY -Argument ('"' + $env:LOOP_JOB + '" --daily')
$t=New-ScheduledTaskTrigger -Daily -At ([datetime]::Today.AddDays(1).AddHours(20))
$s=New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$p=New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive
Register-ScheduledTask -TaskName $name -Action $a -Trigger $t -Settings $s -Principal $p
"""
    else:
        ps += "Unregister-ScheduledTask -TaskName $name -Confirm:$false"
    sp.run(["powershell.exe", "-NoProfile", "-Command", ps], check=True,
           env=dict(os.environ, LOOP_PY=sys.executable, LOOP_JOB=str(BASE / "gitpulse_daily.py")))
    print("Daily task enabled for 8 PM starting tomorrow." if enable else "Daily task removed.")


def run():
    today = date.today()
    mode = "2" if AUTO else input(
        f"GitPulse  |  {REPO}\n"
        "1  Specific date\n2  Today\n3  Date range (every day or chosen weekdays)\n"
        "4  Enable daily test at 8 PM from tomorrow\n5  Disable daily test\n0  Exit\nChoose > ").strip()
    if mode == "0":
        return
    if mode in ("4", "5"):
        if mode == "4":
            check()
            print("Windows will commit and push one labeled test entry daily while signed in.")
        if input("Type YES to change the daily task > ") == "YES":
            schedule(mode == "4")
        return
    if mode not in ("1", "2", "3"):
        raise ValueError("Choose 0 to 5.")
    check()
    start = end = today
    weekdays = set(range(1, 8))
    if mode == "1":
        start = end = date.fromisoformat(input("Date YYYY-MM-DD > ").strip())
    if mode == "3":
        start = date.fromisoformat(input("Start YYYY-MM-DD > ").strip())
        end = date.fromisoformat(input("End YYYY-MM-DD (included) > ").strip())
        selected = input("Mon=1 through Sun=7, e.g. 1,3,5 or Enter for all > ").strip()
        if selected:
            days = {int(x) for x in selected.split(",")}
            if not days <= weekdays:
                raise ValueError("Use 1 to 7.")
            weekdays = days
    if not date(1971,1,1) <= start <= end <= today:
        raise ValueError("Use dates from 1971 through today in ascending order.")
    dates = [start + timedelta(days=i) for i in range((end-start).days+1)
             if (start + timedelta(days=i)).isoweekday() in weekdays]
    if not dates:
        raise ValueError("No matching days.")
    n = 1 if AUTO else int(input("Commits per selected day [1] > ").strip() or 1)
    if n < 1:
        raise ValueError("Use a positive whole number.")
    path = REPO / FILE
    label = "Daily automated test" if AUTO else "Generated date test"
    if AUTO and path.exists() and f"{label} | {today} |" in path.read_text(encoding="utf-8"):
        print("Already recorded today.")
        return
    print(f"{len(dates)*n} labeled test commits, {dates[0]} to {dates[-1]}, file {FILE}.")
    if not AUTO and input("Type PUSH to commit and push to origin on main > ") != "PUSH":
        print("Cancelled.")
        return
    os.environ["GIT_TERMINAL_PROMPT"] = "0" if AUTO else "1"
    git("fetch", "origin", "main")
    check()
    base = git("rev-parse", "HEAD")
    for day in dates:
        for i in range(n):
            now = datetime.now().astimezone()
            stamp = now if day == today else datetime.combine(day, datetime.min.time()).replace(hour=12).astimezone()
            with path.open("a", encoding="utf-8") as out:
                out.write(f"{label} | {day} | {i+1}/{n} | generated {now.isoformat()}\n")
            git("add", "--", FILE)
            git("commit", "--only", "-m", f"{label} for {day}", "--", FILE,
                env=dict(os.environ, GIT_AUTHOR_DATE=stamp.isoformat(timespec="seconds")))
        print("Recorded", day)
    if git("diff", "--name-only", base, "HEAD") != FILE:
        raise ValueError("Unexpected changes. Review before pushing.")
    git("push", "origin", "HEAD:main")
    print("Done. Pushed to origin/main.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--setup", metavar="PATH", help="Select a trusted test clone")
    actions.add_argument("--daily", action="store_true", help="Run the scheduled job now")
    args = parser.parse_args()
    AUTO = args.daily
    try:
        if args.setup:
            configure(args.setup)
            sys.exit(0)
        if not CONFIG.exists():
            parser.error('First run python gitpulse.py --setup "path/to/test-clone"')
        if AUTO:
            sys.stdout = sys.stderr = (BASE / "daily.log").open("a", encoding="utf-8")
            print(datetime.now())
        settings = json.loads(CONFIG.read_text(encoding="utf-8"))
        REPO = Path(settings["repo"])
        URL = settings["url"]
        run()
    except (ValueError, KeyError, OSError, sp.CalledProcessError) as error:
        print("Stopped.", error)
        print("Check git status in the target before retrying.")
        sys.exit(1)
