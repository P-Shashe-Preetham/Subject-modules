#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <errno.h>

#define TEST_FILE_SIZE (4 * 1024 * 1024)

static double get_elapsed_seconds(struct timespec start, struct timespec end) {
    return (end.tv_sec - start.tv_sec) + (end.tv_nsec - start.tv_nsec) / 1e9;
}

void generate_test_file(const char *filename) {
    int fd = open(filename, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) { perror("open test file"); return; }

    char chunk[4096];
    memset(chunk, 'X', sizeof(chunk));
    int chunks = TEST_FILE_SIZE / sizeof(chunk);

    for (int i = 0; i < chunks; i++) {
        if (write(fd, chunk, sizeof(chunk)) < 0) {}
    }

    off_t offset = lseek(fd, 0, SEEK_END);
    const char marker[] = "\n[EOF Marker]";
    if (write(fd, marker, sizeof(marker) - 1) < 0) {}

    close(fd);
    printf("Generated benchmark source file '%s' (Size: %.2f MB, End Offset: %ld)\n",
           filename, (double)TEST_FILE_SIZE / (1024 * 1024), (long)offset);
}

void demo_io_performance_benchmark(void) {
    const char *src = "perf_test_src.dat";
    const char *dst_sys = "perf_test_dst_syscall.dat";
    const char *dst_stdio = "perf_test_dst_stdio.dat";

    printf("\n============================================================\n");
    printf(" [PART 1] File I/O Performance: Syscalls vs Standard Library\n");
    printf("============================================================\n");

    generate_test_file(src);

    struct timespec start, end;
    double time_syscall, time_stdio;

    clock_gettime(CLOCK_MONOTONIC, &start);
    int fd_in = open(src, O_RDONLY);
    int fd_out = open(dst_sys, O_WRONLY | O_CREAT | O_TRUNC, 0644);

    char buf[1024];
    ssize_t n;
    while ((n = read(fd_in, buf, sizeof(buf))) > 0) {
        if (write(fd_out, buf, n) < 0) {}
    }
    close(fd_in);
    close(fd_out);
    clock_gettime(CLOCK_MONOTONIC, &end);
    time_syscall = get_elapsed_seconds(start, end);

    clock_gettime(CLOCK_MONOTONIC, &start);
    FILE *f_in = fopen(src, "rb");
    FILE *f_out = fopen(dst_stdio, "wb");

    char stdio_buf[1024];
    size_t bytes;
    while ((bytes = fread(stdio_buf, 1, sizeof(stdio_buf), f_in)) > 0) {
        fwrite(stdio_buf, 1, bytes, f_out);
    }
    fclose(f_in);
    fclose(f_out);
    clock_gettime(CLOCK_MONOTONIC, &end);
    time_stdio = get_elapsed_seconds(start, end);

    printf("\nBenchmark Results (Copying %.2f MB with 1KB chunks):\n",
           (double)TEST_FILE_SIZE / (1024 * 1024));
    printf("  1. Low-level Syscalls (open/read/write) : %.6f seconds (Speed: %.2f MB/s)\n",
           time_syscall, (double)TEST_FILE_SIZE / (1024 * 1024) / time_syscall);
    printf("  2. Standard Library   (fopen/fread/fwrite): %.6f seconds (Speed: %.2f MB/s)\n",
           time_stdio, (double)TEST_FILE_SIZE / (1024 * 1024) / time_stdio);
    printf("  Analysis: Stdio uses an internal 8KB libc stream cache, reducing\n");
    printf("  the number of expensive user/kernel mode transitions!\n");

    unlink(src);
    unlink(dst_sys);
    unlink(dst_stdio);
}

void demo_io_redirection(void) {
    const char *redirect_out_file = "redirected_output.txt";

    printf("\n============================================================\n");
    printf(" [PART 2] Shell I/O Redirection Demonstration via dup2()\n");
    printf("============================================================\n");
    printf("How shells execute commands like: `command > file.txt`\n\n");

    int original_stdout = dup(STDOUT_FILENO);
    printf("Original stdout descriptor saved to duplicate FD: %d\n", original_stdout);

    int out_fd = open(redirect_out_file, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (out_fd < 0) { perror("open redirect file"); return; }

    printf("Redirecting STDOUT to '%s' using dup2()...\n", redirect_out_file);
    fflush(stdout);

    if (dup2(out_fd, STDOUT_FILENO) < 0) {
        perror("dup2 failed");
        close(out_fd);
        return;
    }
    close(out_fd);

    printf("============================================================\n");
    printf(" This line was written via standard printf() to stdout,\n");
    printf(" but redirected to '%s' via dup2()!\n", redirect_out_file);
    printf(" Process ID: %d | Time: %ld\n", getpid(), time(NULL));
    printf("============================================================\n");
    fflush(stdout);

    dup2(original_stdout, STDOUT_FILENO);
    close(original_stdout);

    printf("STDOUT restored to terminal successfully!\n");
    printf("Reading back redirected file content:\n");
    printf("------------------------------------------------------------\n");

    int read_fd = open(redirect_out_file, O_RDONLY);
    if (read_fd >= 0) {
        char ch;
        while (read(read_fd, &ch, 1) > 0) {
            putchar(ch);
        }
        close(read_fd);
    }
    unlink(redirect_out_file);
    printf("------------------------------------------------------------\n");
}

int main(void) {
    printf("============================================================\n");
    printf(" Practical 09: I/O Performance Benchmark & dup2() Redirection\n");
    printf("============================================================\n");

    demo_io_performance_benchmark();
    demo_io_redirection();

    return EXIT_SUCCESS;
}
