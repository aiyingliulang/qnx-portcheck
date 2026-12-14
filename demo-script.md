# QNX PortCheck | demo script

The MP4 uses silent captions over real Linux command output and a Chromium screenshot. Read the captions below for optional narration. Start at the repository root with a fresh out/review directory. Times are minutes and seconds.

## 0:00–0:07 | What needs work before a QNX port?

Start on Linux with Python alone. These two small projects exercise different parts of the review.

```sh
ls samples && python3 --version
```

## 0:07–0:18 | Scan the Linux file monitor

Ten locations trigger seven rules. Host CPU tuning and Linux headers already show up before we reach the event loop.

```sh
python3 portcheck.py samples/linux -o out/review | head -n 10
```

## 0:18–0:30 | Keep the watch. Check the linker.

QNX 8.0 provides inotify through libfsnotify. For epoll, check whether poll can preserve the readiness behavior you need.

```sh
python3 portcheck.py samples/linux | sed -n '11,16p'
```

## 0:30–0:39 | Inspect the report in a browser

Each card connects a line of code to a proposed change and a QNX reference. The report opens offline.

Open out/review/report.html in a browser.

## 0:39–0:49 | Follow the evidence into JSON

QNX has its own process filesystem. Check the meaning of the data before carrying over a Linux path.

```sh
grep -B 3 -A 2 'rule.*F01' out/review/report.json
```

## 0:49–0:59 | Prioritize the port

The checklist groups every affected line under one action. Repeated calls only cost points once per rule.

```sh
head -n 12 out/review/PORTING-CHECKLIST.md | cut -d '[' -f 1-2
```

## 0:59–1:09 | Prepare a cross-build

This editable skeleton selects qcc and q++ for x86-64. A real build still requires an initialized QNX SDP 8.0 environment.

```sh
sed -n '6,13p' out/review/qnx.cmake
```

## 1:09–1:19 | Compare the POSIX input reader

Zero matches means no known triggers here. Build and test on the target before drawing conclusions about compatibility.

```sh
python3 portcheck.py samples/portable; python3 -m unittest
```
