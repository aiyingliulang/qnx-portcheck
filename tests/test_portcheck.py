import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import portcheck as pc

ROOT = Path(pc.__file__).resolve().parent


def keys(text, build=False):
    return [r.id for _, r, _ in pc.matches(text, build)]


class Review(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)

    def test_catalog(self):
        examples = {
            "H": "linux/fs.h sys/epoll.h sys/inotify.h systemd/sd-daemon.h sys/eventfd.h sys/timerfd.h sys/signalfd.h asm/types.h gnu/libc-version.h libudev.h",
            "A": "epoll_wait inotify_init eventfd timerfd_create signalfd sd_notify prctl syscall clone splice memfd_create io_uring_setup malloc_trim asprintf pthread_setname_np udev_new",
            "F": "/proc/version /sys/class /dev/input/event0 /etc/os-release",
            "G": "_GNU_SOURCE __typeof__ __linux__",
            "B": "systemd -march=native /usr/lib gcc Linux try_run( -std=gnu11",
        }
        count = 0
        for prefix, words in examples.items():
            for i, word in enumerate(words.split(), 1):
                text = {"H": f'#include "{word}"', "A": word+"()", "F": f'"{word}"'}.get(prefix, word)
                self.assertEqual(keys(text, prefix == "B"), [f"{prefix}{i:02}"], word)
                count += 1
        self.assertEqual(len(pc.RULES), count)

    def test_comments_and_literals(self):
        self.assertEqual(keys('/* epoll_wait()\n*/ "eventfd()" // "/proc"\nmy_epoll_ctl();'), [])
        self.assertEqual(keys('# gcc\nset(X "#") # Linux', True), [])
        self.assertEqual(keys('#include <sys/epollXh>'), [])

    def test_multiline(self):
        self.assertEqual(pc.matches('/*\nx */\nepoll_wait /*note*/\n (0);')[0][0], 3)

    def test_dedup(self):
        for name in ("a.hpp", "b.cpp"):
            (self.root/name).write_text("epoll_wait(); epoll_wait();\nepoll_ctl();")
        data = pc.scan(self.root)
        self.assertEqual((len(data["findings"]), data["score"]), (4, 88))

    def test_floor(self):
        (self.root/"a.c").write_text('epoll_ctl(); sd_notify(); prctl(); syscall(); clone(); io_uring_setup(); udev_new(); "/proc"; "/sys";')
        self.assertEqual(pc.scan(self.root)["score"], 0)

    def test_skips(self):
        (self.root/"build").mkdir()
        (self.root/"build/a.c").write_text("eventfd();")
        (self.root/"b.h").symlink_to(self.root/"build/a.c")
        (self.root/"bad.c").write_bytes(b"\xff")
        data = pc.scan(self.root)
        self.assertIsNone(data["score"])
        self.assertEqual(data["skipped"], ["bad.c"])

    def test_html(self):
        (self.root/"<b>.c").write_text('eventfd(); // <script>alert(0)</script>')
        html = pc.html(pc.scan(self.root))
        self.assertIn("&lt;b&gt;.c:1", html)
        self.assertNotIn("<script>", html)

    def test_samples(self):
        for sample, score in [("linux", 50), ("portable", 100)]:
            self.assertEqual(pc.scan(ROOT/"samples"/sample)["score"], score)

    def test_cli(self):
        output = self.root/"out"
        cmd = [sys.executable, str(ROOT/"portcheck.py"), str(ROOT/"samples/linux"), "-o", str(output)]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads((output/"report.json").read_text())
        self.assertIn(pc.summary(data), result.stdout)
        self.assertIn(pc.summary(data), (output/"report.html").read_text())
        checklist = (output/"PORTING-CHECKLIST.md").read_text()
        self.assertIn("-lfsnotify", checklist)
        self.assertIn("main.c:9", checklist)
        self.assertIn("gcc_ntox86_64", (output/"qnx.cmake").read_text())
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
