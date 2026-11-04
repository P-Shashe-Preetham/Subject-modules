#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef enum {
    TOKEN_WORD,
    TOKEN_PIPE,
    TOKEN_REDIR_IN,
    TOKEN_REDIR_OUT,
    TOKEN_REDIR_APPEND,
    TOKEN_BACKGROUND,
    TOKEN_END
} TokenType;

typedef struct {
    TokenType type;
    char *value;
} Token;

typedef struct {
    Token *tokens;
    size_t count;
    size_t capacity;
} TokenStream;

static const char *token_type_name(TokenType type) {
    switch (type) {
        case TOKEN_WORD:         return "WORD";
        case TOKEN_PIPE:         return "PIPE (|)";
        case TOKEN_REDIR_IN:     return "REDIR_IN (<)";
        case TOKEN_REDIR_OUT:    return "REDIR_OUT (>)";
        case TOKEN_REDIR_APPEND: return "REDIR_APPEND (>>)";
        case TOKEN_BACKGROUND:   return "BACKGROUND (&)";
        case TOKEN_END:          return "END_OF_INPUT";
        default:                 return "UNKNOWN";
    }
}

TokenStream *token_stream_init(void) {
    TokenStream *ts = malloc(sizeof(TokenStream));
    if (!ts) return NULL;
    ts->count = 0;
    ts->capacity = 16;
    ts->tokens = malloc(ts->capacity * sizeof(Token));
    return ts;
}

void token_stream_add(TokenStream *ts, TokenType type, const char *val) {
    if (ts->count >= ts->capacity) {
        ts->capacity *= 2;
        ts->tokens = realloc(ts->tokens, ts->capacity * sizeof(Token));
    }
    ts->tokens[ts->count].type = type;
    ts->tokens[ts->count].value = val ? strdup(val) : NULL;
    ts->count++;
}

void token_stream_free(TokenStream *ts) {
    if (!ts) return;
    for (size_t i = 0; i < ts->count; i++) {
        free(ts->tokens[i].value);
    }
    free(ts->tokens);
    free(ts);
}

TokenStream *tokenize(const char *input) {
    TokenStream *ts = token_stream_init();
    size_t i = 0;
    size_t len = strlen(input);

    while (i < len) {
        while (i < len && isspace((unsigned char)input[i])) i++;
        if (i >= len) break;

        char c = input[i];
        if (c == '|') {
            token_stream_add(ts, TOKEN_PIPE, "|");
            i++;
        } else if (c == '<') {
            token_stream_add(ts, TOKEN_REDIR_IN, "<");
            i++;
        } else if (c == '>') {
            if (i + 1 < len && input[i + 1] == '>') {
                token_stream_add(ts, TOKEN_REDIR_APPEND, ">>");
                i += 2;
            } else {
                token_stream_add(ts, TOKEN_REDIR_OUT, ">");
                i++;
            }
        } else if (c == '&') {
            token_stream_add(ts, TOKEN_BACKGROUND, "&");
            i++;
        } else {

            size_t start = i;
            while (i < len && !isspace((unsigned char)input[i]) &&
                   input[i] != '|' && input[i] != '<' &&
                   input[i] != '>' && input[i] != '&') {
                i++;
            }
            size_t word_len = i - start;
            char *buf = malloc(word_len + 1);
            strncpy(buf, &input[start], word_len);
            buf[word_len] = '\0';
            token_stream_add(ts, TOKEN_WORD, buf);
            free(buf);
        }
    }
    token_stream_add(ts, TOKEN_END, NULL);
    return ts;
}

int validate_syntax(const TokenStream *ts) {
    if (!ts || ts->count == 0) return 0;
    if (ts->tokens[0].type == TOKEN_PIPE) {
        printf("  [SYNTAX ERROR] Command cannot start with a pipe '|'\n");
        return -1;
    }
    for (size_t i = 0; i < ts->count - 1; i++) {
        TokenType curr = ts->tokens[i].type;
        TokenType next = ts->tokens[i + 1].type;

        if (curr == TOKEN_PIPE && next == TOKEN_PIPE) {
            printf("  [SYNTAX ERROR] Consecutive pipes '||' are invalid\n");
            return -1;
        }
        if ((curr == TOKEN_REDIR_IN || curr == TOKEN_REDIR_OUT || curr == TOKEN_REDIR_APPEND) &&
            next != TOKEN_WORD) {
            printf("  [SYNTAX ERROR] Redirection operator requires a target filename\n");
            return -1;
        }
    }
    return 0;
}

void print_token_stream(const TokenStream *ts) {
    printf("  --- Tokens (%zu) ---\n", ts->count);
    for (size_t i = 0; i < ts->count; i++) {
        printf("    [%02zu] Type: %-18s Value: \"%s\"\n",
               i, token_type_name(ts->tokens[i].type),
               ts->tokens[i].value ? ts->tokens[i].value : "(null)");
    }
}

int main(void) {
    printf("============================================================\n");
    printf(" Skill 04: Token Stream Lexer & Syntax Validator\n");
    printf("============================================================\n");

    const char *test_cases[] = {
        "ls -la /var/log | grep error > /tmp/errors.txt &",
        "cat < input.txt | sort >> results.log",
        "ls | | grep test",
        "cat >"
    };
    size_t num_tests = sizeof(test_cases) / sizeof(test_cases[0]);

    for (size_t i = 0; i < num_tests; i++) {
        printf("\nTest Case %zu: \"%s\"\n", i + 1, test_cases[i]);
        TokenStream *ts = tokenize(test_cases[i]);
        print_token_stream(ts);

        if (validate_syntax(ts) == 0) {
            printf("  >>> Status: SYNTAX VALID\n");
        } else {
            printf("  >>> Status: SYNTAX INVALID\n");
        }
        token_stream_free(ts);
    }

    printf("\n============================================================\n");
    return EXIT_SUCCESS;
}
