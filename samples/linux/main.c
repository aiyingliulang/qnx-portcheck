#define _GNU_SOURCE
#include <sys/epoll.h>
#include <sys/inotify.h>
#include <stdio.h>
#include <unistd.h>

int main(void) {
    int fd = inotify_init1(IN_NONBLOCK);
    int loop = epoll_create1(0);
    if (fd < 0 || loop < 0 || inotify_add_watch(fd, ".", IN_CREATE) < 0)
        return 1;
    struct epoll_event ev = {.events = EPOLLIN, .data.fd = fd};
    if (epoll_ctl(loop, EPOLL_CTL_ADD, fd, &ev)) return 1;
    printf("Linux metrics available: %d\n", access("/proc/loadavg", R_OK) == 0);
    int n = epoll_wait(loop, &ev, 1, 100);
    printf("New files detected: %d\n", n > 0);
    close(loop);
    close(fd);
    return n < 0;
}
