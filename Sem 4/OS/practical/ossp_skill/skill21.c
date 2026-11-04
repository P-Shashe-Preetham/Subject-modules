#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef enum {
    ERR_NONE = 0,
    ERR_UNCLOSED_QUOTE,
    ERR_LEADING_PIPE,
    ERR_TRAILING_PIPE,
    ERR_CONSECUTIVE_PIPES,
    ERR_MISSING_REDIR_TARGET
} SyntaxErrorCode;

static const char *get_error_message(SyntaxErrorCode code) {
    switch (code) {
        case ERR_NONE:                 return "Valid Syntax";
        case ERR_UNCLOSED_QUOTE:        return "Syntax error: unclosed quote detected";
        case ERR_LEADING_PIPE:          return "Syntax error near unexpected token '|' (leading pipe)";
        case ERR_TRAILING_PIPE:         return "Syntax error: pipe '|' requires downstream command";
        case ERR_CONSECUTIVE_PIPES:     return "Syntax error near unexpected token '||'";
        case ERR_MISSING_REDIR_TARGET:  return "Syntax error near unexpected token 'newline' (missing redirection file)";
        default:                       return "Unknown syntax error";
    }
}

static SyntaxErrorCode validate_command_line(const char *line) {
    size_t len = strlen(line);
    size_t i = 0;

    char quote_char = '\0';
    for (size_t k = 0; k < len; k++) {
        if (line[k] == '\'' || line[k] == '"') {
            if (quote_char == '\0') {
                quote_char = line[k];
            } else if (quote_char == line[k]) {
                quote_char = '\0';
            }
        }
    }
    if (quote_char != '\0') {
        return ERR_UNCLOSED_QUOTE;
    }

    while (i < len && isspace((unsigned char)line[i])) i++;
    if (i >= len) return ERR_NONE;

    if (line[i] == '|') {
        return ERR_LEADING_PIPE;
    }

    for (size_t k = 0; k < len; k++) {
        if (line[k] == '|') {
            size_t next = k + 1;
            while (next < len && isspace((unsigned char)line[next])) next++;
            if (next >= len) {
                return ERR_TRAILING_PIPE;
            }
            if (line[next] == '|') {
                return ERR_CONSECUTIVE_PIPES;
            }
        } else if (line[k] == '<' || line[k] == '>') {
            size_t next = k + 1;
            if (line[k] == '>' && next < len && line[next] == '>') next++;
            while (next < len && isspace((unsigned char)line[next])) next++;
            if (next >= len || line[next] == '|' || line[next] == '<' || line[next] == '>') {
                return ERR_MISSING_REDIR_TARGET;
            }
        }
    }

    return ERR_NONE;
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 21: Syntax Error Handling & Graceful Loop Recovery\n");
    printf("============================================================\n");

    const char *test_scenarios[] = {
        "ls -la /usr/include",
        "echo \"Unclosed string literal",
        "| grep something",
        "cat file.txt |",
        "ps aux || grep root",
        "grep error log.txt >",
        "cat < input.txt | sort > out.txt"
    };
    size_t count = sizeof(test_scenarios) / sizeof(test_scenarios[0]);

    for (size_t i = 0; i < count; i++) {
        printf("\n[Scenario %zu] Input: \"%s\"\n", i + 1, test_scenarios[i]);
        SyntaxErrorCode code = validate_command_line(test_scenarios[i]);

        if (code == ERR_NONE) {
            printf("  >>> Result: [SUCCESS] Syntax valid. Proceeding to execution pipeline.\n");
        } else {
            fprintf(stderr, "  >>> Result: [RECOVERED] %s\n", get_error_message(code));
            printf("  [Shell State] Gracefully recovered. Prompt ready for next command.\n");
        }
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
