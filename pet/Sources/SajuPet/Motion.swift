import Foundation

/// 그림 한 장에 입히는 자세. dy 는 칸 높이 비율, shadow 는 그림자 배율.
struct Pose { var rot = 0.0; var sx = 1.0; var sy = 1.0; var dy = 0.0; var shadow = 1.0 }

/// 매끈한 그림용 연속 동작(틱마다 계산). 다리 교차·입 모양은 시트 프레임(Walker 열)이 맡고, 여기서는
/// 걷기의 가벼운 들썩임과 기울임, 서 있을 때 숨쉬기 + 가끔 갸웃 + 눈 깜빡임(2.5~6초마다 0.12초), 말할 때 들썩임,
/// 보는 방향이 바뀔 때 0.2초 돌아서기(가로로 눌렸다 펴지며 중간에 그림 교체)를 만든다.
final class Motion {
    private var t = 0.0
    private var shown: Direction = .down
    private var turnFrom: Direction? = nil
    private var turnT = 0.0
    private let turnDur = 0.2
    private var tiltAt = 2.5, tiltSign = 1.0
    private var blinkAt = 1.0, blinkUntil = -1.0

    /// 틱마다 (보여 줄 방향, 깜빡임 중인지, 자세). 돌아서는 중엔 절반까지 이전 방향 그림.
    func update(dt: Double, state: Walker.State, dir: Direction) -> (Direction, Bool, Pose) {
        t += dt
        if dir != shown && turnFrom == nil { turnFrom = shown; turnT = 0 }
        var p = Pose(); var showDir = dir; var blink = false
        if let from = turnFrom {
            turnT += dt
            let u = min(1, turnT / turnDur)
            p.sx = max(0.06, abs(cos(.pi * u)))
            showDir = u < 0.5 ? from : dir
            if u >= 1 { turnFrom = nil; shown = dir }
        }
        switch state {
        case .walk:
            let per = 0.3, u = t.truncatingRemainder(dividingBy: per) / per
            p.dy = 0.02 * abs(sin(.pi * u))
            p.rot = dir == .right ? -3 : 3
        case .idle, .paused, .reading:
            let b = sin(2 * .pi * t / 2.6)
            p.sy *= 1 + 0.015 * b; p.sx *= 1 - 0.008 * b
            if state == .reading { p.rot = -3 + 1.0 * sin(2 * .pi * t / 2) }
            if state == .idle {
                let u = (t - tiltAt) / 0.7
                if u >= 0 && u < 1 { p.rot = tiltSign * 4 * sin(.pi * u) }
                else if u >= 1 { tiltAt = t + Double.random(in: 3...7); tiltSign = -tiltSign }
            }
            if t >= blinkAt { blinkUntil = t + 0.12; blinkAt = t + Double.random(in: 2.5...6) }
            blink = t < blinkUntil
        case .talking:
            let b = abs(sin(2 * .pi * 3 * t))
            p.sy *= 1 + 0.03 * b; p.sx *= 1 - 0.015 * b
            p.rot = 2 * sin(2 * .pi * 1.5 * t)
        }
        return (showDir, blink, p)
    }
}
