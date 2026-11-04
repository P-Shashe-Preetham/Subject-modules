#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_COMMANDS 16
#define MAX_ARGS 16

typedef struct {
    char *argv[MAX_ARGS];
    int argc;
    char *input_file;
    char *output_file;
    int is_append;
} CommandNode;

typedef struct {
    CommandNode commands[MAX_COMMANDS];
    int num_commands;
    int is_background;
} Pipeline;

static void init_command(CommandNode *cmd) {
    cmd->argc = 0;
    cmd->input_file = NULL;
    cmd->output_file = NULL;
    cmd->is_append = 0;
    for (int i = 0; i < MAX_ARGS; i++) cmd->argv[i] = NULL;
}

static void free_pipeline(Pipeline *pl) {
    for (int i = 0; i < pl->num_commands; i++) {
        for (int j = 0; j < pl->commands[i].argc; j++) {
            free(pl->commands[i].argv[j]);
        }
        free(pl->commands[i].input_file);
        free(pl->commands[i].output_file);
    }
    pl->num_commands = 0;
}

static int build_pipeline(const char *cmdline, Pipeline *pl) {
    pl->num_commands = 0;
    pl->is_background = 0;

    char *line_copy = strdup(cmdline);

    size_t len = strlen(line_copy);
    while (len > 0 && isspace((unsigned char)line_copy[len - 1])) len--;
    if (len > 0 && line_copy[len - 1] == '&') {
        pl->is_background = 1;
        line_copy[len - 1] = '\0';
    }

    char *saveptr_pipe = NULL;
    char *stage = strtok_r(line_copy, "|", &saveptr_pipe);

    while (stage != NULL && pl->num_commands < MAX_COMMANDS) {
        CommandNode *cmd = &pl->commands[pl->num_commands];
        init_command(cmd);

        char *saveptr_tok = NULL;
        char *token = strtok_r(stage, " \t\r\n", &saveptr_tok);

        while (token != NULL) {
            if (strcmp(token, "<") == 0) {
                token = strtok_r(NULL, " \t\r\n", &saveptr_tok);
                if (token) cmd->input_file = strdup(token);
            } else if (strcmp(token, ">") == 0) {
                token = strtok_r(NULL, " \t\r\n", &saveptr_tok);
                if (token) {
                    cmd->output_file = strdup(token);
                    cmd->is_append = 0;
                }
            } else if (strcmp(token, ">>") == 0) {
                token = strtok_r(NULL, " \t\r\n", &saveptr_tok);
                if (token) {
                    cmd->output_file = strdup(token);
                    cmd->is_append = 1;
                }
            } else {
                if (cmd->argc < MAX_ARGS - 1) {
                    cmd->argv[cmd->argc++] = strdup(token);
                }
            }
            token = strtok_r(NULL, " \t\r\n", &saveptr_tok);
        }
        cmd->argv[cmd->argc] = NULL;
        pl->num_commands++;

        stage = strtok_r(NULL, "|", &saveptr_pipe);
    }

    free(line_copy);
    return pl->num_commands;
}

static void print_pipeline_plan(const Pipeline *pl) {
    printf("--- Execution Plan (%d Stage%s, %s) ---\n",
           pl->num_commands, pl->num_commands > 1 ? "s" : "",
           pl->is_background ? "Background [&]" : "Foreground");

    for (int i = 0; i < pl->num_commands; i++) {
        const CommandNode *cmd = &pl->commands[i];
        printf("  [Stage %d]: ", i + 1);
        for (int a = 0; a < cmd->argc; a++) {
            printf("%s ", cmd->argv[a]);
        }
        if (cmd->input_file) printf("< %s ", cmd->input_file);
        if (cmd->output_file) printf("%s %s ", cmd->is_append ? ">>" : ">", cmd->output_file);

        if (i < pl->num_commands - 1) {
            printf(" ===(PIPE)==> ");
        }
        printf("\n");
    }
    printf("---------------------------------------------------\n");
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 11: Pipeline Data Structures & Execution Planning\n");
    printf("============================================================\n");

    const char *test_pipelines[] = {
        "cat < input.txt | grep -i error | sort >> report.log &",
        "ls -la /usr/include | grep std | wc -l",
        "ps aux | grep root"
    };
    size_t count = sizeof(test_pipelines) / sizeof(test_pipelines[0]);

    for (size_t i = 0; i < count; i++) {
        printf("\nInput Command String: \"%s\"\n", test_pipelines[i]);
        Pipeline pl;
        build_pipeline(test_pipelines[i], &pl);
        print_pipeline_plan(&pl);
        free_pipeline(&pl);
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
