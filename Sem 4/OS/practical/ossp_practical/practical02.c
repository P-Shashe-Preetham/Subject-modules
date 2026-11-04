#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>

#define BUFFER_SIZE 4096

void print_space_transition_explanation(void) {
    printf("\n============================================================\n");
    printf(" User Space (Ring 3) vs. Kernel Space (Ring 0) Transitions\n");
    printf("============================================================\n");
    printf("1. USER SPACE (Ring 3):\n");
    printf("   - Application runs with restricted CPU privileges.\n");
    printf("   - Cannot access hardware devices or raw memory directly.\n");
    printf("2. TRANSITION MECHANISM (System Call Invocation):\n");
    printf("   - App sets syscall number in register (%%rax on x86_64).\n");
    printf("   - Executes 'syscall' instruction (or 'int 0x80').\n");
    printf("   - CPU switches privilege level from Ring 3 to Ring 0.\n");
    printf("   - CPU jumps to the Kernel System Call Handler (entry_SYSCALL_64).\n");
    printf("3. KERNEL SPACE (Ring 0):\n");
    printf("   - Kernel validates user pointers, checks permissions.\n");
    printf("   - Executes requested service (VFS, file system, disk driver, page cache).\n");
    printf("   - Places return value into %%rax register.\n");
    printf("4. RETURN TRANSITION:\n");
    printf("   - Kernel executes 'sysretq' instruction.\n");
    printf("   - CPU privilege level drops back to Ring 3 (User Space).\n");
    printf("   - User application resumes execution.\n");
    printf("============================================================\n\n");
}

void print_strace_cat_analysis(void) {
    printf("============================================================\n");
    printf(" System Call Sequence Analysis: 'strace cat sample.txt'\n");
    printf("============================================================\n");
    printf(" 1. execve(\"/bin/cat\", ...)\n");
    printf("    -> Kernel Service: Loads ELF executable, initializes process memory.\n");
    printf(" 2. brk(NULL) / mmap(...)\n");
    printf("    -> Kernel Service: Allocates heap & maps dynamic linker (ld.so, libc.so).\n");
    printf(" 3. openat(AT_FDCWD, \"sample.txt\", O_RDONLY)\n");
    printf("    -> Kernel Service: VFS resolves path, locates inode, allocates file descriptor.\n");
    printf(" 4. fstat(3, {st_mode=S_IFREG, st_size=..., ...})\n");
    printf("    -> Kernel Service: Reads inode attributes, determines optimal buffer size.\n");
    printf(" 5. read(3, buffer, 131072) = N\n");
    printf("    -> Kernel Service: Reads data blocks from disk/page cache into user buffer.\n");
    printf(" 6. write(1, buffer, N) = N\n");
    printf("    -> Kernel Service: Sends bytes to stdout (file descriptor 1 / TTY device).\n");
    printf(" 7. close(3)\n");
    printf("    -> Kernel Service: Frees file descriptor table entry and decrement ref count.\n");
    printf(" 8. exit_group(0)\n");
    printf("    -> Kernel Service: Reclaims process address space, releases open descriptors.\n");
    printf("============================================================\n\n");
}

int main(int argc, char *argv[]) {
    char src_path[256];
    char dst_path[256];
    char buffer[BUFFER_SIZE];
    ssize_t bytes_read, bytes_written;
    size_t total_bytes = 0;
    int read_syscall_count = 0, write_syscall_count = 0;

    printf("============================================================\n");
    printf(" Practical 02: Low-Level File Copy using System Calls\n");
    printf("============================================================\n");

    print_space_transition_explanation();
    print_strace_cat_analysis();

    if (argc >= 3) {
        strncpy(src_path, argv[1], sizeof(src_path) - 1);
        strncpy(dst_path, argv[2], sizeof(dst_path) - 1);
    } else {

        strncpy(src_path, "sample_source.txt", sizeof(src_path));
        strncpy(dst_path, "sample_copied.txt", sizeof(dst_path));

        int demo_fd = open(src_path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        if (demo_fd >= 0) {
            const char *sample_text =
                "Operating Systems and Systems Programming (OSSP) - 25CS2104E\n"
                "Practical 02 Demonstration File.\n"
                "This file is being copied using low-level open(), read(), write(), close() syscalls.\n"
                "Transitions between user space and kernel space occur at each system call boundary.\n";
            if (write(demo_fd, sample_text, strlen(sample_text)) < 0) {
                perror("write sample");
            }
            close(demo_fd);
            printf("[Info] Created demo source file: '%s'\n", src_path);
        }
    }

    printf("Source File     : %s\n", src_path);
    printf("Destination File: %s\n", dst_path);
    printf("Buffer Size     : %d bytes\n\n", BUFFER_SIZE);

    printf("[Syscall] open(\"%s\", O_RDONLY) -> Switching to Kernel Space...\n", src_path);
    int src_fd = open(src_path, O_RDONLY);
    if (src_fd < 0) {
        perror("Error opening source file");
        return EXIT_FAILURE;
    }
    printf(" -> Source File Descriptor assigned: %d\n", src_fd);

    printf("[Syscall] open(\"%s\", O_WRONLY | O_CREAT | O_TRUNC, 0644)...\n", dst_path);
    int dst_fd = open(dst_path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (dst_fd < 0) {
        perror("Error opening/creating destination file");
        close(src_fd);
        return EXIT_FAILURE;
    }
    printf(" -> Destination File Descriptor assigned: %d\n\n", dst_fd);

    printf("--- Beginning Data Transfer Loop ---\n");
    while ((bytes_read = read(src_fd, buffer, sizeof(buffer))) > 0) {
        read_syscall_count++;
        total_bytes += bytes_read;

        ssize_t written_so_far = 0;
        while (written_so_far < bytes_read) {
            bytes_written = write(dst_fd, buffer + written_so_far, bytes_read - written_so_far);
            if (bytes_written < 0) {
                perror("write() syscall failed");
                close(src_fd);
                close(dst_fd);
                return EXIT_FAILURE;
            }
            write_syscall_count++;
            written_so_far += bytes_written;
        }
    }

    if (bytes_read < 0) {
        perror("read() syscall failed");
        close(src_fd);
        close(dst_fd);
        return EXIT_FAILURE;
    }

    printf("\n[Syscall] close(src_fd=%d)...\n", src_fd);
    close(src_fd);
    printf("[Syscall] close(dst_fd=%d)...\n", dst_fd);
    close(dst_fd);

    printf("\n============================================================\n");
    printf(" File Copy Completed Successfully!\n");
    printf("============================================================\n");
    printf(" - Total Bytes Copied    : %zu bytes\n", total_bytes);
    printf(" - Total read() Syscalls : %d\n", read_syscall_count);
    printf(" - Total write() Syscalls: %d\n", write_syscall_count);
    printf(" - Total Context Switches: %d user/kernel round-trips\n",
           (read_syscall_count + write_syscall_count + 4));
    printf("============================================================\n");

    return EXIT_SUCCESS;
}
