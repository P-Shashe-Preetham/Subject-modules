#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <pthread.h>
#include <semaphore.h>
#include <string.h>

#define BUFFER_SIZE 5
#define TOTAL_ITEMS 15

static int buffer[BUFFER_SIZE];
static int in_idx = 0;
static int out_idx = 0;

static sem_t sem_empty;
static sem_t sem_full;
static pthread_mutex_t buffer_mutex;

static pthread_mutex_t resource_A = PTHREAD_MUTEX_INITIALIZER;
static pthread_mutex_t resource_B = PTHREAD_MUTEX_INITIALIZER;

void *producer_thread(void *arg) {
    long id = (long)arg;
    for (int i = 1; i <= TOTAL_ITEMS; i++) {

        sem_wait(&sem_empty);

        pthread_mutex_lock(&buffer_mutex);

        buffer[in_idx] = i;
        printf("  [Producer %ld] Produced item %2d at buffer index [%d]\n", id, i, in_idx);
        in_idx = (in_idx + 1) % BUFFER_SIZE;

        pthread_mutex_unlock(&buffer_mutex);

        sem_post(&sem_full);

        usleep(30000);
    }
    return NULL;
}

void *consumer_thread(void *arg) {
    long id = (long)arg;
    for (int i = 1; i <= TOTAL_ITEMS; i++) {

        sem_wait(&sem_full);

        pthread_mutex_lock(&buffer_mutex);

        int item = buffer[out_idx];
        printf("    [Consumer %ld] Consumed item %2d from buffer index [%d]\n", id, item, out_idx);
        out_idx = (out_idx + 1) % BUFFER_SIZE;

        pthread_mutex_unlock(&buffer_mutex);

        sem_post(&sem_empty);

        usleep(50000);
    }
    return NULL;
}

void demo_producer_consumer_semaphores(void) {
    printf("\n============================================================\n");
    printf(" [PART 1] Producer-Consumer via POSIX Counting Semaphores\n");
    printf("============================================================\n");
    printf("Buffer Capacity: %d items | Total items to exchange: %d\n\n",
           BUFFER_SIZE, TOTAL_ITEMS);

    sem_init(&sem_empty, 0, BUFFER_SIZE);
    sem_init(&sem_full, 0, 0);
    pthread_mutex_init(&buffer_mutex, NULL);

    pthread_t prod, cons;
    pthread_create(&prod, NULL, producer_thread, (void *)1L);
    pthread_create(&cons, NULL, consumer_thread, (void *)1L);

    pthread_join(prod, NULL);
    pthread_join(cons, NULL);

    sem_destroy(&sem_empty);
    sem_destroy(&sem_full);
    pthread_mutex_destroy(&buffer_mutex);

    printf("\nProducer-Consumer execution completed with 0 race conditions!\n");
    printf("============================================================\n");
}

void *prevented_thread_func(void *arg) {
    long id = (long)arg;
    printf("  [Thread %ld] Requesting Resource A (Ordered first)...\n", id);
    pthread_mutex_lock(&resource_A);
    printf("  [Thread %ld] Acquired Resource A. Requesting Resource B...\n", id);

    pthread_mutex_lock(&resource_B);
    printf("  [Thread %ld] Acquired BOTH Resource A and B! Critical section active.\n", id);
    usleep(50000);

    pthread_mutex_unlock(&resource_B);
    pthread_mutex_unlock(&resource_A);
    printf("  [Thread %ld] Released all resources safely.\n", id);
    return NULL;
}

void demo_deadlock_and_prevention(void) {
    printf("\n============================================================\n");
    printf(" [PART 2] Deadlock Conditions & Prevention Strategy\n");
    printf("============================================================\n");
    printf("The Four Necessary Coffman Conditions for Deadlock:\n");
    printf(" 1. Mutual Exclusion : Only one thread can hold a resource at a time.\n");
    printf(" 2. Hold and Wait    : A thread holds resource A and requests resource B.\n");
    printf(" 3. No Preemption    : Resources cannot be forcibly revoked.\n");
    printf(" 4. Circular Wait    : T1 waits for resource held by T2, while T2 waits for T1.\n\n");

    printf("Prevention Strategy: Hierarchical Resource Ordering\n");
    printf(" - Rule: Impose a global ordering: Resource A (Rank 1) < Resource B (Rank 2).\n");
    printf(" - All threads MUST acquire resources in ascending order of their rank.\n");
    printf(" - This mathematically breaks condition #4 (Circular Wait).\n\n");

    pthread_t t1, t2;
    pthread_create(&t1, NULL, prevented_thread_func, (void *)1L);
    pthread_create(&t2, NULL, prevented_thread_func, (void *)2L);

    pthread_join(t1, NULL);
    pthread_join(t2, NULL);

    printf("\nDeadlock successfully avoided through strict resource ordering!\n");
    printf("============================================================\n");
}

int main(void) {
    printf("============================================================\n");
    printf(" Practical 12: Counting Semaphores & Deadlock Prevention\n");
    printf("============================================================\n");

    demo_producer_consumer_semaphores();
    demo_deadlock_and_prevention();

    return EXIT_SUCCESS;
}
