// What iv wants from Windows and Blood's package `ui` doesn't have: dropped files, and notifications.
//
// `ui` has opened the window and handles its messages. We look at each message first, and only keep the two that `ui` doesn't know.
// What happens waits in a list until iv takes it out. All of this runs on the main thread, and never waits.
#include <windows.h>
#include <shellapi.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

// These numbers are in system.blood too.
enum { NOTHING = 0, FILE_OPENED = 2 };

// Our number for messages about our icon. `ui` uses the first few after WM_APP.
enum { ICON_MESSAGE = WM_APP + 100 };

// The same as `RawEvent` in system.blood.
typedef struct {
    uint32_t kind;
    uint32_t item;
    // Where it was dropped, in points from the top left corner.
    double x;
    double y;
    // How many bytes the path has. `iv_desktop_path` copies them.
    uint64_t path_length;
} Event;

typedef struct File {
    struct File *next;
    Event event;
    char path[];
} File;

static HWND our_window;
// What handled the messages of our window before us.
static WNDPROC handle_by_ui;
static File *first_file;
static File *last_file;
// The file that iv has taken out of the list last.
static File *current_file;
// The number of the notification that somebody has clicked on, or 0.
static uint32_t clicked;
// The notification that we have shown last.
static uint32_t shown;

static void add_file(const wchar_t *path, double x, double y) {
    int size = WideCharToMultiByte(CP_UTF8, 0, path, -1, NULL, 0, NULL, NULL);
    File *file = size > 1 ? calloc(1, sizeof(File) + (size_t)size) : NULL;
    if (!file) return;
    WideCharToMultiByte(CP_UTF8, 0, path, -1, file->path, size, NULL, NULL);
    // Without the zero at the end.
    file->event = (Event){ .kind = FILE_OPENED, .x = x, .y = y, .path_length = (uint64_t)size - 1 };
    if (last_file) last_file->next = file; else first_file = file;
    last_file = file;
}

static void take_dropped(HDROP drop) {
    POINT place;
    DragQueryPoint(drop, &place);
    // How many pixels a point has on this screen.
    double scale = GetDpiForWindow(our_window) / 96.0;
    UINT count = DragQueryFileW(drop, 0xFFFFFFFF, NULL, 0);
    for (UINT i = 0; i < count; i++) {
        UINT length = DragQueryFileW(drop, i, NULL, 0) + 1;
        wchar_t *path = calloc(length, sizeof(wchar_t));
        if (!path) continue;
        DragQueryFileW(drop, i, path, length);
        add_file(path, place.x / scale, place.y / scale);
        free(path);
    }
    DragFinish(drop);
    SetForegroundWindow(our_window);
}

// Windows shows a notification only for an icon next to the clock. We have one just as long as the notification.
static NOTIFYICONDATAW our_icon(void) {
    return (NOTIFYICONDATAW){ .cbSize = sizeof(NOTIFYICONDATAW), .hWnd = our_window, .uID = 1 };
}

static void remove_icon(void) {
    NOTIFYICONDATAW icon = our_icon();
    Shell_NotifyIconW(NIM_DELETE, &icon);
}

static LRESULT CALLBACK handle(HWND window, UINT message, WPARAM first, LPARAM second) {
    if (message == WM_DROPFILES) {
        take_dropped((HDROP)first);
        return 0;
    }
    if (message == ICON_MESSAGE) {
        // A click on the icon means the same as one on the notification.
        if (second == NIN_BALLOONUSERCLICK || second == WM_LBUTTONUP) {
            clicked = shown;
            if (IsIconic(window)) ShowWindow(window, SW_RESTORE);
            SetForegroundWindow(window);
        }
        if (second == NIN_BALLOONUSERCLICK || second == WM_LBUTTONUP || second == NIN_BALLOONTIMEOUT) remove_icon();
        return 0;
    }
    if (message == WM_DESTROY) remove_icon();
    return CallWindowProcW(handle_by_ui, window, message, first, second);
}

static BOOL CALLBACK find_window(HWND window, LPARAM unused) {
    (void)unused;
    // Others, such as the one for typing Japanese, are hidden.
    if (!IsWindowVisible(window)) return TRUE;
    our_window = window;
    return FALSE;
}

void iv_desktop_start(void) {
    EnumThreadWindows(GetCurrentThreadId(), find_window, 0);
    if (!our_window) return;
    handle_by_ui = (WNDPROC)SetWindowLongPtrW(our_window, GWLP_WNDPROC, (LONG_PTR)handle);
    DragAcceptFiles(our_window, TRUE);
}

uint32_t iv_desktop_next_event(Event *event) {
    free(current_file);
    current_file = first_file;
    if (!current_file) return NOTHING;
    first_file = current_file->next;
    if (!first_file) last_file = NULL;
    *event = current_file->event;
    return event->kind;
}

// The path of the last event. `size` is its `path_length`.
void iv_desktop_path(uint8_t *path, size_t size) { memcpy(path, current_file->path, size); }

// Windows has room for a short text only, and we cut the rest off.
static void copy_text(const uint8_t *text, size_t size, wchar_t *to, int room) {
    wchar_t *all = calloc(size + 1, sizeof(wchar_t));
    if (!all) return;
    MultiByteToWideChar(CP_UTF8, 0, (const char *)text, (int)size, all, (int)size);
    lstrcpynW(to, all, room);
    free(all);
}

void iv_desktop_notify(uint32_t number, const uint8_t *title, size_t title_size, const uint8_t *text, size_t text_size) {
    if (!our_window) return;
    remove_icon();
    NOTIFYICONDATAW icon = our_icon();
    icon.uFlags = NIF_ICON | NIF_MESSAGE | NIF_TIP | NIF_INFO;
    icon.uCallbackMessage = ICON_MESSAGE;
    // The icon of iv, from package.blood of `app_window`.
    icon.hIcon = LoadIconW(GetModuleHandleW(NULL), MAKEINTRESOURCEW(1));
    icon.dwInfoFlags = NIIF_USER;
    lstrcpynW(icon.szTip, L"iv", ARRAYSIZE(icon.szTip));
    copy_text(title, title_size, icon.szInfoTitle, ARRAYSIZE(icon.szInfoTitle));
    copy_text(text, text_size, icon.szInfo, ARRAYSIZE(icon.szInfo));
    shown = number;
    Shell_NotifyIconW(NIM_ADD, &icon);
}

// The number of the notification that somebody has clicked on since the last call, or 0.
uint32_t iv_desktop_clicked(void) {
    uint32_t number = clicked;
    clicked = 0;
    return number;
}
