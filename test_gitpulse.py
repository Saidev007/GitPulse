"""Integration tests using disposable local repositories, without GitHub."""
import subprocess as sp
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gitpulse as app


class GitPulseTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        repo = root / "work"
        remote = str(root / "origin.git")
        config = patch.multiple(app, BASE=root, CONFIG=root / "config.json",
                                REPO=repo, URL=remote, AUTO=False, create=True)
        config.start()
        self.addCleanup(config.stop)
        sp.check_call(["git", "init", "--bare", "-q", remote])
        sp.check_call(["git", "init", "-q", "-b", "main", str(repo)])
        app.git("config", "user.name", "Test")
        app.git("config", "user.email", "test@example.org")
        app.git("commit", "--allow-empty", "-m", "Initial")
        app.git("remote", "add", "origin", remote)
        app.git("push", "-u", "origin", "main")
        app.configure(repo)

    def menu(self, *answers):
        with patch("builtins.input", side_effect=answers):
            app.run()

    def test_dates(self):
        self.menu("1", "2025-01-01", "2", "PUSH")
        self.menu("3", "2025-01-01", "2025-01-07", "1,3,5", "", "PUSH")
        self.assertEqual(app.git("log", "-5", "--format=%as", "origin/main").splitlines(),
                         ["2025-01-06", "2025-01-03"] + ["2025-01-01"] * 3)

    def test_today_and_daily(self):
        self.menu("2", "", "PUSH")
        app.AUTO = True
        app.run()
        app.run()
        self.assertEqual(app.git("rev-list", "--count", "origin/main"), "3")

    def test_cancel_and_dirty_tree(self):
        self.menu("2", "", "cancel")
        self.assertFalse((app.REPO / app.FILE).exists())
        (app.REPO / "pending.txt").touch()
        with self.assertRaises(ValueError):
            self.menu("2")


if __name__ == "__main__":
    unittest.main()
