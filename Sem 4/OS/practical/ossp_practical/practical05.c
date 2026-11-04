#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>

#define CHUNK_SIZE 4096
#define TOTAL_CHUNKS 2048

static double get_elapsed_seconds(struct timespec start, struct timespec end) {
    return (end.tv_sec - start.tv_sec) + (end.tv_nsec - start.tv_nsec) / 1e9;
}

void demo_producer_consumer_pipe(void) {
    int pipefd[2];
    printf("\n============================================================\n");
    printf(" [PART 1] Anonymous Pipe: Producer-Consumer Throughput Test\n");
    printf("============================================================\n");

    if (pipe(pipefd) == -1) {
        perror("pipe() failed");
        return;
    }

    printf("Pipe created successfully:\n");
    printf(" - Read End  (pipefd[0]): Descriptor %d\n", pipefd[0]);
    printf(" - Write End (pipefd[1]): Descriptor %d\n", pipefd[1]);
    printf("Transferring %d chunks of %d bytes (%.2f MB)...\n\n",
           TOTAL_CHUNKS, CHUNK_SIZE, (double)(TOTAL_CHUNKS * CHUNK_SIZE) / (1024 * 1024));

    pid_t pid = fork();

    if (pid < 0) {
        perror("fork() failed");
        return;
    } else if (pid == 0) {

        close(pipefd[1]);

        char buffer[CHUNK_SIZE];
        ssize_t n;
        size_t total_received = 0;

        printf("  [Consumer Child PID %d] Reading from pipe...\n", getpid());
        while ((n = read(pipefd[0], buffer, sizeof(buffer))) > 0) {
            total_received += n;
        }

        close(pipefd[0]);
        printf("  [Consumer Child PID %d] Read completed. Total Received: %zu bytes (%.2f MB)\n",
               getpid(), total_received, (double)total_received / (1024 * 1024));
        exit(EXIT_SUCCESS);
    } else {

        close(pipefd[0]);

        char buffer[CHUNK_SIZE];
        memset(buffer, 'A', sizeof(buffer));

        struct timespec start, end;
        clock_gettime(CLOCK_MONOTONIC, &start);

        printf("  [Producer Parent PID %d] Writing data into pipe...\n", getpid());
        for (int i = 0; i < TOTAL_CHUNKS; i++) {
            if (write(pipefd[1], buffer, sizeof(buffer)) == -1) {
                perror("write() failed");
                break;
            }
        }

        close(pipefd[1]);
        wait(NULL);

        clock_gettime(CLOCK_MONOTONIC, &end);
        double elapsed = get_elapsed_seconds(start, end);
        double total_mb = (double)(TOTAL_CHUNKS * CHUNK_SIZE) / (1024.0 * 1024.0);
        double throughput = total_mb / elapsed;

        printf("\n  Pipe Throughput Metrics:\n");
        printf("  - Total Data Transferred : %.2f MB\n", total_mb);
        printf("  - Elapsed Time           : %.6f seconds\n", elapsed);
        printf("  - Communication Speed    : %.2f MB/sec\n", throughput);
        printf("============================================================\n");
    }
}

void demo_shell_pipeline(void) {
    printf("\n============================================================\n");
    printf(" [PART 2] Shell Pipeline Simulation: ls -l | grep \".c\"\n");
    printf("============================================================\n");
    printf("Simulating pipeline using fork(), pipe(), dup2(), and execlp()...\n\n");

    int pipefd[2];
    if (pipe(pipefd) == -1) {
        perror("pipe() failed");
        return;
    }

    pid_t pid1 = fork();
    if (pid1 < 0) {
        perror("fork() for Child 1 failed");
        return;
    } else if (pid1 == 0) {

        dup2(pipefd[1], STDOUT_FILENO);

        close(pipefd[0]);
        close(pipefd[1]);

        execlp("ls", "ls", "-l", (char *)NULL);
        perror("execlp('ls') failed");
        exit(EXIT_FAILURE);
    }

    pid_t pid2 = fork();
    if (pid2 < 0) {
        perror("fork() for Child 2 failed");
        return;
    } else if (pid2 == 0) {

        dup2(pipefd[0], STDIN_FILENO);

        close(pipefd[0]);
        close(pipefd[1]);

        execlp("grep", "grep", ".c", (char *)NULL);
        perror("execlp('grep') failed");
        exit(EXIT_FAILURE);
    }

    close(pipefd[0]);
    close(pipefd[1]);

    waitpid(pid1, NULL, 0);
    waitpid(pid2, NULL, 0);

    printf("\n[Parent] Pipeline simulation completed successfully.\n");
    printf("============================================================\n");
}

int main(void) {
    printf("============================================================\n");
    printf(" Practical 05: Inter-Process Communication via Anonymous Pipes\n");
    printf("============================================================\n");

    demo_producer_consumer_pipe();
    demo_shell_pipeline();

    return EXIT_SUCCESS;
}
