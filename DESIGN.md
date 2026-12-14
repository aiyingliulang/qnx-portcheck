# QNX PortCheck | design

A Linux developer deciding whether to port a C/C++ service to QNX SDP 8.0 needs a prioritized list of assumptions and a first cross-build plan. This tool runs offline before a target is available. It cannot certify compatibility.

## Data flow
1. A Python standard-library CLI walks one directory in stable order, ignoring symlinks, common build trees and its output directory. Read C/C++ source, headers, CMake and Make inputs. Preserve line numbers while masking comments and separating literals from calls.
2. A versioned catalog matches header names, Linux event and device APIs, GNU libc/compiler extensions, virtual filesystem paths and build dependencies. Each rule owns a stable ID, severity, reason, migration action and QNX 8.0 documentation link. Flag an assumption for review even when an SDP compatibility layer might exist.
3. A finding carries a relative path, one-based line and excerpt. Share one result across terminal, JSON and escaped standalone HTML. Report skipped input. Never run project code or upload source.
4. Start at 100 and subtract 12 per distinct high-risk rule, 6 per medium and 2 per low, floored at zero. Count a rule once across files to limit duplication bias. No readable inputs means no score. The number summarizes detected work, not probability of a successful build.
5. Emit an editable CMake cross-toolchain skeleton for the QNX compiler drivers plus a Markdown checklist grouped by rule with source locations. Require a separately initialized SDP for a real build.

## Verification and demo
Run unittest for lexical boundaries, scoring, traversal, escaping, output consistency and scaffold content. Compare a Linux event monitor to a POSIX poll example, inspect a finding and follow it to the checklist and compiler settings. Repeat from an anonymous clone. Record actual host results. Only include target evidence if an authorized SDP and QEMU run succeed.
