// The little C code that is ours. Tree-sitter's functions often answer pointers to its own memory. These copy what is
// behind them into buffers that Blood owns, so that iv needs no pointers.
#include <stdlib.h>
#include <string.h>
#include "../vendor/tree-sitter/include/tree_sitter/api.h"

// The same as `Capture` in query.blood.
typedef struct {
    uint32_t match;    // Captures of one match have the same number.
    uint32_t pattern;  // Which pattern of the query matched.
    uint32_t name;     // The number of the capture's name.
    uint32_t start;
    uint32_t end;
} Capture;

// Starts a search in the part of the text from `start` up to `end`.
void iv_search(TSQueryCursor *cursor, const TSQuery *query, const TSTree *tree, uint32_t start, uint32_t end) {
    ts_query_cursor_set_byte_range(cursor, start, end);
    ts_query_cursor_exec(cursor, query, ts_tree_root_node(tree));
}

// Writes the captures of the next match, and answers how many it has, or -1 if there is no match left. Captures for
// which there is no room are left out.
int32_t iv_next_match(TSQueryCursor *cursor, Capture *captures, size_t room) {
    TSQueryMatch match;
    if (!ts_query_cursor_next_match(cursor, &match)) return -1;
    uint32_t count = match.capture_count < room ? match.capture_count : (uint32_t)room;
    for (uint32_t i = 0; i < count; i++) {
        TSQueryCapture capture = match.captures[i];
        captures[i] = (Capture){
            .match = match.id, .pattern = match.pattern_index, .name = capture.index,
            .start = ts_node_start_byte(capture.node), .end = ts_node_end_byte(capture.node),
        };
    }
    return (int32_t)count;
}

// Copies as much of a text as there is room for, and answers how long it is.
static uint32_t copy(const char *text, uint32_t length, uint8_t *out, size_t room) {
    memcpy(out, text, length < room ? length : room);
    return length;
}

uint32_t iv_capture_name(const TSQuery *query, uint32_t number, uint8_t *out, size_t room) {
    uint32_t length;
    const char *name = ts_query_capture_name_for_id(query, number, &length);
    return copy(name, length, out, room);
}

uint32_t iv_query_text(const TSQuery *query, uint32_t number, uint8_t *out, size_t room) {
    uint32_t length;
    const char *text = ts_query_string_value_for_id(query, number, &length);
    return copy(text, length, out, room);
}

// The conditions of a pattern, such as `(#eq? @name "self")`, as Tree-sitter stores them: a list of steps. Answers
// how many there are.
uint32_t iv_conditions(const TSQuery *query, uint32_t pattern, TSQueryPredicateStep *out, size_t room) {
    uint32_t count;
    const TSQueryPredicateStep *steps = ts_query_predicates_for_pattern(query, pattern, &count);
    if (steps) memcpy(out, steps, sizeof(TSQueryPredicateStep) * (count < room ? count : room));
    return count;
}

// The tree as people write it in queries: `(array (number))`.
uint32_t iv_tree_text(const TSTree *tree, uint8_t *out, size_t room) {
    char *text = ts_node_string(ts_tree_root_node(tree));
    uint32_t length = copy(text, (uint32_t)strlen(text), out, room);
    free(text);
    return length;
}

bool iv_has_mistakes(const TSTree *tree) { return ts_node_has_error(ts_tree_root_node(tree)); }
