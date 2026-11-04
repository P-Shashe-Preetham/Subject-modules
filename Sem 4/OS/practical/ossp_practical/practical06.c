#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <signal.h>
#include <errno.h>
#include <ctype.h>
#include <sys/wait.h>

#define SERVER_FIFO "/tmp/ossp_server_fifo"
#define CLIENT_FIFO_TMPL "/tmp/ossp_client_%d_fifo"
#define BUFFER_SIZE 256

typedef struct {
    pid_t client_pid;
    char text[128];
} RequestMessage;

typedef struct {
    char reply[128];
} ResponseMessage;

static volatile sig_atomic_t sigint_count = 0;
static volatile sig_atomic_t sigterm_received = 0;
static volatile sig_atomic_t sigusr1_received = 0;

void posix_signal_handler(int sig) {
    if (sig == SIGINT) {
        sigint_count++;
        const char msg[] = "\n [Caught SIGINT (Ctrl+C)] Graceful signal handler invoked!\n";
        if (write(STDOUT_FILENO, msg, sizeof(msg) - 1) < 0) {}
    } else if (sig == SIGTERM) {
        sigterm_received = 1;
        const char msg[] = "\n [Caught SIGTERM] Termination request received!\n";
        if (write(STDOUT_FILENO, msg, sizeof(msg) - 1) < 0) {}
    } else if (sig == SIGUSR1) {
        sigusr1_received = 1;
        const char msg[] = "\n [Caught SIGUSR1] User-defined asynchronous event handled!\n";
        if (write(STDOUT_FILENO, msg, sizeof(msg) - 1) < 0) {}
    }
}

void setup_signals(void) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_handler = posix_signal_handler;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_RESTART;

    sigaction(SIGINT, &sa, NULL);
    sigaction(SIGTERM, &sa, NULL);
    sigaction(SIGUSR1, &sa, NULL);

    printf("[Signals] Registered POSIX signal handlers for SIGINT, SIGTERM, SIGUSR1.\n");
}

void demo_fifo_client_server(void) {
    printf("\n============================================================\n");
    printf(" [PART 2] Named Pipe (FIFO) Multi-Client Server Communication\n");
    printf("============================================================\n");

    unlink(SERVER_FIFO);

    if (mkfifo(SERVER_FIFO, 0666) == -1 && errno != EEXIST) {
        perror("mkfifo(server)");
        return;
    }
    printf("Created Server FIFO: %s\n", SERVER_FIFO);

    pid_t server_pid = fork();
    if (server_pid < 0) {
        perror("fork(server)");
        unlink(SERVER_FIFO);
        return;
    }

    if (server_pid == 0) {

        printf("[Server PID %d] Server started. Listening for client requests...\n", getpid());

        int server_fd = open(SERVER_FIFO, O_RDONLY);
        int dummy_fd = open(SERVER_FIFO, O_WRONLY);

        int requests_handled = 0;
        RequestMessage req;

        while (requests_handled < 3) {
            ssize_t n = read(server_fd, &req, sizeof(req));
            if (n > 0) {
                requests_handled++;
                printf("[Server] Received from Client PID %d: \"%s\"\n", req.client_pid, req.text);

                ResponseMessage res;
                for (size_t i = 0; i < strlen(req.text); i++) {
                    res.reply[i] = toupper((unsigned char)req.text[i]);
                }
                res.reply[strlen(req.text)] = '\0';

                char client_fifo[64];
                snprintf(client_fifo, sizeof(client_fifo), CLIENT_FIFO_TMPL, req.client_pid);

                int client_fd = open(client_fifo, O_WRONLY);
                if (client_fd >= 0) {
                    if (write(client_fd, &res, sizeof(res)) < 0) {}
                    close(client_fd);
                    printf("[Server] Sent response to Client %d: \"%s\"\n", req.client_pid, res.reply);
                }
            }
        }

        close(server_fd);
        close(dummy_fd);
        unlink(SERVER_FIFO);
        printf("[Server] Finished processing 3 requests. Exiting.\n");
        exit(EXIT_SUCCESS);
    } else {

        usleep(100000);

        const char *sample_messages[3] = {
            "hello from client alpha",
            "operating systems fifo ipc",
            "signals and fifos working concurrently"
        };

        pid_t client_pids[3];

        for (int i = 0; i < 3; i++) {
            client_pids[i] = fork();
            if (client_pids[i] == 0) {

                pid_t my_pid = getpid();
                char client_fifo[64];
                snprintf(client_fifo, sizeof(client_fifo), CLIENT_FIFO_TMPL, my_pid);

                unlink(client_fifo);
                mkfifo(client_fifo, 0666);

                RequestMessage req;
                req.client_pid = my_pid;
                strncpy(req.text, sample_messages[i], sizeof(req.text) - 1);

                int s_fd = open(SERVER_FIFO, O_WRONLY);
                if (s_fd >= 0) {
                    if (write(s_fd, &req, sizeof(req)) < 0) {}
                    close(s_fd);
                }

                int c_fd = open(client_fifo, O_RDONLY);
                ResponseMessage res;
                if (c_fd >= 0) {
                    if (read(c_fd, &res, sizeof(res)) < 0) {}
                    close(c_fd);
                    printf("  >>> [Client %d] Response Received: \"%s\"\n", my_pid, res.reply);
                }

                unlink(client_fifo);
                exit(EXIT_SUCCESS);
            }
        }

        for (int i = 0; i < 3; i++) {
            waitpid(client_pids[i], NULL, 0);
        }
        waitpid(server_pid, NULL, 0);

        printf("\nAll clients and server synchronized and finished.\n");
        printf("============================================================\n");
    }
}

int main(int argc, char *argv[]) {
    printf("============================================================\n");
    printf(" Practical 06: Named Pipes (FIFOs) & POSIX Signals\n");
    printf("============================================================\n");

    setup_signals();

    if (argc > 1 && strcmp(argv[1], "--signals") == 0) {
        printf("\n[Signal Monitor Mode] Process PID: %d\n", getpid());
        printf("Send signals from another terminal using:\n");
        printf("  kill -SIGUSR1 %d\n", getpid());
        printf("  kill -SIGTERM %d\n", getpid());
        printf("Or press Ctrl+C for SIGINT.\n");
        printf("Running loop for 10 seconds...\n");

        for (int i = 0; i < 10; i++) {
            sleep(1);
            if (sigterm_received) {
                printf("Terminating due to SIGTERM.\n");
                break;
            }
        }
        return EXIT_SUCCESS;
    }

    demo_fifo_client_server();

    printf("\n[Testing Internal Signal Emission]: Sending SIGUSR1 to self (PID %d)...\n", getpid());
    raise(SIGUSR1);

    printf("Practical 06 Execution Complete.\n");
    return EXIT_SUCCESS;
}
