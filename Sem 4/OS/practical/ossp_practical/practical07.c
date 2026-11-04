#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/mman.h>

int global_initialized_var = 100;
char global_string[] = "OSSP Practical 07";

int global_uninitialized_var;
char global_buffer[1024];

static int static_initialized_var = 200;
static int static_uninitialized_var;

void dummy_function(void) {

}

void recursive_stack_demo(int depth) {
    int local_stack_var = depth;
    printf("   Stack Frame %d Address : %p (local_var)\n", depth, (void *)&local_stack_var);
    if (depth < 3) {
        recursive_stack_demo(depth + 1);
    }
}

void display_proc_maps(void) {
    printf("\n============================================================\n");
    printf(" [PART 2] Kernel Virtual Memory Maps (/proc/self/maps)\n");
    printf("============================================================\n");
    printf("Address-Range           Perms  Offset    Dev    Inode     Pathname\n");
    printf("----------------------------------------------------------------------\n");

    FILE *f = fopen("/proc/self/maps", "r");
    if (!f) {
        perror("Failed to open /proc/self/maps");
        return;
    }

    char line[512];
    int line_count = 0;
    while (fgets(line, sizeof(line), f) != NULL) {
        printf("%s", line);
        line_count++;

        if (line_count >= 16) {
            printf("... [Remaining mappings truncated for display] ...\n");
            break;
        }
    }
    fclose(f);
    printf("============================================================\n");
}

int main(void) {

    int local_var = 10;
    const char *literal_str = "String literal in read-only section";

    int *heap_var1 = (int *)malloc(sizeof(int) * 100);
    int *heap_var2 = (int *)malloc(sizeof(int) * 500);

    void *mmap_region = mmap(NULL, 4096, PROT_READ | PROT_WRITE,
                             MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);

    printf("============================================================\n");
    printf(" Practical 07: Process Address Space Layout Analysis\n");
    printf(" Process ID: %d | Architecture: 64-bit Virtual Memory\n", getpid());
    printf("============================================================\n\n");

    printf("--- 1. TEXT / CODE SEGMENT (Read-Only & Executable: r-xp) ---\n");
    printf("  main() Function Address         : %p\n", (void *)main);
    printf("  dummy_function() Address        : %p\n", (void *)dummy_function);

    printf("\n--- 2. INITIALIZED DATA SEGMENT (.data: Read-Write: rw-p) ---\n");
    printf("  global_initialized_var Address  : %p (val=%d)\n",
           (void *)&global_initialized_var, global_initialized_var);
    printf("  global_string Address           : %p (val=\"%s\")\n",
           (void *)global_string, global_string);
    printf("  static_initialized_var Address  : %p (val=%d)\n",
           (void *)&static_initialized_var, static_initialized_var);

    printf("\n--- 3. UNINITIALIZED DATA / BSS (.bss: Zero-filled: rw-p) ---\n");
    printf("  global_uninitialized_var Address: %p\n", (void *)&global_uninitialized_var);
    printf("  global_buffer Address           : %p\n", (void *)global_buffer);
    printf("  static_uninitialized_var Address: %p\n", (void *)&static_uninitialized_var);

    printf("\n--- 4. HEAP SEGMENT (Grows UPWARD towards higher addresses) ---\n");
    printf("  heap_var1 (malloc 100 ints)     : %p\n", (void *)heap_var1);
    printf("  heap_var2 (malloc 500 ints)     : %p (Diff: %+ld bytes)\n",
           (void *)heap_var2, (char *)heap_var2 - (char *)heap_var1);

    printf("\n--- 5. MEMORY-MAPPED REGION (mmap / Shared Libraries) ---\n");
    printf("  mmap_region Address             : %p\n", mmap_region);

    printf("\n--- 6. STACK SEGMENT (Grows DOWNWARD towards lower addresses) ---\n");
    printf("  local_var Address (in main)     : %p\n", (void *)&local_var);
    printf("  literal_str Pointer Address     : %p\n", (void *)&literal_str);
    printf("  literal_str Content (.rodata)   : %p\n", (void *)literal_str);
    printf("  Demonstrating Stack Growth Direction:\n");
    recursive_stack_demo(1);

    display_proc_maps();

    free(heap_var1);
    free(heap_var2);
    if (mmap_region != MAP_FAILED) {
        munmap(mmap_region, 4096);
    }

    return EXIT_SUCCESS;
}
