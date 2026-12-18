import AppKit

final class PetWindow: NSWindow {
    init(size: NSSize) {
        super.init(contentRect: NSRect(origin: .zero, size: size), styleMask: [.borderless], backing: .buffered, defer: false)
        isOpaque = false; backgroundColor = .clear; hasShadow = false
        level = .floating
        collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]
        hidesOnDeactivate = false; isReleasedWhenClosed = false
        isMovableByWindowBackground = false
    }
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
}

protocol PetViewDelegate: AnyObject {
    func petClicked()
    func petAskRequested()
    func petRightClicked(at point: NSPoint)
    func petDragBegan()
    func petDragEnded()
}

final class PetView: NSView {
    weak var delegate: PetViewDelegate?
    private var downPoint: NSPoint = .zero
    private var downOrigin: NSPoint = .zero
    private var dragging = false

    override init(frame: NSRect) {
        super.init(frame: frame)
        wantsLayer = true
        layer?.magnificationFilter = .nearest
        layer?.minificationFilter = .nearest
        layer?.contentsGravity = .resize
    }
    required init?(coder: NSCoder) { fatalError() }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }

    func show(_ img: CGImage) { layer?.contents = img }
    /// 매끈한 그림은 보간, 도트는 nearest
    func setSmooth(_ on: Bool) { layer?.magnificationFilter = on ? .linear : .nearest; layer?.minificationFilter = on ? .trilinear : .nearest }

    override func mouseDown(with e: NSEvent) {
        downPoint = NSEvent.mouseLocation; downOrigin = window?.frame.origin ?? .zero; dragging = false
    }
    override func mouseDragged(with e: NSEvent) {
        let p = NSEvent.mouseLocation
        let dx = p.x - downPoint.x, dy = p.y - downPoint.y
        if !dragging && abs(dx) + abs(dy) > 3 { dragging = true; delegate?.petDragBegan() }
        if dragging { window?.setFrameOrigin(NSPoint(x: downOrigin.x + dx, y: downOrigin.y + dy)) }
    }
    override func mouseUp(with e: NSEvent) {
        if dragging { dragging = false; delegate?.petDragEnded(); return }
        if e.clickCount >= 2 || e.modifierFlags.contains(.option) { delegate?.petAskRequested() } else { delegate?.petClicked() }
    }
    override func rightMouseDown(with e: NSEvent) { delegate?.petRightClicked(at: e.locationInWindow) }
}

/// 걷기·멈춤 상태기계. 틱마다 (방향, 열, x이동)을 낸다.
final class Walker {
    enum State { case idle, walk, reading, talking, paused }
    private(set) var state: State = .idle
    private(set) var dir: Direction = .down
    private(set) var col: Int = 1
    private var remaining: Double = 2
    private var frameAcc: Double = 0
    private var walkIdx = 0
    private let walkCycle = [0, 1, 2, 1]
    private let readCycle = [5, 6]
    private let talkCycle = [3, 4]
    let config: PetConfig
    init(config: PetConfig) { self.config = config }

    private func rand(_ r: [Double]) -> Double { r.count == 2 ? Double.random(in: r[0]...r[1]) : 3 }

    func setReading(_ on: Bool) {
        if on { state = .reading; dir = .down; frameAcc = 0; walkIdx = 0; col = readCycle[0] }
        else if state == .reading { startIdle() }
    }
    func setTalking(_ on: Bool) {
        if on { state = .talking; dir = .down; frameAcc = 0; walkIdx = 0; col = talkCycle[0] }
        else if state == .talking { startIdle() }
    }
    /// 말풍선이 닫힐 때: 읽기·말하기 상태만 풀고 걷기·멈춤은 그대로
    func endBubblePose() { if state == .reading || state == .talking { startIdle() } }
    func setPaused(_ on: Bool) { if on { state = .paused; col = 1; dir = .down } else if state == .paused { startIdle() } }
    func startIdle() { state = .idle; dir = .down; col = 1; remaining = rand(config.idleSec) }
    func startWalk(_ d: Direction? = nil) {
        state = .walk; dir = d ?? (Bool.random() ? .left : .right); remaining = rand(config.walkSec); walkIdx = 0; frameAcc = 0; col = walkCycle[0]
    }
    func turnAround() { dir = (dir == .left) ? .right : .left }

    /// 반환: x 이동량(pt). frame은 dir/col로 읽는다.
    func update(dt: Double) -> Double {
        switch state {
        case .paused: return 0
        case .reading:
            frameAcc += dt
            if frameAcc >= 0.3 { frameAcc = 0; walkIdx = (walkIdx + 1) % readCycle.count; col = readCycle[walkIdx] }
            return 0
        case .talking:
            frameAcc += dt
            if frameAcc >= 0.22 { frameAcc = 0; walkIdx = (walkIdx + 1) % talkCycle.count; col = talkCycle[walkIdx] }
            return 0
        case .idle:
            remaining -= dt
            if remaining <= 0 { startWalk() }
            return 0
        case .walk:
            remaining -= dt
            frameAcc += dt
            if frameAcc >= 0.15 { frameAcc = 0; walkIdx = (walkIdx + 1) % walkCycle.count; col = walkCycle[walkIdx] }
            if remaining <= 0 { startIdle(); return 0 }
            return (dir == .right ? 1 : -1) * config.walkSpeed * dt
        }
    }
}
