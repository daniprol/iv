// A small window to drag files from, as the Finder would. For try_system_on_a_mac.sh.
//
//     drag_source X Y FILE ...    drags the files from this window to a point of the screen, and lets go there
#import <AppKit/AppKit.h>

@interface Source : NSView <NSDraggingSource>
@property NSArray<NSURL *> *files;
@end
@implementation Source
- (NSDragOperation)draggingSession:(NSDraggingSession *)session sourceOperationMaskForDraggingContext:(NSDraggingContext)context {
    return NSDragOperationCopy | NSDragOperationGeneric;
}
- (BOOL)acceptsFirstMouse:(NSEvent *)event { return YES; }
- (void)mouseDragged:(NSEvent *)event {
    if (!self.files) return;
    NSMutableArray *items = [NSMutableArray array];
    for (NSURL *file in self.files) {
        NSDraggingItem *item = [[NSDraggingItem alloc] initWithPasteboardWriter:file];
        [item setDraggingFrame:NSMakeRect(0, 0, 32, 32) contents:[NSImage imageNamed:NSImageNameMultipleDocuments]];
        [items addObject:item];
    }
    self.files = nil;
    [self beginDraggingSessionWithItems:items event:event source:self];
}
- (void)draggingSession:(NSDraggingSession *)session endedAtPoint:(NSPoint)point operation:(NSDragOperation)operation {
    printf("The target answered %lu.\n", (unsigned long)operation);
    exit(operation == NSDragOperationNone);
}
@end

static void mouse(CGEventType type, double x, double y) {
    CGEventRef event = CGEventCreateMouseEvent(NULL, type, CGPointMake(x, y), kCGMouseButtonLeft);
    CGEventPost(kCGHIDEventTap, event);
    CFRelease(event);
    usleep(30000);
}

int main(int count, char **arguments) {
    double x = atof(arguments[1]), y = atof(arguments[2]);
    NSMutableArray *files = [NSMutableArray array];
    for (int i = 3; i < count; i++) [files addObject:[NSURL fileURLWithPath:@(arguments[i])]];
    [NSApplication sharedApplication];
    [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
    NSRect screen = NSScreen.mainScreen.frame;
    NSWindow *window = [[NSWindow alloc] initWithContentRect:NSMakeRect(0, screen.size.height - 200, 100, 100) styleMask:NSWindowStyleMaskBorderless
                                                     backing:NSBackingStoreBuffered defer:NO];
    Source *source = [[Source alloc] initWithFrame:NSMakeRect(0, 0, 100, 100)];
    source.files = files;
    window.contentView = source;
    window.level = NSFloatingWindowLevel;
    [window orderFrontRegardless];
    dispatch_async(dispatch_get_global_queue(0, 0), ^{
        sleep(1);
        // The window is 100 points below the top of the screen. These points count from the top.
        mouse(kCGEventLeftMouseDown, 50, 150);
        for (int i = 1; i <= 30; i++) mouse(kCGEventLeftMouseDragged, 50 + (x - 50) * i / 30, 150 + (y - 150) * i / 30);
        for (int i = 0; i < 10; i++) mouse(kCGEventLeftMouseDragged, x + i % 2, y);
        mouse(kCGEventLeftMouseUp, x, y);
        sleep(5);
        printf("The drag never ended.\n");
        exit(1);
    });
    [NSApp run];
}
