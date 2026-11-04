#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char **entries;
    size_t count;
    size_t capacity;
    int nav_index;
} HistoryBuffer;

HistoryBuffer *history_init(size_t initial_capacity) {
    HistoryBuffer *hb = malloc(sizeof(HistoryBuffer));
    if (!hb) return NULL;
    hb->count = 0;
    hb->capacity = initial_capacity > 0 ? initial_capacity : 4;
    hb->nav_index = -1;
    hb->entries = malloc(hb->capacity * sizeof(char *));
    if (!hb->entries) {
        free(hb);
        return NULL;
    }
    return hb;
}

int history_add(HistoryBuffer *hb, const char *command) {
    if (!hb || !command || strlen(command) == 0) return -1;

    if (hb->count >= hb->capacity) {
        size_t new_cap = hb->capacity * 2;
        char **new_entries = realloc(hb->entries, new_cap * sizeof(char *));
        if (!new_entries) {
            perror("realloc failed");
            return -1;
        }
        hb->entries = new_entries;
        printf("[Buffer Resize] Capacity doubled from %zu to %zu entries.\n",
               hb->capacity, new_cap);
        hb->capacity = new_cap;
    }

    hb->entries[hb->count] = strdup(command);
    if (!hb->entries[hb->count]) return -1;
    hb->count++;
    hb->nav_index = (int)hb->count;
    return 0;
}

const char *history_prev(HistoryBuffer *hb) {
    if (!hb || hb->count == 0) return NULL;
    if (hb->nav_index > 0) {
        hb->nav_index--;
    }
    return hb->entries[hb->nav_index];
}

const char *history_next(HistoryBuffer *hb) {
    if (!hb || hb->count == 0) return NULL;
    if (hb->nav_index < (int)hb->count - 1) {
        hb->nav_index++;
        return hb->entries[hb->nav_index];
    } else {
        hb->nav_index = (int)hb->count;
        return "";
    }
}

void history_print(const HistoryBuffer *hb) {
    if (!hb) return;
    printf("--- Command History Table (%zu / %zu entries) ---\n",
           hb->count, hb->capacity);
    for (size_t i = 0; i < hb->count; i++) {
        printf("  [%zu] %s\n", i + 1, hb->entries[i]);
    }
    printf("---------------------------------------------------\n");
}

void history_free(HistoryBuffer *hb) {
    if (!hb) return;
    for (size_t i = 0; i < hb->count; i++) {
        free(hb->entries[i]);
    }
    free(hb->entries);
    free(hb);
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 03: Dynamic Memory Buffer & Command History Recall\n");
    printf("============================================================\n");

    HistoryBuffer *history = history_init(2);
    if (!history) {
        fprintf(stderr, "Failed to initialize history buffer.\n");
        return EXIT_FAILURE;
    }

    printf("[1] Appending Commands to History:\n");
    history_add(history, "ls -la /home");
    history_add(history, "git status");

    history_add(history, "make clean && make");
    history_add(history, "gcc -Wall skill03.c -o skill03");

    history_add(history, "valgrind --leak-check=full ./skill03");

    history_print(history);

    printf("\n[2] Testing History Navigation (Arrow Key Recall Emulation):\n");
    printf("  Navigating Back (Previous [Up Arrow]):\n");
    printf("    Recall: \"%s\"\n", history_prev(history));
    printf("    Recall: \"%s\"\n", history_prev(history));
    printf("    Recall: \"%s\"\n", history_prev(history));

    printf("  Navigating Forward (Next [Down Arrow]):\n");
    printf("    Recall: \"%s\"\n", history_next(history));
    printf("    Recall: \"%s\"\n", history_next(history));
    printf("    Recall: \"%s\" (cleared line)\n", history_next(history));

    printf("\n[3] Releasing All Dynamically Allocated Memory...\n");
    history_free(history);
    printf("  Successfully released all nodes. Zero memory leaks.\n");
    printf("============================================================\n");

    return EXIT_SUCCESS;
}
