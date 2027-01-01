// What iv wants from a Mac and Blood's package `ui` doesn't have: a menu of our own, dropped files, files that the Finder
// opens with iv, and the dot in the red button while something isn't saved.
//
// `ui` has opened the window and runs the loop of AppKit. We add to what it has made, and never wait here. What happens goes
// into the list `events`, and iv takes it out with `iv_desktop_next_event`. All of this runs on the main thread.
#import <AppKit/AppKit.h>
#import <objc/runtime.h>

// These numbers are in system.blood too.
enum { NOTHING = 0, MENU_ITEM = 1, FILE_OPENED = 2 };

// The same as `RawEvent` in system.blood.
typedef struct {
    uint32_t kind;
    // For MENU_ITEM: the number that iv gave to it.
    uint32_t item;
    // For FILE_OPENED: where it was dropped, in points from the top left corner. Negative if it was not dropped on the window.
    double x;
    double y;
    // How many bytes the path has. `iv_desktop_path` copies them.
    uint64_t path_length;
} Event;

@interface IvEvent : NSObject
@property Event event;
@property NSData *path;
@end
@implementation IvEvent
@end

static NSMutableArray<IvEvent *> *events;
static NSData *current_path;

// Ends the waiting of `ui`, which goes on with the next event of AppKit, whatever it is.
static void wake(void) {
    NSEvent *event = [NSEvent otherEventWithType:NSEventTypeApplicationDefined location:NSZeroPoint modifierFlags:0 timestamp:0
                                    windowNumber:0 context:nil subtype:0 data1:0 data2:0];
    [NSApp postEvent:event atStart:NO];
}

static void add_event(Event event, NSData *path) {
    IvEvent *added = [IvEvent new];
    event.path_length = path.length;
    added.event = event;
    added.path = path;
    [events addObject:added];
    wake();
}

static void add_files(NSArray<NSURL *> *files, double x, double y) {
    for (NSURL *file in files) {
        NSData *path = [file.path dataUsingEncoding:NSUTF8StringEncoding];
        if (file.isFileURL && path.length > 0) add_event((Event){ .kind = FILE_OPENED, .x = x, .y = y }, path);
    }
}

uint32_t iv_desktop_next_event(Event *event) {
    IvEvent *next = events.firstObject;
    if (!next) return NOTHING;
    *event = next.event;
    current_path = next.path;
    [events removeObjectAtIndex:0];
    return event->kind;
}

// The path of the last event. `size` is its `path_length`.
void iv_desktop_path(uint8_t *path, size_t size) {
    [current_path getBytes:path length:MIN(size, current_path.length)];
}

static NSString *text(const uint8_t *bytes, size_t size) {
    return [[NSString alloc] initWithBytes:bytes length:size encoding:NSUTF8StringEncoding] ?: @"";
}

// ---- The menu ----

// A menu whose items show their keys but leave them to iv: a keymap may have given them another meaning, and some
// depend on the mode. Items of the system, such as Hide, still have theirs.
@interface IvMenu : NSMenu
@end

// What the menu items and the Finder call.
@interface IvTarget : NSObject
@property BOOL isKey;
@property BOOL wasOurs;
@end

static IvTarget *target;
static NSMenu *new_bar;
static NSMenu *new_menu;

@implementation IvTarget
- (void)choose:(NSMenuItem *)item {
    if (self.isKey) {
        self.wasOurs = YES;
    } else {
        add_event((Event){ .kind = MENU_ITEM, .item = (uint32_t)item.tag }, nil);
    }
}

- (void)openFiles:(NSAppleEventDescriptor *)event reply:(NSAppleEventDescriptor *)__unused reply {
    NSAppleEventDescriptor *list = [event paramDescriptorForKeyword:keyDirectObject];
    NSMutableArray<NSURL *> *files = [NSMutableArray array];
    for (NSInteger i = 1; i <= list.numberOfItems; i++) {
        NSURL *file = [list descriptorAtIndex:i].fileURLValue;
        if (file) [files addObject:file];
    }
    add_files(files, -1, -1);
}
@end

@implementation IvMenu
- (BOOL)performKeyEquivalent:(NSEvent *)event {
    target.isKey = YES;
    target.wasOurs = NO;
    BOOL found = [super performKeyEquivalent:event];
    target.isKey = NO;
    return found && !target.wasOurs;
}
@end

void iv_desktop_start_menus(void) { new_bar = [NSMenu new]; }

void iv_desktop_add_menu(const uint8_t *title, size_t title_size) {
    new_menu = [[IvMenu alloc] initWithTitle:text(title, title_size)];
    [new_bar addItemWithTitle:new_menu.title action:nil keyEquivalent:@""].submenu = new_menu;
}

void iv_desktop_add_line(void) { [new_menu addItem:NSMenuItem.separatorItem]; }

// Without an `action`, the item is ours, and answers `item`. Otherwise `action` is what AppKit calls it, such as `hide:`.
void iv_desktop_add_item(
    const uint8_t *title, size_t title_size, const uint8_t *action, size_t action_size, const uint8_t *key, size_t key_size,
    uint32_t modifiers, uint32_t item) {
    SEL selector = action_size > 0 ? NSSelectorFromString(text(action, action_size)) : @selector(choose:);
    NSMenuItem *added = [new_menu addItemWithTitle:text(title, title_size) action:selector keyEquivalent:text(key, key_size)];
    if (action_size == 0) added.target = target;
    added.tag = item;
    added.keyEquivalentModifierMask = (modifiers & 1 ? NSEventModifierFlagCommand : 0) | (modifiers & 2 ? NSEventModifierFlagShift : 0)
        | (modifiers & 4 ? NSEventModifierFlagControl : 0) | (modifiers & 8 ? NSEventModifierFlagOption : 0);
}

// AppKit adds its own items to these two: the list of windows, and the search through all menus.
void iv_desktop_show_menus(const uint8_t *window_title, size_t window_size, const uint8_t *help_title, size_t help_size) {
    NSApp.mainMenu = new_bar;
    NSApp.windowsMenu = [new_bar itemWithTitle:text(window_title, window_size)].submenu;
    NSApp.helpMenu = [new_bar itemWithTitle:text(help_title, help_size)].submenu;
    new_bar = nil;
    new_menu = nil;
}

// ---- Dropped files ----

static NSWindow *our_window(void) {
    for (NSWindow *window in NSApp.windows) {
        if (window.delegate) return window;
    }
    return nil;
}

// A window asks its delegate about things that somebody drags over it. That of `ui` has no answers, so we give it ours.
static NSDragOperation dragging_entered(id __unused self, SEL __unused name, id<NSDraggingInfo> dragged) {
    NSDragOperation allowed = dragged.draggingSourceOperationMask;
    // Generic shows a plain arrow, and Copy one with a plus, as if iv would make a copy.
    return allowed & NSDragOperationGeneric ? NSDragOperationGeneric : allowed & NSDragOperationCopy;
}

static BOOL perform_drag(id __unused self, SEL __unused name, id<NSDraggingInfo> dragged) {
    NSArray<NSURL *> *files = [dragged.draggingPasteboard readObjectsForClasses:@[NSURL.class]
                                                                        options:@{ NSPasteboardURLReadingFileURLsOnlyKey: @YES }];
    NSView *content = dragged.draggingDestinationWindow.contentView;
    NSPoint place = [content convertPoint:dragged.draggingLocation fromView:nil];
    add_files(files, place.x, content.isFlipped ? place.y : content.bounds.size.height - place.y);
    [NSApp activateIgnoringOtherApps:YES];
    [dragged.draggingDestinationWindow makeKeyAndOrderFront:nil];
    return files.count > 0;
}

// Call this when the window is open, and before the loop of AppKit runs: a file that iv was opened with comes first there.
void iv_desktop_start(void) {
    events = [NSMutableArray array];
    target = [IvTarget new];
    [NSAppleEventManager.sharedAppleEventManager setEventHandler:target andSelector:@selector(openFiles:reply:)
                                                   forEventClass:kCoreEventClass andEventID:kAEOpenDocuments];
    NSWindow *window = our_window();
    Class delegate = [(NSObject *)window.delegate class];
    if (!delegate) return;
    class_addMethod(delegate, @selector(draggingEntered:), (IMP)dragging_entered, "Q@:@");
    class_addMethod(delegate, @selector(performDragOperation:), (IMP)perform_drag, "c@:@");
    [window registerForDraggedTypes:@[NSPasteboardTypeFileURL]];
}

// Shows the dot in the red button that closes the window.
void iv_desktop_show_unsaved(bool is_unsaved) { our_window().documentEdited = is_unsaved; }
