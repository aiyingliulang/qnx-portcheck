# QNX PortCheck

Which parts of a Linux service deserve attention before its first QNX 8.0 build? Point PortCheck at a C/C++ tree to get source locations, suggested changes and a starter cross-build configuration. Scanning is offline and runs on a Linux host with Python 3.9+ and its standard library. No build, pip install or SDP is needed to scan.

## Run in a minute

```sh
git clone https://github.com/aiyingliulang/qnx-portcheck.git
cd qnx-portcheck
python3 portcheck.py samples/linux -o out/linux
python3 portcheck.py samples/portable
python3 -m unittest -v
```

Use a new or empty output directory for each run. Omit `-o` for terminal output only. Open `out/linux/report.html` locally. All styling is embedded. Documentation links require internet access. Treat reports as source material because excerpts can contain private code.

Linux file monitor, selected output

```text
QNX SDP 8.0  /  linux
50/100  |  2 files  |  10 findings  |  7 rules  |  0 skipped
medium A02  main.c:8  int fd = inotify_init1(IN_NONBLOCK);
    For QNX 8.0 link with -lfsnotify and verify watch events on the target filesystem.
high   A01  main.c:9  int loop = epoll_create1(0);
    Try QNX poll() for readiness. Redesign edge-triggered and one-shot behavior explicitly.
```

The score starts at 100 and subtracts severity-weighted points per distinct review rule triggered, without estimating the likelihood of compatibility or the percentage of code that runs on QNX.

The portable input reader scores 100/100 with zero findings. It demonstrates a smaller POSIX design and performs a different job from the file monitor.

## How the QNX 8.0 evidence fits together

* [rules.py](rules.py) defines 40 review triggers. A02 and H03 point to [QNX 8.0 inotify initialization](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/i/inotify_init.html). For broader context, see the [library migration notes](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.migration/topic/c_apps.html). The watch may be reusable with libfsnotify. Verify the events needed by your application.
* A01 suggests [poll()](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/p/poll.html) for descriptor readiness. F01 asks whether the Linux data you read exists in [QNX /proc](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.prog/topic/process_proc_filesystem.html). A process control file cannot supply Linux load averages by itself.
* [portcheck.py](portcheck.py) uses matches() and scan() to produce report.json with schema version, target, files, skipped paths, score, penalties and findings. Each finding carries a rule, severity, relative path, line, excerpt, action and reference URL. html() displays the same evidence. checklist() groups every location into PORTING-CHECKLIST.md by priority.
* write() copies [toolchain.cmake.in](toolchain.cmake.in) to qnx.cmake. It selects QNX, [qcc and q++](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/q/qcc.html), an x86_64 compiler variant and target search roots. See the [QNX CMake guide](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.qpg/topic/port_CMake.html).

For a future cross-build, initialize a licensed QNX SDP 8.0 shell, check QNX_HOST and QNX_TARGET, and edit both processor and variant for your board. Example for the default x86_64 skeleton

```sh
python3 portcheck.py samples/portable -o out/portable
cmake -S samples/portable -B build -DCMAKE_TOOLCHAIN_FILE="$PWD/out/portable/qnx.cmake"
cmake --build build --verbose
```

**Validation scope:** Linux host only. The generated toolchain, cross-build commands and target behavior are unverified. No QNX runtime or QEMU run is claimed.

## Reading the score

Start at 100. Deduct 12 for each distinct high rule (platform dependency), 6 for medium (adaptation or probe) and 2 for low (compiler or branch review). Floor at zero. A header and a call can each cost points. Repeated call sites are listed once per rule per line and cost no extra points. Check skipped files before comparing scores. No readable inputs gives N/A and exit 1. A completed scan with inputs exits 0 even with findings. Usage and output errors exit 2.

The scanner recognizes common C/C++ extensions, CMakeLists.txt, .cmake, Makefile, GNUmakefile and .mk. It ignores symlinks within the tree and directories listed in IGNORE. Invalid UTF-8 and binary inputs with NULs are skipped. Lexical matching cannot resolve macros, conditional compilation, raw strings, complex build quoting or indirect calls reliably. A match can be intentional. Documentation links provide context for review. Availability depends on the installed SDK, libraries, drivers and image. A clean score cannot prove a port works.

See [design](DESIGN.md) and [tests](tests/test_portcheck.py). MIT licensed.

## Demo

[Watch or download the 79-second captioned MP4](https://raw.githubusercontent.com/aiyingliulang/qnx-portcheck/main/assets/qnx-portcheck.mp4) · [Timed script](demo-script.md)

![HTML review of the Linux sample](assets/report.png)
