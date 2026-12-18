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
    private let shadowLayer = CALayer()
    private let body = CALayer()
    private(set) var pose = Pose()
    private(set) var smooth = false
    private var image: CGImage?

    override init(frame: NSRect) {
        super.init(frame: frame)
        wantsLayer = true
        body.anchorPoint = CGPoint(x: 0.5, y: 0); body.contentsGravity = .resize
        body.magnificationFilter = .nearest; body.minificationFilter = .nearest
        shadowLayer.contentsGravity = .resize; shadowLayer.contents = PetView.shadowImage; shadowLayer.isHidden = true
        layer?.addSublayer(shadowLayer); layer?.addSublayer(body)
        relayout()
    }
    required init?(coder: NSCoder) { fatalError() }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override var frame: NSRect { didSet { relayout() } }

    /// 발밑 타원 그림자(검정 16%)
    static let shadowImage: CGImage? = {
        let w = 240, h = 28
        guard let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                                space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        c.setFillColor(CGColor(gray: 0, alpha: 0.16)); c.fillEllipse(in: CGRect(x: 0, y: 0, width: w, height: h))
        return c.makeImage()
    }()

    private func relayout() {
        CATransaction.begin(); CATransaction.setDisableActions(true)
        let W = bounds.width, H = bounds.height
        body.bounds = CGRect(x: 0, y: 0, width: W, height: H); body.position = CGPoint(x: W / 2, y: 0)
        shadowLayer.bounds = CGRect(x: 0, y: 0, width: W * 0.6, height: H * 0.07); shadowLayer.position = CGPoint(x: W / 2, y: H * 0.07)
        CATransaction.commit()
        apply(pose)
    }
    /// 매끈한 그림은 보간 + 그림자 층, 도트는 nearest
    func setSmooth(_ on: Bool) {
        smooth = on
        body.magnificationFilter = on ? .linear : .nearest; body.minificationFilter = on ? .trilinear : .nearest
        shadowLayer.isHidden = !on
        if !on { apply(Pose()) }
    }
    func show(_ img: CGImage) {
        if image === img { return }
        image = img
        CATransaction.begin(); CATransaction.setDisableActions(true); body.contents = img; CATransaction.commit()
    }
    /// 자세 적용: 바닥 가운데를 축으로 늘리고 기울인 뒤 띄움. 그림자는 배율·투명도만.
    func apply(_ p: Pose) {
        pose = p
        CATransaction.begin(); CATransaction.setDisableActions(true)
        body.setAffineTransform(CGAffineTransform(translationX: 0, y: p.dy * bounds.height).rotated(by: p.rot * .pi / 180).scaledBy(x: p.sx, y: p.sy))
        shadowLayer.setAffineTransform(CGAffineTransform(scaleX: p.shadow, y: p.shadow))
        shadowLayer.opacity = Float(0.6 + 0.4 * p.shadow)
        CATransaction.commit()
    }
    /// 스냅샷·시험용: 지금 그림·자세를 그대로 합성(배율 s)
    func composite(scale s: CGFloat = 2) -> CGImage? {
        let W = bounds.width * s, H = bounds.height * s
        guard let img = image, let ctx = CGContext(data: nil, width: Int(W), height: Int(H), bitsPerComponent: 8, bytesPerRow: Int(W) * 4,
                                                   space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        ctx.interpolationQuality = smooth ? .high : .none
        if smooth, let sh = PetView.shadowImage {
            let sw = W * 0.6 * pose.shadow, shh = H * 0.07 * pose.shadow
            ctx.setAlpha(CGFloat(0.6 + 0.4 * pose.shadow))
            ctx.draw(sh, in: CGRect(x: (W - sw) / 2, y: H * 0.07 - shh / 2, width: sw, height: shh)); ctx.setAlpha(1)
        }
        ctx.translateBy(x: W / 2, y: pose.dy * H); ctx.rotate(by: pose.rot * .pi / 180); ctx.scaleBy(x: pose.sx, y: pose.sy); ctx.translateBy(x: -W / 2, y: 0)
        ctx.draw(img, in: CGRect(x: 0, y: 0, width: W, height: H))
        return ctx.makeImage()
    }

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
    func startWalk(_ d: Direction? = nil, seconds: Double? = nil) {
        state = .walk; dir = d ?? (Bool.random() ? .left : .right); remaining = seconds ?? rand(config.walkSec); walkIdx = 0; frameAcc = 0; col = walkCycle[0]
    }
    func turnAround() { dir = (dir == .left) ? .right : .left }
    /// 서 있는 채로 바라보는 방향만 바꾼다(펫끼리 마주 보기)
    func face(_ d: Direction) { dir = d }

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
