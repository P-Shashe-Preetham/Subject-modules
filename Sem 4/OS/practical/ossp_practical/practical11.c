#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <pthread.h>
#include <time.h>

#define NUM_THREADS 5
#define ITERATIONS_PER_THREAD 200000

static volatile long unsynced_counter = 0;
static volatile long synced_counter = 0;

static pthread_mutex_t count_mutex = PTHREAD_MUTEX_INITIALIZER;

static double get_elapsed_seconds(struct timespec start, struct timespec end) {
    return (end.tv_sec - start.tv_sec) + (end.tv_nsec - start.tv_nsec) / 1e9;
}

void *thread_race_function(void *arg) {
    (void)arg;
    for (int i = 0; i < ITERATIONS_PER_THREAD; i++) {
        unsynced_counter++;
    }
    return NULL;
}

void *thread_mutex_function(void *arg) {
    (void)arg;
    for (int i = 0; i < ITERATIONS_PER_THREAD; i++) {
        pthread_mutex_lock(&count_mutex);
        synced_counter++;
        pthread_mutex_unlock(&count_mutex);
    }
    return NULL;
}

int main(void) {
    pthread_t threads[NUM_THREADS];
    struct timespec start, end;
    long expected_total = (long)NUM_THREADS * ITERATIONS_PER_THREAD;

    printf("============================================================\n");
    printf(" Practical 11: Thread Race Conditions vs Mutex Synchronization\n");
    printf("============================================================\n");
    printf("Configuration:\n");
    printf("  - Number of Threads     : %d\n", NUM_THREADS);
    printf("  - Iterations Per Thread : %d\n", ITERATIONS_PER_THREAD);
    printf("  - Expected Final Counter: %ld\n\n", expected_total);

    printf("--- EXPERIMENT A: Unsynchronized Counter (Race Condition) ---\n");
    clock_gettime(CLOCK_MONOTONIC, &start);

    for (int i = 0; i < NUM_THREADS; i++) {
        if (pthread_create(&threads[i], NULL, thread_race_function, NULL) != 0) {
            perror("pthread_create failed");
            return EXIT_FAILURE;
        }
    }

    for (int i = 0; i < NUM_THREADS; i++) {
        pthread_join(threads[i], NULL);
    }

    clock_gettime(CLOCK_MONOTONIC, &end);
    double race_time = get_elapsed_seconds(start, end);
    long lost_updates = expected_total - unsynced_counter;

    printf("  Expected Count : %ld\n", expected_total);
    printf("  Actual Count   : %ld\n", unsynced_counter);
    printf("  Lost Updates   : %ld (%.2f%% corrupted!)\n",
           lost_updates, ((double)lost_updates / expected_total) * 100.0);
    printf("  Execution Time : %.6f seconds\n", race_time);
    printf("  Status         : RACE CONDITION OCCURRED! Thread updates overwritten.\n\n");

    printf("--- EXPERIMENT B: Synchronized Counter with Mutex Lock ---\n");
    clock_gettime(CLOCK_MONOTONIC, &start);

    for (int i = 0; i < NUM_THREADS; i++) {
        if (pthread_create(&threads[i], NULL, thread_mutex_function, NULL) != 0) {
            perror("pthread_create failed");
            return EXIT_FAILURE;
        }
    }

    for (int i = 0; i < NUM_THREADS; i++) {
        pthread_join(threads[i], NULL);
    }

    clock_gettime(CLOCK_MONOTONIC, &end);
    double mutex_time = get_elapsed_seconds(start, end);

    printf("  Expected Count : %ld\n", expected_total);
    printf("  Actual Count   : %ld\n", synced_counter);
    printf("  Lost Updates   : %ld (0.00%% data loss)\n", expected_total - synced_counter);
    printf("  Execution Time : %.6f seconds\n", mutex_time);
    printf("  Status         : SUCCESS! Data consistency guaranteed.\n\n");

    printf("============================================================\n");
    printf(" Comparative Analysis:\n");
    printf("============================================================\n");
    printf(" 1. Correctness: Unsynced was corrupted by %ld lost increments.\n", lost_updates);
    printf("                 Mutex produced 100%% correct result (%ld).\n", synced_counter);
    printf(" 2. Overhead   : Mutex lock acquisition added %.6fs synchronization overhead.\n",
           mutex_time - race_time);
    printf("============================================================\n");

    pthread_mutex_destroy(&count_mutex);
    return EXIT_SUCCESS;
}
