import Foundation

/// 그림 한 장에 입히는 자세. dy 는 칸 높이 비율, shadow 는 그림자 배율.
struct Pose { var rot = 0.0; var sx = 1.0; var sy = 1.0; var dy = 0.0; var shadow = 1.0 }

/// 매끈한 그림용 연속 동작(틱마다 계산). 걷기는 통통 뛰기(이륙·착지 눌림, 공중 늘어남, 그림자 축소, 가는 쪽으로 기울임),
/// 서 있을 땐 숨쉬기 + 가끔 갸웃, 말할 땐 들썩, 읽을 땐 고개 기울임. 보는 방향이 바뀌면 0.2초 돌아서기(가로로 눌렸다 펴지며 중간에 그림 교체).
final class Motion {
    private var t = 0.0
    private var shown: Direction = .down
    private var turnFrom: Direction? = nil
    private var turnT = 0.0
    private let turnDur = 0.2
    private var tiltAt = 2.5, tiltSign = 1.0

    /// 틱마다 (보여 줄 방향, 자세). 돌아서는 중엔 절반까지 이전 방향 그림.
    func update(dt: Double, state: Walker.State, dir: Direction) -> (Direction, Pose) {
        t += dt
        if dir != shown && turnFrom == nil { turnFrom = shown; turnT = 0 }
        var p = Pose(); var showDir = dir
        if let from = turnFrom {
            turnT += dt
            let u = min(1, turnT / turnDur)
            p.sx = max(0.06, abs(cos(.pi * u)))
            showDir = u < 0.5 ? from : dir
            if u >= 1 { turnFrom = nil; shown = dir }
        }
        switch state {
        case .walk:
            let per = 0.42, u = t.truncatingRemainder(dividingBy: per) / per
            let h = sin(.pi * u), c = cos(2 * .pi * u)
            p.dy = 0.085 * h
            p.sy *= 1 - 0.06 * c; p.sx *= 1 + 0.05 * c
            p.rot = dir == .right ? -4 : 4
            p.shadow = 1 - 0.35 * h
        case .idle, .paused:
            let b = sin(2 * .pi * t / 2.6)
            p.sy *= 1 + 0.015 * b; p.sx *= 1 - 0.008 * b
            if state == .idle {
                let u = (t - tiltAt) / 0.7
                if u >= 0 && u < 1 { p.rot = tiltSign * 6 * sin(.pi * u) }
                else if u >= 1 { tiltAt = t + Double.random(in: 3...7); tiltSign = -tiltSign }
            }
        case .talking:
            let b = abs(sin(2 * .pi * 3 * t))
            p.sy *= 1 + 0.04 * b; p.sx *= 1 - 0.02 * b
            p.rot = 3 * sin(2 * .pi * 1.5 * t)
        case .reading:
            p.rot = -4 + 1.5 * sin(2 * .pi * t / 2)
        }
        return (showDir, p)
    }
}
