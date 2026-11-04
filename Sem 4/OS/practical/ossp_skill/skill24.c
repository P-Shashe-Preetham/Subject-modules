#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <limits.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <ctype.h>

#define MAX_LINE 1024
#define MAX_ARGS 32
#define MAX_STAGES 8

static char g_oldpwd[PATH_MAX] = {0};

static void sigint_handler(int sig) {
    (void)sig;
    ssize_t ret = write(STDOUT_FILENO, "\n[SIGINT Caught] ossp_shell$ ", 30);
    (void)ret;
}

static char *trim_whitespace(char *str) {
    while (isspace((unsigned char)*str)) str++;
    if (*str == 0) return str;
    char *end = str + strlen(str) - 1;
    while (end > str && isspace((unsigned char)*end)) end--;
    end[1] = '\0';
    return str;
}

static int execute_builtin(int argc, char **argv) {
    if (argc == 0 || !argv[0]) return 0;

    if (strcmp(argv[0], "exit") == 0 || strcmp(argv[0], "quit") == 0) {
        printf("[Shell Exiting] Goodbye!\n");
        exit(0);
    } else if (strcmp(argv[0], "pwd") == 0) {
        char cwd[PATH_MAX];
        if (getcwd(cwd, sizeof(cwd))) printf("%s\n", cwd);
        return 1;
    } else if (strcmp(argv[0], "cd") == 0) {
        char current_cwd[PATH_MAX];
        if (!getcwd(current_cwd, sizeof(current_cwd))) {
            perror("getcwd failed");
            return 1;
        }
        const char *target = (argc > 1) ? argv[1] : getenv("HOME");
        if (target && strcmp(target, "-") == 0) {
            if (g_oldpwd[0] != '\0') target = g_oldpwd;
            else { fprintf(stderr, "cd: OLDPWD not set\n"); return 1; }
        }
        if (chdir(target) == 0) {
            snprintf(g_oldpwd, sizeof(g_oldpwd), "%s", current_cwd);
        } else {
            perror("cd failed");
        }
        return 1;
    } else if (strcmp(argv[0], "export") == 0) {
        if (argc > 1) {
            char *eq = strchr(argv[1], '=');
            if (eq) {
                *eq = '\0';
                setenv(argv[1], eq + 1, 1);
            }
        }
        return 1;
    } else if (strcmp(argv[0], "help") == 0) {
        printf("OSSP Mini-Shell Built-in Commands:\n");
        printf("  cd [path]       - Change current working directory\n");
        printf("  pwd             - Print current working directory\n");
        printf("  export KEY=VAL  - Set environment variable\n");
        printf("  help            - Display help summary\n");
        printf("  exit            - Terminate shell session\n");
        return 1;
    }
    return 0;
}

static void execute_stage(char *cmd_str, int in_fd, int out_fd) {
    char *argv[MAX_ARGS];
    int argc = 0;
    char *input_file = NULL;
    char *output_file = NULL;
    int append = 0;

    char *saveptr;
    char *tok = strtok_r(cmd_str, " \t\r\n", &saveptr);
    while (tok && argc < MAX_ARGS - 1) {
        if (strcmp(tok, "<") == 0) {
            input_file = strtok_r(NULL, " \t\r\n", &saveptr);
        } else if (strcmp(tok, ">") == 0) {
            output_file = strtok_r(NULL, " \t\r\n", &saveptr);
            append = 0;
        } else if (strcmp(tok, ">>") == 0) {
            output_file = strtok_r(NULL, " \t\r\n", &saveptr);
            append = 1;
        } else {
            argv[argc++] = tok;
        }
        tok = strtok_r(NULL, " \t\r\n", &saveptr);
    }
    argv[argc] = NULL;
    if (argc == 0) exit(0);

    if (in_fd != STDIN_FILENO) {
        dup2(in_fd, STDIN_FILENO);
        close(in_fd);
    }
    if (out_fd != STDOUT_FILENO) {
        dup2(out_fd, STDOUT_FILENO);
        close(out_fd);
    }

    if (input_file) {
        int fd = open(input_file, O_RDONLY);
        if (fd < 0) { perror("open input failed"); exit(1); }
        dup2(fd, STDIN_FILENO);
        close(fd);
    }
    if (output_file) {
        int flags = O_WRONLY | O_CREAT | (append ? O_APPEND : O_TRUNC);
        int fd = open(output_file, flags, 0644);
        if (fd < 0) { perror("open output failed"); exit(1); }
        dup2(fd, STDOUT_FILENO);
        close(fd);
    }

    execvp(argv[0], argv);
    perror("execvp failed");
    exit(127);
}

static void execute_line(char *line) {
    char *trimmed = trim_whitespace(line);
    if (strlen(trimmed) == 0) return;

    int is_bg = 0;
    size_t len = strlen(trimmed);
    if (len > 0 && trimmed[len - 1] == '&') {
        is_bg = 1;
        trimmed[len - 1] = '\0';
        trimmed = trim_whitespace(trimmed);
    }

    if (!strchr(trimmed, '|')) {
        char copy[MAX_LINE];
        strncpy(copy, trimmed, sizeof(copy) - 1);
        copy[sizeof(copy) - 1] = '\0';

        char *argv[MAX_ARGS];
        int argc = 0;
        char *tok = strtok(copy, " \t\r\n");
        while (tok && argc < MAX_ARGS - 1) {
            argv[argc++] = tok;
            tok = strtok(NULL, " \t\r\n");
        }
        argv[argc] = NULL;

        if (execute_builtin(argc, argv)) {
            return;
        }
    }

    char *stages[MAX_STAGES];
    int num_stages = 0;
    char *saveptr;
    char *st = strtok_r(trimmed, "|", &saveptr);
    while (st && num_stages < MAX_STAGES) {
        stages[num_stages++] = st;
        st = strtok_r(NULL, "|", &saveptr);
    }

    int pipefds[2 * (MAX_STAGES - 1)];
    for (int i = 0; i < num_stages - 1; i++) {
        if (pipe(pipefds + i * 2) < 0) {
            perror("pipe failed");
            return;
        }
    }

    pid_t pids[MAX_STAGES];
    for (int i = 0; i < num_stages; i++) {
        pids[i] = fork();
        if (pids[i] == 0) {
            int in_fd = (i == 0) ? STDIN_FILENO : pipefds[(i - 1) * 2];
            int out_fd = (i == num_stages - 1) ? STDOUT_FILENO : pipefds[i * 2 + 1];

            for (int k = 0; k < 2 * (num_stages - 1); k++) {
                if (pipefds[k] != in_fd && pipefds[k] != out_fd) {
                    close(pipefds[k]);
                }
            }
            execute_stage(stages[i], in_fd, out_fd);
        }
    }

    for (int i = 0; i < 2 * (num_stages - 1); i++) {
        close(pipefds[i]);
    }

    if (!is_bg) {
        for (int i = 0; i < num_stages; i++) {
            waitpid(pids[i], NULL, 0);
        }
    } else {
        printf("[Background Job Started] PID %d\n", pids[num_stages - 1]);
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 24: Integrated Standalone Mini-Shell Architecture\n");
    printf("============================================================\n");

    struct sigaction sa;
    sa.sa_handler = sigint_handler;
    sigemptyset(&sa.sa_mask);
    sa.sa_flags = SA_RESTART;
    sigaction(SIGINT, &sa, NULL);

    if (isatty(STDIN_FILENO)) {
        char line[MAX_LINE];
        while (1) {
            printf("ossp_shell$ ");
            fflush(stdout);
            if (!fgets(line, sizeof(line), stdin)) break;
            execute_line(line);
        }
    } else {

        const char *demo_commands[] = {
            "help",
            "pwd",
            "export DEMO_VAR=ActiveShell",
            "echo Shell demonstration in progress...",
            "ls -d /usr | grep usr",
            "uname -s",
            "exit"
        };
        size_t n = sizeof(demo_commands) / sizeof(demo_commands[0]);
        for (size_t i = 0; i < n; i++) {
            printf("ossp_shell$ %s\n", demo_commands[i]);
            char buf[MAX_LINE];
            strncpy(buf, demo_commands[i], sizeof(buf) - 1);
            buf[sizeof(buf) - 1] = '\0';
            execute_line(buf);
        }
    }

    printf("============================================================\n");
    return EXIT_SUCCESS;
}
