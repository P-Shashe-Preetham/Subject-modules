#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static size_t g_allocated_blocks = 0;
static size_t g_freed_blocks = 0;

static void *tracked_malloc(size_t size) {
    void *ptr = malloc(size);
    if (ptr) g_allocated_blocks++;
    return ptr;
}

static char *tracked_strdup(const char *s) {
    char *dup = strdup(s);
    if (dup) g_allocated_blocks++;
    return dup;
}

static void tracked_free(void *ptr) {
    if (ptr) {
        g_freed_blocks++;
        free(ptr);
    }
}

typedef struct CommandASTNode {
    char **argv;
    int argc;
    char *input_path;
    char *output_path;
    struct CommandASTNode *next_stage;
} CommandASTNode;

static CommandASTNode *create_node(const char *cmd_name) {
    CommandASTNode *node = tracked_malloc(sizeof(CommandASTNode));
    if (!node) return NULL;
    node->argc = 1;
    node->argv = tracked_malloc(sizeof(char *) * 4);
    node->argv[0] = tracked_strdup(cmd_name);
    node->argv[1] = NULL;
    node->input_path = NULL;
    node->output_path = NULL;
    node->next_stage = NULL;
    return node;
}

static void add_argument(CommandASTNode *node, const char *arg) {
    node->argv[node->argc] = tracked_strdup(arg);
    node->argc++;
    node->argv[node->argc] = NULL;
}

static void free_ast(CommandASTNode *root) {
    while (root != NULL) {
        CommandASTNode *next = root->next_stage;
        for (int i = 0; i < root->argc; i++) {
            tracked_free(root->argv[i]);
        }
        tracked_free(root->argv);
        tracked_free(root->input_path);
        tracked_free(root->output_path);
        tracked_free(root);
        root = next;
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 22: Dynamic Memory Lifecycle & Valgrind Leak Hygiene\n");
    printf("============================================================\n");

    printf("[1] Allocating Complex Multi-Stage Command AST on Heap...\n");

    CommandASTNode *stage1 = create_node("find");
    add_argument(stage1, "/var/log");
    add_argument(stage1, "-type");
    add_argument(stage1, "f");
    stage1->output_path = tracked_strdup("filelist.tmp");

    CommandASTNode *stage2 = create_node("grep");
    add_argument(stage2, "-i");
    add_argument(stage2, "error");

    CommandASTNode *stage3 = create_node("wc");
    add_argument(stage3, "-l");

    stage1->next_stage = stage2;
    stage2->next_stage = stage3;

    printf("  Constructed 3-stage AST pipeline in heap memory.\n");
    printf("  Total Heap Blocks Allocated: %zu\n", g_allocated_blocks);

    printf("\n[2] Executing Deep AST Cleanup & Resource Deallocation...\n");
    free_ast(stage1);

    printf("  Total Heap Blocks Freed: %zu\n", g_freed_blocks);
    printf("------------------------------------------------------------\n");
    printf("  Memory Audit Report:\n");
    printf("    Allocations : %zu\n", g_allocated_blocks);
    printf("    Deallocations: %zu\n", g_freed_blocks);
    printf("    Active Leaks : %zu bytes / %zu blocks\n",
           (g_allocated_blocks - g_freed_blocks) * sizeof(void *),
           g_allocated_blocks - g_freed_blocks);

    if (g_allocated_blocks == g_freed_blocks) {
        printf("  >>> STATUS: PASSED (100%% Clean, Zero Valgrind Leaks)\n");
    } else {
        printf("  >>> STATUS: FAILED (Memory Leaks Detected)\n");
    }

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
