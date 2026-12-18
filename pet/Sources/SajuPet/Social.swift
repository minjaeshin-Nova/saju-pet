import AppKit

/// 같은 맥의 다른 펫 한 마리의 상태. 각 펫이 ~/Library/Application Support/saju-pet/presence/<pid>.json 에 0.25초마다 적는다.
struct Peer: Codable {
    var pid: Int32; var name: String; var animal: String; var animal_ko: String; var day_pillar: String
    var x: Double; var w: Double; var dir: String; var state: String; var t: Double
}

/// 존재 파일 쓰기·읽기. 5초 넘게 안 갱신된 파일은 죽은 펫으로 보고 지운다.
final class Presence {
    static let dir: String = (NSHomeDirectory() as NSString).appendingPathComponent("Library/Application Support/saju-pet/presence")
    let path: String
    private var lastWrite = 0.0, lastRead = 0.0
    private(set) var peers: [Peer] = []
    init() {
        path = (Presence.dir as NSString).appendingPathComponent("\(getpid()).json")
        try? FileManager.default.createDirectory(atPath: Presence.dir, withIntermediateDirectories: true)
    }
    func write(_ me: Peer, now: Double) {
        if now - lastWrite < 0.25 { return }
        lastWrite = now
        if let d = try? JSONEncoder().encode(me) { try? d.write(to: URL(fileURLWithPath: path), options: .atomic) }
    }
    func read(now: Double) -> [Peer] {
        if now - lastRead < 0.5 { return peers }
        lastRead = now
        var out: [Peer] = []
        for f in (try? FileManager.default.contentsOfDirectory(atPath: Presence.dir)) ?? [] where f.hasSuffix(".json") && f != "\(getpid()).json" {
            let p = (Presence.dir as NSString).appendingPathComponent(f)
            guard let d = FileManager.default.contents(atPath: p), let peer = try? JSONDecoder().decode(Peer.self, from: d) else { continue }
            if now - peer.t > 5 { try? FileManager.default.removeItem(atPath: p); continue }
            out.append(peer)
        }
        peers = out
        return out
    }
    func remove() { try? FileManager.default.removeItem(atPath: path) }
}

/// 두 일주의 관계와 인사말. 우선순위: 같은 일주 > 충 > 육합 > 삼합 > 형 > 해·파 > 천간합 > 천간충 > 같은 지지 > 없음
enum PillarRelation {
    static let yukhap = ["子丑", "寅亥", "卯戌", "辰酉", "巳申", "午未"], samhap = ["申子辰", "寅午戌", "巳酉丑", "亥卯未"]
    static let chung = ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"], hyeong = ["寅巳", "巳申", "寅申", "丑戌", "戌未", "丑未", "子卯"]
    static let hae = ["子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌"], pa = ["子酉", "丑辰", "寅亥", "卯午", "巳申", "未戌"]
    static let ganhap = ["甲己", "乙庚", "丙辛", "丁壬", "戊癸"], ganchung = ["甲庚", "乙辛", "丙壬", "丁癸"]
    static func pair(_ a: Character, _ b: Character, in list: [String]) -> Bool { a != b && list.contains { $0.contains(a) && $0.contains(b) } }
    static func kind(_ my: String, _ their: String) -> String {
        guard my.count == 2, their.count == 2, let ms = my.first, let mb = my.last, let ts = their.first, let tb = their.last else { return "none" }
        if my == their { return "same" }
        if pair(mb, tb, in: chung) { return "chung" }
        if pair(mb, tb, in: yukhap) { return "yukhap" }
        if pair(mb, tb, in: samhap) { return "samhap" }
        if pair(mb, tb, in: hyeong) { return "hyeong" }
        if pair(mb, tb, in: hae) || pair(mb, tb, in: pa) { return "hae" }
        if pair(ms, ts, in: ganhap) { return "ganhap" }
        if pair(ms, ts, in: ganchung) { return "ganchung" }
        if mb == tb { return "samebranch" }
        return "none"
    }
    static let kindKo = ["same": "같은 일주", "chung": "충", "yukhap": "육합", "samhap": "삼합", "hyeong": "형", "hae": "해·파", "ganhap": "천간합", "ganchung": "천간충", "samebranch": "같은 지지", "none": "무난"]
    static func greeting(_ kind: String, name n: String) -> String {
        switch kind {
        case "same": return "\(n), 우리 같은 날에 태어난 짝이네"
        case "chung": return "\(n), 오늘은 우리 부딪히기 쉬워. 살살 하자"
        case "yukhap": return "\(n), 우리 합이 잘 맞아. 같이 하면 잘 풀려"
        case "samhap": return "\(n), 같이 있으면 힘이 나는 조합이야"
        case "hyeong": return "\(n), 서로 예민해지기 쉬운 사이야. 말은 부드럽게"
        case "hae": return "\(n), 오해가 생기기 쉬우니 한 번 더 확인하자"
        case "ganhap": return "\(n), 마음은 잘 통하는 편이야"
        case "ganchung": return "\(n), 생각이 자주 엇갈리는 사이야. 결론부터 말하자"
        case "samebranch": return "\(n), 우리 같은 띠네"
        default: return ["\(n), 안녕. 오늘도 잘 지내", "\(n), 오늘 어때?", "\(n), 또 만났네"].randomElement()!
        }
    }
    static func reply(name n: String) -> String { ["\(n), 안녕", "응, \(n)도 좋은 하루", "\(n), 또 보자", "그래 \(n), 나도"].randomElement()! }
}

/// 펫끼리의 상태: 찾아가는 중 / 인사 중 / 없음. 같은 펫과는 3분에 한 번만 인사.
final class SocialState {
    enum Phase { case none, visiting(pid: Int32, until: Double), greeting(until: Double, awayDir: Direction) }
    let presence = Presence()
    var phase: Phase = .none
    var cooldown: [Int32: Double] = [:]
    var lastVisitCheck = 0.0
}

extension AppDelegate {
    /// 틱마다: 내 존재를 적고, 남을 읽고, 마주치면 인사·가끔 찾아가기. 숨김 중이면 존재 파일을 지운다.
    func socialTick() {
        let now = Date().timeIntervalSince1970
        if isHidden { social.presence.remove(); return }
        let myX = Double(window.frame.minX), w = Double(petSize.width)
        let dirS = walker.dir == .right ? "right" : (walker.dir == .left ? "left" : "down")
        social.presence.write(Peer(pid: getpid(), name: profile?.name ?? "펫", animal: profile?.animal ?? "", animal_ko: profile?.animal_ko ?? "",
                                   day_pillar: profile?.day_pillar ?? "", x: myX, w: w, dir: dirS, state: "\(walker.state)", t: now), now: now)
        let peers = social.presence.read(now: now).filter { $0.state != "paused" }
        guard !peers.isEmpty else { return }
        func gap(_ p: Peer) -> Double { (p.x + p.w / 2) - (myX + w / 2) }   // +면 오른쪽에 있음
        switch social.phase {
        case .greeting(let until, let away):
            if now > until { social.phase = .none; walker.startWalk(away, seconds: Double.random(in: 3...6)) }
        case .visiting(let pid, let until):
            guard let p = peers.first(where: { $0.pid == pid }), now < until, walker.state == .walk else { social.phase = .none; return }
            let d = gap(p)
            if abs(d) <= (w + p.w) / 2 * 1.05 { greet(p, dx: d, now: now) }
            else if (d > 0) != (walker.dir == .right) { walker.turnAround() }
        case .none:
            for p in peers where (social.cooldown[p.pid] ?? 0) < now && abs(gap(p)) <= (w + p.w) / 2 * 1.05 { greet(p, dx: gap(p), now: now); return }
            if walker.state == .idle && now - social.lastVisitCheck > 1 {
                social.lastVisitCheck = now
                if Double.random(in: 0..<1) < 0.06, let p = peers.filter({ (social.cooldown[$0.pid] ?? 0) < now }).randomElement(), abs(gap(p)) > (w + p.w) / 2 * 1.3 {
                    walker.startWalk(gap(p) > 0 ? .right : .left, seconds: 30); social.phase = .visiting(pid: p.pid, until: now + 30)
                    Log.write("social: \(p.name)에게 감")
                }
            }
        }
    }
    /// 메뉴 「다른 펫에게 가기」: 가장 가까운 펫에게 걸어가 인사(쿨다운 무시). 숨김·카드 중이면 먼저 푼다.
    func visitPeer() {
        revealIfHidden(); bubble.dismiss()
        let now = Date().timeIntervalSince1970
        let myX = Double(window.frame.minX), w = Double(petSize.width)
        guard let p = social.presence.read(now: now).filter({ $0.state != "paused" }).min(by: { abs(($0.x + $0.w / 2) - (myX + w / 2)) < abs(($1.x + $1.w / 2) - (myX + w / 2)) }) else {
            showOneLiner("지금 다른 펫이 안 보여", seconds: 4); return
        }
        social.cooldown[p.pid] = 0
        let d = (p.x + p.w / 2) - (myX + w / 2)
        if abs(d) <= (w + p.w) / 2 * 1.05 { greet(p, dx: d, now: now); return }
        walker.setPaused(false); walker.startWalk(d > 0 ? .right : .left, seconds: 40); social.phase = .visiting(pid: p.pid, until: now + 40)
        Log.write("social: 메뉴로 \(p.name)에게 감")
    }
    /// 마주 보고 멈춘 뒤, pid 가 작은 쪽이 관계 한마디, 큰 쪽이 짧은 답. 4초 뒤 서로 반대쪽으로 간다.
    func greet(_ p: Peer, dx: Double, now: Double) {
        social.cooldown[p.pid] = now + 180
        let facing: Direction = dx > 0 ? .right : .left
        walker.startIdle(); walker.face(facing)
        social.phase = .greeting(until: now + 4.5, awayDir: facing == .right ? .left : .right)
        let kind = PillarRelation.kind(profile?.day_pillar ?? "", p.day_pillar)
        let speaker = getpid() < p.pid
        let text = speaker ? PillarRelation.greeting(kind, name: p.name) : PillarRelation.reply(name: p.name)
        Log.write("social: 인사 \(p.name)(\(p.day_pillar)) 관계=\(PillarRelation.kindKo[kind] ?? kind) 말=\(speaker ? "관계" : "답")")
        if speaker, !cardShowing {   // 효과는 둘 중 한쪽(pid 작은 쪽)만 띄운다
            let myCX = window.frame.minX + petSize.width / 2, peerCX = CGFloat(p.x + p.w / 2)
            Effects.show(kind: kind, centerX: (myCX + peerCX) / 2, baseY: window.frame.minY + petSize.height * 0.55)
            Log.write("effect: \(kind) x=\(Int((myCX + peerCX) / 2))")
        }
        let muted = (state.muteUntil ?? .distantPast) > Date()
        guard !config.isQuiet(), !muted, !cardShowing, !bubble.isShowing else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + (speaker ? 0.3 : 1.8)) { [weak self] in
            guard let s = self, case .greeting = s.social.phase, !s.bubble.isShowing else { return }
            s.showOneLiner(text, seconds: 3.5)
        }
    }
}
