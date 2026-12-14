#include <sys/poll.h>
#include <stdio.h>
#include <unistd.h>

int main(void) {
    struct pollfd input = { STDIN_FILENO, POLLIN, 0 };
    int ready = poll(&input, 1, 100);
    if (ready < 0) return 1;
    puts(input.revents & POLLIN ? "Input ready" : "No input");
    return 0;
}
