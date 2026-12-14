# Project name
QNX PortCheck

## Tagline
Find Linux assumptions in C and C++ projects and turn them into a QNX 8.0 porting checklist before your first cross-build.

## Category
Developer Tooling & Host Tools

## Inspiration
A file monitor looks like a simple port until you inspect how it watches a directory, waits for events and reads system metrics. Those three decisions can require a library change, an event-loop redesign and a new source of data. I wanted to see those decisions together, while the code was still on a Linux workstation.

## What it does
QNX PortCheck scans C, C++, CMake and Make files offline. It flags source lines, explains the migration risk and links to QNX documentation. Developers can share a standalone HTML report, consume JSON in automation or start work directly from a prioritized Markdown checklist and an editable CMake toolchain file.

## How I built it
I used Python's standard library for a deterministic directory walker, a lexical scanner and 40 rules. One result feeds the terminal, HTML, JSON and checklist. The toolchain template targets QNX SDP 8.0 with qcc and q++ and starts with the x86_64 variant. Codex assisted with implementation, tests, documentation and the demo.

## Challenges I ran into
A Linux API name alone can be misleading. QNX 8.0 supports inotify and puts it in libfsnotify. The tool asks developers to check linking and event coverage. For epoll it suggests evaluating poll while calling out behavior that needs a separate design decision.

## Accomplishments I'm proud of
The Linux monitor exposes ten locations across seven rules, scoring 50/100. The score starts at 100 and subtracts severity-weighted points per distinct review rule triggered, without estimating the likelihood of compatibility or the percentage of code that runs on QNX. Repeated calls stay visible without repeatedly lowering the score. A separate POSIX input reader scores 100/100. Nine automated host tests exercise every rule and the generated outputs.

## What I learned
The most useful result is often a specific question. Where will the application get load averages if its Linux /proc path changes? A source location, a reference and an assigned review task help a developer answer that question.

## What's next
Validate the generated toolchain with a licensed SDP 8.0 installation, run both designs on a matching target after adaptation and use the results to refine the rules. This entry demonstrates a Linux host tool only. It makes no claim of a QNX build or runtime test.

## Built with
Python 3, Linux, C, C++, CMake, JSON, HTML, CSS, unittest, FFmpeg

## Source and try-it instructions
https://github.com/aiyingliulang/qnx-portcheck

## Demo video
[Paste public or unlisted video URL after uploading assets/qnx-portcheck.mp4]

## Gallery
Use assets/report.png with the caption “QNX 8.0 review of a Linux file monitor, generated on Linux.”
