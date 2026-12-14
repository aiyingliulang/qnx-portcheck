"""Review triggers, not an inventory of unavailable interfaces."""
from typing import NamedTuple

BASE = "https://www.qnx.com/developers/docs/8.0/com.qnx.doc."
CC = BASE + "neutrino.utilities/topic/q/qcc.html"
POLL = BASE + "neutrino.lib_ref/topic/p/poll.html"
WATCH = BASE + "neutrino.lib_ref/topic/i/inotify_init.html"
PROC = BASE + "neutrino.prog/topic/process_proc_filesystem.html"
TIME = BASE + "neutrino.sys_arch/topic/kernel_Timers.html"
LIB = BASE + "qnxsdp.migration/topic/c_apps.html"
CMAKE = "https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.qpg/topic/port_CMake.html"
WEIGHT = {"high": 12, "medium": 6, "low": 2}


class Rule(NamedTuple):
    id: str
    kind: str
    severity: str
    pattern: str
    action: str
    reference: str


RULES = []


def add(key, kind, level, pattern, action, ref=LIB):
    if kind == "header":
        pattern = pattern.replace(".h", r"\.h")
    if kind == "call":
        pattern = r"\b(?:" + pattern + r")\s*\("
    RULES.append(Rule(key, kind, level, pattern, action, ref))


add("H01", "header", "high", "linux/.*", "Isolate Linux kernel ABI types behind a target adapter. Check installed SDP headers.", CC)
add("H02", "header", "medium", "sys/epoll.h", "Separate the epoll backend. Evaluate <sys/poll.h> for QNX.", POLL)
add("H03", "header", "medium", "sys/inotify.h", "Check the QNX event set and link fsnotify on SDP 8.0.", WATCH)
add("H04", "header", "high", "systemd/.*", "Move service integration behind a QNX startup hook agreed with the image owner.")
add("H05", "header", "medium", "sys/eventfd.h", "Review the wakeup descriptor. Consider a pipe monitored by poll().", POLL)
add("H06", "header", "medium", "sys/timerfd.h", "Separate descriptor semantics from the POSIX timer implementation.", TIME)
add("H07", "header", "medium", "sys/signalfd.h", "Evaluate a signal-waiting thread and a pipe to the QNX event loop.", POLL)
add("H08", "header", "high", "asm/.*", "Replace architecture headers with target-specific types from the SDP.", CC)
add("H09", "header", "medium", "gnu/.*", "Probe the required feature with qcc instead of assuming GNU libc.", CC)
add("H10", "header", "high", "libudev.h", "Abstract device discovery and check device nodes on the target image.")
add("A01", "call", "high", "epoll_(?:create1?|ctl|wait|pwait2?)", "Try QNX poll() for readiness. Redesign edge-triggered and one-shot behavior explicitly.", POLL)
add("A02", "call", "medium", "inotify_\\w+", "For QNX 8.0 link with -lfsnotify and verify watch events on the target filesystem.", WATCH)
add("A03", "call", "medium", "eventfd(?:_read|_write)?", "Consider a pipe for wakeups. Preserve counter semantics separately.", POLL)
add("A04", "call", "medium", "timerfd_\\w+", "Evaluate POSIX timers on QNX and retest expiration counts.", TIME)
add("A05", "call", "medium", "signalfd", "Consider synchronous signal waits and forward notifications to poll().", POLL)
add("A06", "call", "high", "sd_(?:notify|bus|journal|daemon|listen)\\w*", "Decouple systemd lifecycle and logging from the QNX service implementation.")
add("A07", "call", "high", "prctl|arch_prctl", "Audit each process control operation against QNX process facilities.", PROC)
add("A08", "call", "high", "syscall", "Replace kernel syscall numbers with documented SDP wrappers.")
add("A09", "call", "high", "clone3?|unshare|setns", "Review process isolation needs with the QNX image owner before selecting an API.", PROC)
add("A10", "call", "medium", "splice|tee|vmsplice|sendfile", "Check signatures and prototype a buffered read/write fallback.")
add("A11", "call", "medium", "memfd_create", "Evaluate shared memory objects and verify lifetime and permission requirements.")
add("A12", "call", "high", "io_uring_\\w+", "Separate submission and completion handling. Evaluate poll() plus worker threads.", POLL)
add("A13", "call", "medium", "gnu_get_libc_version|mallinfo2?|malloc_trim", "Guard glibc diagnostics with an SDP compile and link probe.", CC)
add("A14", "call", "medium", "asprintf|vasprintf|strdupa", "Probe extension availability or use bounded formatting and explicit allocation.", CC)
add("A15", "call", "medium", "pthread_\\w+_np", "Compare the exact nonportable signature with the installed QNX thread headers.", CC)
add("A16", "call", "high", "udev_\\w+", "Put udev behind a device adapter. Verify target driver discovery separately.")
add("G01", "code", "low", r"\b_GNU_SOURCE\b", "Identify required extensions with a clean qcc compile.", CC)
add("G02", "code", "low", r"\b(?:typeof|__typeof__|__attribute__|__builtin_\w+)\b", "Compile this extension with the selected qcc variant and language mode.", CC)
add("G03", "code", "low", r"\b(?:__linux__|__GLIBC__)\b", "Check whether the non-Linux branch works with the QNX compiler.", CC)
add("F01", "path", "high", r"/proc(?:/|$)", "QNX has /proc with its own layout. Check pid/as and pid/ctl before relying on Linux text files.", PROC)
add("F02", "path", "high", r"/sys(?:/|$)", "Replace sysfs reads with a target driver interface agreed with the QNX BSP owner.", PROC)
add("F03", "path", "medium", r"/dev/(?:shm|input|net|gpiochip|video|ttyUSB)", "Verify this node and its protocol on the configured QNX image.")
add("F04", "path", "medium", r"/(?:run/systemd|etc/os-release|var/run/)", "Move host layout assumptions into target configuration.")
add("B01", "build", "high", r"\b(?:lib)?systemd\b", "Make systemd optional and choose a QNX service backend.", CMAKE)
add("B02", "build", "medium", r"-m(?:arch|tune)=native", "Remove host CPU tuning and choose the qcc target variant explicitly.", CC)
add("B03", "build", "high", r"/usr/(?:local/)?(?:lib|include)\b", "Resolve target headers and libraries under QNX_TARGET. Audit absolute paths.", CMAKE)
add("B04", "build", "medium", r"\b(?:gcc|g\+\+|clang(?:\+\+)?)(?![\w-])", "Let the QNX toolchain select qcc and q++.", CC)
add("B05", "build", "medium", r"\b(?:Linux|LINUX|__linux__)\b", "Review Linux-only branches and add a QNX platform path.", CMAKE)
add("B06", "build", "medium", r"\btry_run\s*\(", "Supply verified cross-build probe results or run on the actual target.", CMAKE)
add("B07", "build", "low", r"-D_GNU_SOURCE\b|-std=gnu", "Check GNU language and libc requirements separately with qcc.", CC)
