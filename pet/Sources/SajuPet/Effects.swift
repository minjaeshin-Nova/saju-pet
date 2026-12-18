import AppKit

/// 펫끼리 인사할 때 두 펫 사이에 잠깐 뜨는 효과(투명 창, 마우스 통과). 관계별로 올라가는 기호가 다르다.
/// 합(천간합·육합·삼합·같은 일주)은 하트·반짝이, 충은 번개, 형은 💢, 해·파는 물방울, 그 밖엔 손 인사.
final class EffectWindow: NSWindow {
    init(size: NSSize) {
        super.init(contentRect: NSRect(origin: .zero, size: size), styleMask: [.borderless], backing: .buffered, defer: false)
        isOpaque = false; backgroundColor = .clear; hasShadow = false; level = .floating
        collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]
        ignoresMouseEvents = true; hidesOnDeactivate = false; isReleasedWhenClosed = false
    }
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
}

enum Effects {
    private static var live: [EffectWindow] = []   // 애니메이션 끝날 때까지 붙잡아 둔다
    static func symbols(for kind: String) -> [String] {
        switch kind {
        case "same": return ["🌟", "✨", "💫", "🌟"]
        case "ganhap", "yukhap", "samhap": return ["💕", "💗", "✨", "💖", "💞"]
        case "chung", "ganchung": return ["⚡", "💢", "⚡", "✦"]
        case "hyeong": return ["💢", "〰️", "💢"]
        case "hae": return ["💧", "❔", "💧"]
        case "samebranch": return ["🔁", "✨"]
        default: return ["👋", "·", "👋"]
        }
    }
    /// center: 두 펫 가운데(화면 좌표 x), baseY: 효과가 시작하는 높이(화면 좌표)
    static func show(kind: String, centerX: CGFloat, baseY: CGFloat) {
        let W: CGFloat = 260, H: CGFloat = 200
        let win = EffectWindow(size: NSSize(width: W, height: H))
        win.setFrameOrigin(NSPoint(x: centerX - W / 2, y: baseY))
        let view = NSView(frame: NSRect(x: 0, y: 0, width: W, height: H)); view.wantsLayer = true
        win.contentView = view
        let syms = symbols(for: kind)
        let burst = (kind == "chung" || kind == "ganchung" || kind == "hyeong")
        let n = burst ? 6 : 8
        for i in 0..<n {
            let l = CATextLayer()
            l.string = syms[i % syms.count]
            let size = CGFloat.random(in: burst ? 26...36 : 20...32)
            l.font = NSFont(name: "Apple Color Emoji", size: size); l.fontSize = size
            l.alignmentMode = .center; l.contentsScale = 2; l.opacity = 0
            let x = W / 2 + CGFloat.random(in: -80...80), y = CGFloat.random(in: 10...40)
            l.frame = CGRect(x: x - 24, y: y, width: 48, height: 48)
            view.layer?.addSublayer(l)
            let rise = CABasicAnimation(keyPath: "position.y"); rise.fromValue = l.position.y; rise.toValue = l.position.y + (burst ? 50 : 120)
            let fade = CAKeyframeAnimation(keyPath: "opacity"); fade.values = [0, 1, 1, 0]; fade.keyTimes = [0, 0.12, 0.7, 1]
            let scale = CABasicAnimation(keyPath: "transform.scale"); scale.fromValue = 0.5; scale.toValue = burst ? 1.4 : 1.15
            var anims: [CAAnimation] = [rise, fade, scale]
            if burst {   // 번개·💢는 좌우로 떨림
                let shake = CAKeyframeAnimation(keyPath: "position.x"); shake.values = [0, -8, 8, -6, 6, 0].map { l.position.x + $0 }; anims.append(shake)
            }
            let g = CAAnimationGroup(); g.animations = anims; g.duration = burst ? 1.0 : 1.7
            g.beginTime = CACurrentMediaTime() + Double(i) * (burst ? 0.08 : 0.14)
            g.fillMode = .forwards; g.isRemovedOnCompletion = false; g.timingFunction = CAMediaTimingFunction(name: .easeOut)
            l.add(g, forKey: "fly")
        }
        win.orderFrontRegardless(); live.append(win)
        DispatchQueue.main.asyncAfter(deadline: .now() + (burst ? 1.8 : 3.0)) { win.orderOut(nil); live.removeAll { $0 === win } }
    }
}
