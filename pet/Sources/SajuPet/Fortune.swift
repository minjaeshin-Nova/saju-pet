import AppKit

/// out/profile.json — 엔진이 쓰는 공개 가능한 요약(생년월일 없음)
struct Profile: Codable {
    var name: String; var day_pillar: String; var day_pillar_ko: String?; var day_stem: String?
    var element: String; var element_ko: String?; var color_ko: String?; var animal: String; var animal_ko: String; var title: String
    var favorable: [String]?; var unfavorable: [String]?; var favorable_source: String?; var strength: String?; var yongshin_summary: String?
    static func load() -> Profile? {
        guard let d = FileManager.default.contents(atPath: Paths.profile) else { return nil }
        do { return try JSONDecoder().decode(Profile.self, from: d) } catch { Log.write("profile: 파싱 실패 \(error)"); return nil }
    }
}

struct Fortune: Codable {
    struct Period: Codable { var title: String; var emoji: String?; var pillars: [String]?; var scores: [String: Double]? }
    struct HourPick: Codable { var range: String; var branch_ko: String; var score: Double }
    struct HourSlot: Codable { var branch: String; var branch_ko: String; var ganji: String; var from: String; var to: String; var score: Double; var grade: String; var note: String? }
    struct Layer: Codable { var ganji: String; var ganji_ko: String?; var score: Double; var grade: String; var reasons: [String]? }
    struct NextJie: Codable { var name: String; var at: String; var days: Int }
    struct Context: Codable { var month: Period?; var year: Period?; var day: Period?; var next_jie: NextJie?; var feedback_due: String?; var dayun: String? }

    var date: String
    var weekday: String?
    var ganji: String?
    var ganji_ko: String?
    var month_ganji: String?
    var sipsin: String?
    var score: Double?
    var grade: String?
    var reasons: [String]?
    var headline: String?
    var one_liner: String?
    var good: [String]?
    var caution: [String]?
    var time_tip: String?
    var twelve_stage: String?
    var best_hours: [HourPick]?
    var worst_hours: [HourPick]?
    var hours: [HourSlot]?
    var layers: [String: Layer]?
    var favorable: [String]?
    var unfavorable: [String]?
    var context: Context?
    var source: String?
    var generated_at: String?

    var gradeSymbol: String {
        switch grade { case "good": return "🟢"; case "caution": return "🔴"; default: return "🟡" }
    }
    var gradeKo: String { Fortune.gradeKo(grade) }
    static func gradeKo(_ g: String?) -> String {
        switch g { case "good": return "좋음"; case "caution": return "주의"; default: return "보통" }
    }

    /// 지금 시각이 속한 시진
    func currentSlot(_ now: Date = Date()) -> HourSlot? {
        guard let hs = hours else { return nil }
        let c = Calendar.current.dateComponents([.hour, .minute], from: now)
        let m = (c.hour ?? 0) * 60 + (c.minute ?? 0)
        func mins(_ s: String) -> Int { let p = s.split(separator: ":").compactMap { Int($0) }; return p.count == 2 ? p[0] * 60 + p[1] : 0 }
        return hs.first { s in
            let a = mins(s.from), b = mins(s.to)
            return a < b ? (m >= a && m < b) : (m >= a || m < b)
        }
    }

    /// 「오늘 시간대」 카드
    func hoursText() -> NSAttributedString {
        let s = NSMutableAttributedString()
        let title = NSFont.boldSystemFont(ofSize: 14), body = NSFont.monospacedDigitSystemFont(ofSize: 12, weight: .regular)
        let para = NSMutableParagraphStyle(); para.lineSpacing = 1
        func add(_ t: String, _ f: NSFont, _ color: NSColor = .labelColor) {
            s.append(NSAttributedString(string: t, attributes: [.font: f, .foregroundColor: color, .paragraphStyle: para]))
        }
        let md = String(date.dropFirst(5)).replacingOccurrences(of: "-", with: "/")
        add("\(md) 시간대 · \(ganji ?? "")일\n", title)
        let cur = currentSlot()
        for h in (hours ?? []).sorted(by: { $0.from < $1.from }) {
            let mark = h.grade == "good" ? "🟢" : h.grade == "caution" ? "🔴" : "⚪️"
            let now = (cur?.branch == h.branch) ? " ◀ 지금" : ""
            add("\(mark) \(h.from)~\(h.to) \(h.branch_ko)시 \(h.ganji)\(now)\n", body, h.grade == "neutral" ? .secondaryLabelColor : .labelColor)
            if h.grade != "neutral", let n = h.note { add("      \(n)\n", NSFont.systemFont(ofSize: 11), .secondaryLabelColor) }
        }
        return s
    }
    var isToday: Bool { date == Fortune.todayString() }
    var isTomorrow: Bool { date == Fortune.dateString(Date().addingTimeInterval(86400)) }
    var statusTitle: String { "\(gradeSymbol) \(ganji ?? "")" }

    static func dateString(_ d: Date) -> String {
        let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd"; f.calendar = Calendar.current; f.timeZone = TimeZone.current
        return f.string(from: d)
    }
    static func todayString() -> String { dateString(Date()) }

    static func load(_ path: String) -> Fortune? {
        guard let d = FileManager.default.contents(atPath: path) else { return nil }
        do { return try JSONDecoder().decode(Fortune.self, from: d) }
        catch { Log.write("fortune: \(path) 파싱 실패 \(error)"); return nil }
    }

    /// 카드 본문(말풍선 큰 판)
    func cardText(preview: Bool = false) -> NSAttributedString {
        let s = NSMutableAttributedString()
        let title = NSFont.boldSystemFont(ofSize: 14), body = NSFont.systemFont(ofSize: 13), small = NSFont.systemFont(ofSize: 11)
        let para = NSMutableParagraphStyle(); para.lineSpacing = 2; para.paragraphSpacing = 3
        func add(_ t: String, _ f: NSFont, _ color: NSColor = .labelColor) {
            s.append(NSAttributedString(string: t, attributes: [.font: f, .foregroundColor: color, .paragraphStyle: para]))
        }
        let md = String(date.dropFirst(5)).replacingOccurrences(of: "-", with: "/")
        add("\(preview ? "내일 " : "")\(md)(\(weekday ?? "")) \(ganji ?? "")\(ganji_ko.map { "(\($0))" } ?? "") · \(gradeSymbol) \(gradeKo)\n", title)
        if let h = headline { add(h + "\n", NSFont.systemFont(ofSize: 13, weight: .medium)) }
        if let g = good, !g.isEmpty { add("\n좋은 점\n", small, .secondaryLabelColor); for x in g.prefix(3) { add("• \(x)\n", body) } }
        if let c = caution, !c.isEmpty { add("\n주의점\n", small, .secondaryLabelColor); for x in c.prefix(3) { add("• \(x)\n", body) } }
        if let t = time_tip, !t.isEmpty { add("\n시간대\n", small, .secondaryLabelColor); add("• \(t)\n", body) }
        var ctx: [String] = []
        if let l = layers, !l.isEmpty {
            let order = [("month", "월운"), ("year", "세운"), ("dayun", "대운")]
            let parts = order.compactMap { k, ko in l[k].map { "\(ko) \($0.ganji) \(Fortune.gradeKo($0.grade))" } }
            if !parts.isEmpty { ctx.append(parts.joined(separator: " · ")) }
        }
        if let m = context?.month { ctx.append("이번 달: \(m.title)") }
        if let y = context?.year { ctx.append("올해: \(y.title)") }
        if let j = context?.next_jie { ctx.append("다음 절입 \(j.name) \(j.at) (\(j.days)일 뒤)") }
        if let f = context?.feedback_due { ctx.append("오늘 체감 기록일(\(f)) — 메뉴에서 −5~+5 남기기") }
        if source == "template" { ctx.append("※ 템플릿 문장(Claude 미호출)") }
        if !ctx.isEmpty { add("\n" + ctx.joined(separator: "\n"), small, .secondaryLabelColor) }
        return s
    }
}

final class FortuneStore {
    private(set) var today: Fortune?
    private(set) var tomorrow: Fortune?
    var onChange: (() -> Void)?
    private var lastSig: String = ""

    /// 파일에서 다시 읽는다. 바뀐 게 있으면 onChange.
    func reload() {
        let t = Fortune.load(Paths.today), m = Fortune.load(Paths.tomorrow)
        let sig = "\(t?.date ?? "-")|\(t?.generated_at ?? "-")|\(t?.source ?? "-")|\(m?.date ?? "-")|\(m?.generated_at ?? "-")"
        today = (t?.isToday ?? false) ? t : nil
        // 오늘 파일이 없거나 낡았는데 tomorrow가 오늘이면 그걸 쓴다(자정 넘김)
        if today == nil, let m = m, m.isToday { today = m }
        tomorrow = (m?.isTomorrow ?? false) ? m : nil
        if sig != lastSig { lastSig = sig; onChange?() }
    }
    var stale: Bool { today == nil }
}

/// out/ 디렉터리 감시 + 60초 폴링 + 날짜 바뀜.
final class FortuneWatcher {
    private var source: DispatchSourceFileSystemObject?
    private var fd: Int32 = -1
    private var poll: Timer?
    private var debounce: DispatchWorkItem?
    let handler: () -> Void

    init(handler: @escaping () -> Void) {
        self.handler = handler
        try? FileManager.default.createDirectory(atPath: Paths.out, withIntermediateDirectories: true)
        fd = open(Paths.out, O_EVTONLY)
        if fd >= 0 {
            let s = DispatchSource.makeFileSystemObjectSource(fileDescriptor: fd, eventMask: [.write, .rename, .delete], queue: .main)
            s.setEventHandler { [weak self] in self?.fire() }
            s.resume(); source = s
        }
        poll = Timer.scheduledTimer(withTimeInterval: 60, repeats: true) { [weak self] _ in self?.handler() }
        RunLoop.main.add(poll!, forMode: .common)
        NotificationCenter.default.addObserver(forName: .NSCalendarDayChanged, object: nil, queue: .main) { [weak self] _ in self?.handler() }
        NSWorkspace.shared.notificationCenter.addObserver(forName: NSWorkspace.didWakeNotification, object: nil, queue: .main) { [weak self] _ in self?.handler() }
    }
    private func fire() {
        debounce?.cancel()
        let w = DispatchWorkItem { [weak self] in self?.handler() }
        debounce = w
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5, execute: w)
    }
}

/// 엔진(daily.py) 실행. 동시 실행 금지, 자동 실행은 최소 간격.
final class EngineRunner {
    private var proc: Process?
    private var lastStart: Date?
    let config: PetConfig
    var onFinish: ((Int32) -> Void)?
    init(config: PetConfig) { self.config = config }
    var running: Bool { proc?.isRunning ?? false }

    @discardableResult
    func run(manual: Bool = false, extra: [String] = []) -> Bool {
        if running { Log.write("engine: 이미 실행 중"); return false }
        if !manual, let l = lastStart, Date().timeIntervalSince(l) < config.engineMinIntervalSec {
            Log.write("engine: 최소 간격 미달, 건너뜀"); return false
        }
        var cmd = config.engineCommand
        guard !cmd.isEmpty else { return false }
        if !cmd[0].hasPrefix("/") { cmd[0] = Paths.root + "/" + cmd[0] }
        let p = Process()
        p.executableURL = URL(fileURLWithPath: cmd[0])
        p.arguments = Array(cmd.dropFirst()) + extra
        p.currentDirectoryURL = URL(fileURLWithPath: Paths.root)
        var env = ProcessInfo.processInfo.environment
        env["PATH"] = NSString(string: "~/.local/bin").expandingTildeInPath + ":/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
        env["HOME"] = NSHomeDirectory()
        p.environment = env
        let log = FileHandle(forWritingAtPath: Log.path) ?? FileHandle.standardError
        log.seekToEndOfFile()
        p.standardOutput = log; p.standardError = log
        p.terminationHandler = { [weak self] pr in
            DispatchQueue.main.async {
                Log.write("engine: 종료 code=\(pr.terminationStatus)")
                self?.onFinish?(pr.terminationStatus)
            }
        }
        do { try p.run() } catch { Log.write("engine: 실행 실패 \(error)"); return false }
        proc = p; lastStart = Date()
        Log.write("engine: 시작 \(cmd.joined(separator: " ")) \(extra.joined(separator: " "))")
        DispatchQueue.main.asyncAfter(deadline: .now() + config.engineTimeoutSec) { [weak self] in
            if let q = self?.proc, q === p, q.isRunning { Log.write("engine: 타임아웃, 종료"); q.terminate() }
        }
        return true
    }
}
