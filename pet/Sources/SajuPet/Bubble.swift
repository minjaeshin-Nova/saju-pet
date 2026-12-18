import AppKit

/// 말풍선 창(펫 창의 child). 위쪽에 뜨고 꼬리가 펫 머리를 가리킨다.
final class BubblePanel: NSPanel {
    let bubbleView: BubbleView
    private var hideTimer: Timer?
    var onClick: (() -> Void)?
    var onDismiss: (() -> Void)?
    var isShowing: Bool { isVisible }

    init() {
        bubbleView = BubbleView(frame: NSRect(x: 0, y: 0, width: 100, height: 40))
        super.init(contentRect: bubbleView.frame, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        isOpaque = false; backgroundColor = .clear; hasShadow = false
        level = .floating
        collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]
        hidesOnDeactivate = false; isReleasedWhenClosed = false
        contentView = bubbleView
        bubbleView.onClick = { [weak self] in self?.onClick?() }
    }
    override var canBecomeKey: Bool { false }

    /// 펫 창 기준으로 위치·크기를 맞춰 보여 준다.
    func present(_ text: NSAttributedString, over pet: NSWindow, maxWidth: CGFloat, tailUp: Bool, seconds: Double) {
        bubbleView.text = text; bubbleView.tailDown = !tailUp
        let size = bubbleView.layout(maxWidth: maxWidth)
        let petF = pet.frame
        let screen = pet.screen ?? NSScreen.main
        let vis = screen?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1440, height: 900)
        var x = petF.midX - size.width / 2
        x = max(vis.minX + 4, min(x, vis.maxX - size.width - 4))
        let y = tailUp ? petF.minY - size.height - 2 : petF.maxY + 2
        bubbleView.tailX = petF.midX - x
        if parent == nil { pet.addChildWindow(self, ordered: .above) }
        setFrame(NSRect(x: x, y: y, width: size.width, height: size.height), display: true)
        orderFront(nil)
        hideTimer?.invalidate()
        if seconds > 0 {
            hideTimer = Timer.scheduledTimer(withTimeInterval: seconds, repeats: false) { [weak self] _ in self?.dismiss() }
            RunLoop.main.add(hideTimer!, forMode: .common)
        }
    }
    func dismiss() {
        hideTimer?.invalidate(); hideTimer = nil
        let was = isVisible
        parent?.removeChildWindow(self)
        orderOut(nil)
        if was { onDismiss?() }
    }
}

final class BubbleView: NSView {
    var text = NSAttributedString()
    var tailDown = true
    var tailX: CGFloat = 50
    var onClick: (() -> Void)?
    private let pad: CGFloat = 12, tail: CGFloat = 10
    private let label = NSTextField(wrappingLabelWithString: "")

    override init(frame: NSRect) {
        super.init(frame: frame)
        label.isEditable = false; label.isSelectable = false; label.drawsBackground = false; label.isBezeled = false
        label.lineBreakMode = .byWordWrapping
        addSubview(label)
    }
    required init?(coder: NSCoder) { fatalError() }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override func mouseDown(with e: NSEvent) { onClick?() }

    func layout(maxWidth: CGFloat) -> NSSize {
        label.attributedStringValue = text
        label.preferredMaxLayoutWidth = maxWidth - pad * 2
        let fit = label.fittingSize
        let w = min(maxWidth, fit.width + pad * 2), h = fit.height + pad * 2 + tail
        label.frame = NSRect(x: pad, y: (tailDown ? tail : 0) + pad, width: w - pad * 2, height: fit.height)
        setFrameSize(NSSize(width: ceil(w), height: ceil(h)))
        return frame.size
    }

    override func draw(_ dirtyRect: NSRect) {
        let body = tailDown ? NSRect(x: 0.5, y: tail + 0.5, width: bounds.width - 1, height: bounds.height - tail - 1)
                            : NSRect(x: 0.5, y: 0.5, width: bounds.width - 1, height: bounds.height - tail - 1)
        let path = NSBezierPath(roundedRect: body, xRadius: 12, yRadius: 12)
        let tx = max(16, min(tailX, bounds.width - 16))
        let t = NSBezierPath()
        if tailDown { t.move(to: NSPoint(x: tx - 8, y: body.minY + 1)); t.line(to: NSPoint(x: tx, y: 0.5)); t.line(to: NSPoint(x: tx + 8, y: body.minY + 1)) }
        else { t.move(to: NSPoint(x: tx - 8, y: body.maxY - 1)); t.line(to: NSPoint(x: tx, y: bounds.height - 0.5)); t.line(to: NSPoint(x: tx + 8, y: body.maxY - 1)) }
        t.close(); path.append(t)
        NSColor.windowBackgroundColor.withAlphaComponent(0.97).setFill(); path.fill()
        NSColor.separatorColor.setStroke(); path.lineWidth = 1; path.stroke()
    }
}
