#include <stdio.h>

int main() {
    int n, i, j;
    int p[20], bt[20], priority[20], wt[20], tat[20];
    int temp;
    float total_wt = 0, total_tat = 0;

    printf("===================================================\n");
    printf("   Priority Scheduling Algorithm (Non-Preemptive)\n");
    printf("   (Note: Lower priority number indicates higher priority)\n");
    printf("===================================================\n");

    printf("Enter number of processes: ");
    if (scanf("%d", &n) != 1 || n <= 0) {
        printf("Invalid number of processes.\n");
        return 1;
    }

    printf("\nEnter burst time and priority for each process:\n");
    for (i = 0; i < n; i++) {
        p[i] = i + 1;
        printf("P%d Burst Time: ", p[i]);
        scanf("%d", &bt[i]);
        printf("P%d Priority  : ", p[i]);
        scanf("%d", &priority[i]);
    }

    for (i = 0; i < n - 1; i++) {
        for (j = i + 1; j < n; j++) {
            if (priority[i] > priority[j]) {

                temp = priority[i];
                priority[i] = priority[j];
                priority[j] = temp;

                temp = bt[i];
                bt[i] = bt[j];
                bt[j] = temp;

                temp = p[i];
                p[i] = p[j];
                p[j] = temp;
            }
        }
    }

    wt[0] = 0;
    for (i = 1; i < n; i++) {
        wt[i] = wt[i - 1] + bt[i - 1];
    }

    for (i = 0; i < n; i++) {
        tat[i] = wt[i] + bt[i];
        total_wt += wt[i];
        total_tat += tat[i];
    }

    printf("\n--- Schedule Table (Sorted by Priority) ---\n");
    printf("Process\tBurst Time\tPriority\tWaiting Time\tTurnaround Time\n");
    for (i = 0; i < n; i++) {
        printf("P%d\t%d\t\t%d\t\t%d\t\t%d\n",
               p[i], bt[i], priority[i], wt[i], tat[i]);
    }

    printf("\nAverage Waiting Time    : %.2f\n", total_wt / n);
    printf("Average Turnaround Time : %.2f\n", total_tat / n);

    return 0;
}
