#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/wait.h>

#define COW_BUFFER_SIZE (20 * 1024 * 1024)

long get_rss_kb(pid_t pid) {
    char path[64];
    snprintf(path, sizeof(path), "/proc/%d/statm", pid);
    FILE *f = fopen(path, "r");
    if (!f) return -1;

    long size, resident, share, text, lib, data, dt;
    if (fscanf(f, "%ld %ld %ld %ld %ld %ld %ld",
               &size, &resident, &share, &text, &lib, &data, &dt) != 7) {
        fclose(f);
        return -1;
    }
    fclose(f);
    long page_size = sysconf(_SC_PAGESIZE);
    return (resident * page_size) / 1024;
}

void demo_dynamic_memory(int test_leak) {
    printf("\n============================================================\n");
    printf(" [PART 1] Dynamic Memory Management: malloc, calloc, realloc\n");
    printf("============================================================\n");

    size_t n1 = 5;
    int *arr1 = (int *)malloc(n1 * sizeof(int));
    if (!arr1) { perror("malloc"); return; }
    for (size_t i = 0; i < n1; i++) arr1[i] = (int)(i * 10);
    printf("1. malloc(%zu ints) allocated at %p. Values: ", n1, (void *)arr1);
    for (size_t i = 0; i < n1; i++) printf("%d ", arr1[i]);
    printf("\n");

    size_t n2 = 5;
    int *arr2 = (int *)calloc(n2, sizeof(int));
    if (!arr2) { perror("calloc"); free(arr1); return; }
    printf("2. calloc(%zu ints) allocated at %p. Values (zeroed): ", n2, (void *)arr2);
    for (size_t i = 0; i < n2; i++) printf("%d ", arr2[i]);
    printf("\n");

    size_t n3 = 10;
    int *temp = (int *)realloc(arr1, n3 * sizeof(int));
    if (!temp) { perror("realloc"); free(arr1); free(arr2); return; }
    arr1 = temp;
    for (size_t i = n1; i < n3; i++) arr1[i] = (int)(i * 10);
    printf("3. realloc(%zu ints) resized at %p. Values: ", n3, (void *)arr1);
    for (size_t i = 0; i < n3; i++) printf("%d ", arr1[i]);
    printf("\n");

    if (!test_leak) {
        free(arr1);
        free(arr2);
        printf("4. All allocated blocks freed cleanly (0 memory leaks).\n");
        printf("   Run with Valgrind: valgrind --leak-check=full ./practical08\n");
    } else {
        printf("4. [Simulating Leak]: Skipping free() for arr1 to demonstrate Valgrind.\n");
        free(arr2);
    }
}

void demo_copy_on_write(void) {
    printf("\n============================================================\n");
    printf(" [PART 2] Copy-on-Write (COW) Behavior Demonstration\n");
    printf("============================================================\n");

    printf("Allocating %.1f MB buffer in Parent (PID %d)...\n",
           (double)COW_BUFFER_SIZE / (1024 * 1024), getpid());

    char *shared_mem = (char *)malloc(COW_BUFFER_SIZE);
    if (!shared_mem) { perror("malloc for COW failed"); return; }

    memset(shared_mem, 'A', COW_BUFFER_SIZE);
    printf("Parent touched all pages. Parent RSS: %ld KB\n\n", get_rss_kb(getpid()));

    printf("Forking child process...\n");
    pid_t pid = fork();

    if (pid < 0) {
        perror("fork failed");
        free(shared_mem);
        return;
    } else if (pid == 0) {

        pid_t cpid = getpid();
        usleep(50000);

        printf("\n  >>> [Child PID %d] Immediately after fork():\n", cpid);
        printf("      Child RSS (Shared Pages, No Copy Yet): %ld KB\n", get_rss_kb(cpid));

        printf("  >>> [Child PID %d] Now MODIFYING memory (Triggering COW Page Faults)...\n", cpid);

        memset(shared_mem, 'B', COW_BUFFER_SIZE);

        printf("  >>> [Child PID %d] After Modification (Pages Duplicated):\n", cpid);
        printf("      Child RSS (Private Duplicated Pages) : %ld KB\n", get_rss_kb(cpid));

        free(shared_mem);
        exit(EXIT_SUCCESS);
    } else {

        wait(NULL);
        printf("\n[Parent PID %d] Child has finished.\n", getpid());
        printf("Parent RSS remains unaffected: %ld KB\n", get_rss_kb(getpid()));
        printf("COW Analysis: Physical memory was duplicated only when child modified pages!\n");
        printf("============================================================\n");

        free(shared_mem);
    }
}

int main(int argc, char *argv[]) {
    int simulate_leak = (argc > 1 && strcmp(argv[1], "--leak") == 0);

    printf("============================================================\n");
    printf(" Practical 08: Dynamic Memory (Valgrind) & Copy-on-Write (COW)\n");
    printf("============================================================\n");

    demo_dynamic_memory(simulate_leak);
    demo_copy_on_write();

    return EXIT_SUCCESS;
}
