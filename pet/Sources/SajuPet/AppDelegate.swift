import AppKit

final class AppDelegate: NSObject, NSApplicationDelegate, PetViewDelegate, NSMenuDelegate {
    var config = PetConfig()
    var state = PetState()
    var sheet: SpriteSheet!
    var motion = Motion()
    var social = SocialState()
    var window: PetWindow!
    var view: PetView!
    var walker: Walker!
    let store = FortuneStore()
    var watcher: FortuneWatcher?
    var engine: EngineRunner!
    let bubble = BubblePanel()
    let askPanel = AskPanel()
    var asker: AskRunner!
    let speaker = Speaker()
    var askHistory: [[String: String]] = []
    var profile: Profile?
    var setup: SetupWindow?
    var lastHourSlot: String?
    var statusItem: NSStatusItem!
    var tick: Timer?
    var sched: Timer?
    var lastTick = Date()
    var cardShowing = false
    var sigSources: [DispatchSourceSignal] = []

    var petSize: NSSize {
        if config.size > 0 { let k = Double(config.size) / Double(sheet.cell.h); return NSSize(width: (Double(sheet.cell.w) * k).rounded(), height: Double(config.size)) }
        return NSSize(width: sheet.cell.w * config.scale, height: sheet.cell.h * config.scale)
    }

    func applicationDidFinishLaunching(_ n: Notification) {
        try? FileManager.default.createDirectory(atPath: Paths.out, withIntermediateDirectories: true)
        config = PetConfig.load(); state = PetState.load()
        let args = CommandLine.arguments
        profile = Profile.load()
        sheet = SpriteSheet.build(config: config, profile: profile)
        if args.contains("--dump-motion") {   // 시험: 돌아서기 → 걷기(다리 교차) → 정면 돌아서기 → 서기(깜빡임 포함), 0.04초 간격 28칸 합성
            let v = PetView(frame: NSRect(origin: .zero, size: petSize)); v.setSmooth(sheet.smooth)
            let m = Motion(); var cells: [CGImage] = []
            for i in 0..<28 {
                let walk = i < 18
                let (d, blink, p) = m.update(dt: 0.04, state: walk ? .walk : .idle, dir: walk ? .right : .down)
                let col = walk ? [0, 1, 2, 1][(i / 4) % 4] : 1
                v.show((blink && d == .down) ? (sheet.blink ?? sheet.frame(d, col)) : sheet.frame(d, col)); v.apply(p); if let c = v.composite(scale: 1) { cells.append(c) }
            }
            let cw = Int(petSize.width), ch = Int(petSize.height)
            if let ctx = CGContext(data: nil, width: cw * cells.count, height: ch, bitsPerComponent: 8, bytesPerRow: cw * cells.count * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) {
                ctx.setFillColor(CGColor(gray: 0.9, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: cw * cells.count, height: ch))
                for (i, c) in cells.enumerated() { ctx.draw(c, in: CGRect(x: i * cw, y: 0, width: cw, height: ch)) }
                if let img = ctx.makeImage() { SpriteSheet.writePNG(img, Paths.out + "/motion-debug.png") }
            }
            Log.write("dump: out/motion-debug.png \(cells.count)칸"); exit(0)
        }
        if args.contains("--dump-sprite") {
            sheet.dump(to: Paths.out + "/sprite-debug.png"); Log.write("dump: out/sprite-debug.png"); exit(0)
        }
        Log.write("start pid=\(getpid()) character=\(sheet.name) cell=\(sheet.cell) size=\(petSize) fps=\(config.fps) anchor=\(config.anchor) fallback=\(sheet.isFallback)")
        setupWindow(); setupStatusItem(); setupSignals()
        walker = Walker(config: config); walker.startIdle(); if isHidden { walker.setPaused(true) }
        engine = EngineRunner(config: config)
        engine.onFinish = { [weak self] _ in self?.store.reload() }
        store.onChange = { [weak self] in self?.fortuneChanged() }
        watcher = FortuneWatcher { [weak self] in self?.checkFortune() }
        bubble.onClick = { [weak self] in self?.bubble.dismiss() }
        bubble.onDismiss = { [weak self] in guard let s = self else { return }; s.cardShowing = false; s.walker.endBubblePose(); s.speaker.stop() }
        asker = AskRunner(config: config)
        askPanel.onSubmit = { [weak self] q in self?.ask(q) }
        askPanel.onClose = { [weak self] in self?.walker.setPaused(false) }
        askPanel.placeholder = "\(animalKo)에게 물어보기 · Enter 전송 · Esc 닫기"
        engine.onFinish = { [weak self] _ in self?.store.reload(); self?.profileChanged() }
        if !FileManager.default.fileExists(atPath: Paths.natal) {
            Log.write("setup: natal.json 없음 → 설정 창")
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { [weak self] in self?.openSetup() }
        } else {
            checkFortune()
        }
        if args.contains("--snapshot-setup") {   // 시험: 설정 창을 화면에 띄우지 않고(포커스 안 뺏음) 그려서 out/snapshot-setup.png 로 저장 뒤 종료
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) {
                let w = SetupWindow(); w.load()
                if let v = w.contentView {
                    v.layoutSubtreeIfNeeded()
                    let img = NSImage(size: v.bounds.size)
                    w.effectiveAppearance.performAsCurrentDrawingAppearance {
                        img.lockFocus()
                        NSColor.windowBackgroundColor.setFill(); NSRect(origin: .zero, size: v.bounds.size).fill()
                        if let rep = v.bitmapImageRepForCachingDisplay(in: v.bounds) { v.cacheDisplay(in: v.bounds, to: rep); rep.draw(in: NSRect(origin: .zero, size: v.bounds.size)) }
                        img.unlockFocus()
                    }
                    if let t = img.tiffRepresentation, let r2 = NSBitmapImageRep(data: t), let png = r2.representation(using: .png, properties: [:]) { try? png.write(to: URL(fileURLWithPath: Paths.out + "/snapshot-setup.png")) }
                    // 컨트롤 렌더는 cacheDisplay가 못 그리는 게 있어(라벨·팝업) 배치는 프레임 표로 확인한다
                    let rows = v.subviews.map { "\(type(of: $0)) \(Int($0.frame.minX)),\(Int($0.frame.minY)) \(Int($0.frame.width))×\(Int($0.frame.height))" }
                    let outside = v.subviews.filter { !v.bounds.contains($0.frame) }.count
                    Log.write("snapshot-setup: subviews=\(v.subviews.count) outside=\(outside) size=\(v.bounds.size)\n  " + rows.joined(separator: "\n  "))
                }
                exit(0)
            }
        }
        tick = Timer.scheduledTimer(withTimeInterval: 1.0 / (sheet.smooth ? max(config.fps, 30) : max(config.fps, 2)), repeats: true) { [weak self] _ in self?.onTick() }
        tick?.tolerance = 0.02; RunLoop.main.add(tick!, forMode: .common)
        sched = Timer.scheduledTimer(withTimeInterval: 30, repeats: true) { [weak self] _ in self?.onSchedule() }
        RunLoop.main.add(sched!, forMode: .common)
        if args.contains("--snapshot") {
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) { [weak self] in
                self?.showCard(preview: false, manual: true)
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self?.snapshot(); exit(0) }
            }
        }
        if args.contains("--open-ask") {   // 시험: 입력창을 띄워 키 창·포커스 확인 뒤 스냅샷 → 종료
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) { [weak self] in
                guard let s = self else { return }
                s.openAsk()
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.8) {
                    let fr = s.askPanel.firstResponder.map { String(describing: type(of: $0)) } ?? "nil"
                    Log.write("open-ask: showing=\(s.askPanel.isShowing) key=\(s.askPanel.isKeyWindow) firstResponder=\(fr) frame=\(s.askPanel.frame)")
                    s.snapshot(); exit(s.askPanel.isShowing && s.askPanel.isKeyWindow ? 0 : 1)
                }
            }
        }
        if let i = args.firstIndex(of: "--ask"), i + 1 < args.count {   // 시험: 질문 → 답 말풍선 스냅샷(out/snapshot.png) → 종료
            let q = args[i + 1]
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) { [weak self] in
                self?.ask(q, snapshotAndExit: true)
            }
        }
    }

    func applicationWillTerminate(_ n: Notification) { saveState(); social.presence.remove(); Log.write("stop") }

    // ── 창·화면 ────────────────────────────────────────
    func setupWindow() {
        window = PetWindow(size: petSize)
        view = PetView(frame: NSRect(origin: .zero, size: petSize)); view.delegate = self
        window.contentView = view
        view.setSmooth(sheet.smooth); view.show(sheet.frame(.down, 1))
        placeInitial()
        if isHidden { Log.write("hidden: 숨김 상태로 시작(메뉴바 → 펫 보이기)") } else { window.orderFrontRegardless() }   // walker 는 아직 없음(아래서 만듦)
    }
    func targetScreen() -> NSScreen {
        if let i = Int(config.screen), i < NSScreen.screens.count { return NSScreen.screens[i] }
        return NSScreen.main ?? NSScreen.screens[0]
    }
    func walkRange() -> ClosedRange<CGFloat> {
        let v = targetScreen().visibleFrame
        return (v.minX)...(max(v.minX, v.maxX - petSize.width))
    }
    func anchoredY() -> CGFloat? {
        let v = targetScreen().visibleFrame
        switch config.anchor { case "bottom": return v.minY; case "top": return v.maxY - petSize.height; default: return nil }
    }
    func placeInitial() {
        let r = walkRange()
        var x = CGFloat(state.x ?? Double(r.lowerBound + (r.upperBound - r.lowerBound) * 0.7))
        x = min(max(x, r.lowerBound), r.upperBound)
        let y = anchoredY() ?? CGFloat(state.y ?? Double(targetScreen().visibleFrame.minY))
        window.setFrameOrigin(NSPoint(x: x, y: y))
        Log.write("place: win=\(window.frame) view=\(view.frame) screen=\(targetScreen().frame) visible=\(targetScreen().visibleFrame)")
    }
    func applicationDidChangeScreenParameters(_ n: Notification) { placeInitial(); Log.write("screen changed, repositioned") }

    // ── 틱 ─────────────────────────────────────────────
    func onTick() {
        let now = Date(); let dt = min(now.timeIntervalSince(lastTick), 0.5); lastTick = now
        let dx = walker.update(dt: dt)
        if dx != 0 {
            var o = window.frame.origin; o.x += dx
            let r = walkRange()
            if o.x <= r.lowerBound { o.x = r.lowerBound; walker.turnAround() }
            if o.x >= r.upperBound { o.x = r.upperBound; walker.turnAround() }
            window.setFrameOrigin(o)
        }
        socialTick()
        if sheet.smooth {
            let (d, blink, p) = motion.update(dt: dt, state: walker.state, dir: walker.dir)
            view.show((blink && d == .down) ? (sheet.blink ?? sheet.frame(d, walker.col)) : sheet.frame(d, walker.col)); view.apply(p)
        } else { view.show(sheet.frame(walker.dir, walker.col)) }
    }

    // ── 운세 ───────────────────────────────────────────
    func checkFortune() {
        store.reload()
        if store.stale {
            // 엔진이 아직 안 돌았거나 날짜가 넘어감
            engine.run()
        }
    }
    var animalKo: String { profile?.animal_ko ?? "용" }
    func profileChanged() {
        let old = (profile?.animal, profile?.element)
        profile = Profile.load()
        if (profile?.animal, profile?.element) != old {
            sheet = SpriteSheet.build(config: config, profile: profile); view.setSmooth(sheet.smooth)
            window.setContentSize(petSize); view.frame = NSRect(origin: .zero, size: petSize); placeInitial()
            askPanel.placeholder = "\(animalKo)에게 물어보기 · Enter 전송 · Esc 닫기"
            Log.write("profile: 외형 갱신 \(profile?.title ?? "-")")
        }
    }
    func openSetup() {
        if setup == nil { setup = SetupWindow(); setup?.onSaved = { [weak self] in self?.setupSaved() } }
        bubble.dismiss(); walker.setPaused(true)
        setup?.present()
    }
    func setupSaved() {
        walker.setPaused(false)
        state.lastCardDate = nil; saveState()
        engine.run(manual: true, extra: ["--force"])
        showOneLiner("원국 저장. 일진을 계산하는 중…", seconds: 20)
    }
    func fortuneChanged() {
        updateStatusTitle()
        guard let f = store.today else { return }
        if state.lastCardDate != f.date {
            state.lastCardDate = f.date; saveState()
            showCard(preview: false, manual: true)
        }
    }
    func updateStatusTitle() {
        statusItem.button?.title = (store.today?.statusTitle ?? "○ 일진") + (isHidden ? " 숨김" : "")
        statusItem.button?.toolTip = store.today?.headline ?? "오늘 일진을 아직 못 읽음"
    }

    // ── 말풍선 스케줄 ─────────────────────────────────
    func onSchedule() {
        guard !cardShowing, !bubble.isShowing, let f = store.today else { return }
        if isHidden { return }
        if let m = state.muteUntil, m > Date() { return }
        if config.isQuiet() { return }
        // 시진이 바뀌면 좋음·주의 시간대만 한 줄
        if config.hourNotes, let slot = f.currentSlot(), slot.branch != lastHourSlot {
            lastHourSlot = slot.branch
            if slot.grade != "neutral" {
                walker.setTalking(true)
                let line = "\(slot.from)~\(slot.to) \(slot.branch_ko)시 · \(Fortune.gradeKo(slot.grade))\(slot.note.map { ": \($0)" } ?? "")"
                showOneLiner(line); speakIfOn(line)
                state.lastBubbleAt = Date(); saveState()
                return
            }
        }
        let interval = config.bubbleIntervalMin * 60
        if let last = state.lastBubbleAt, Date().timeIntervalSince(last) < interval { return }
        let side = (state.lastSide == "good") ? "caution" : "good"
        let lines = (side == "good" ? f.good : f.caution) ?? []
        guard let line = lines.randomElement() else { return }
        walker.setTalking(true)
        showOneLiner("\(side == "good" ? "좋은 점" : "주의") · \(line)")
        speakIfOn(line)
        state.lastSide = side; state.lastBubbleAt = Date(); saveState()
    }
    var isHidden: Bool { state.hidden ?? false }
    /// 숨기기/보이기. 숨기면 말풍선·입력창을 닫고 걷기도 멈춘다. 메뉴바 제목에 「숨김」이 붙는다.
    func setHidden(_ on: Bool) {
        state.hidden = on ? true : nil; saveState()
        if on { bubble.dismiss(); if askPanel.isShowing { askPanel.dismiss() }; walker.setPaused(true); window.orderOut(nil) }
        else { window.orderFrontRegardless(); walker.setPaused(false) }
        updateStatusTitle(); Log.write("hidden: \(on)")
    }
    func revealIfHidden() { if isHidden { setHidden(false) } }
    func showOneLiner(_ text: String, seconds: Double? = nil) {
        revealIfHidden()
        let a = NSAttributedString(string: text, attributes: [.font: NSFont.systemFont(ofSize: 13), .foregroundColor: NSColor.labelColor])
        bubble.present(a, over: window, maxWidth: config.bubbleMaxWidth, tailUp: config.anchor == "top", seconds: seconds ?? config.oneLinerSec)
    }
    /// 예정 말풍선과 같은 한 줄을 지금 바로(메뉴 「한마디 해줘」)
    func sayOneLiner() {
        guard let f = store.today else { showOneLiner("오늘 일진을 아직 못 읽었어"); return }
        let side = (state.lastSide == "good") ? "caution" : "good"
        let lines = (side == "good" ? f.good : f.caution) ?? []
        let line = lines.randomElement() ?? f.one_liner ?? f.headline ?? "오늘은 평범한 날"
        walker.setTalking(true)
        showOneLiner("\(side == "good" ? "좋은 점" : "주의") · \(line)")
        speakIfOn(line)
        state.lastSide = side; saveState()
    }
    func showCard(preview: Bool, manual: Bool) {
        revealIfHidden()
        let f = preview ? store.tomorrow : store.today
        let text: NSAttributedString
        if let f = f { text = f.cardText(preview: preview) }
        else {
            let msg = preview ? "내일 일진이 아직 없음" : (engine.running ? "오늘 일진을 읽는 중… (엔진 실행)" : "오늘 일진이 아직 없음. 메뉴에서 「엔진 지금 실행」")
            text = NSAttributedString(string: msg, attributes: [.font: NSFont.systemFont(ofSize: 13), .foregroundColor: NSColor.labelColor])
        }
        cardShowing = true; walker.setReading(true)
        bubble.present(text, over: window, maxWidth: config.bubbleMaxWidth, tailUp: config.anchor == "top", seconds: config.cardSec)
    }

    // ── 말 걸기 ───────────────────────────────────────
    func openAsk() {
        revealIfHidden()
        bubble.dismiss(); speaker.stop()
        walker.setPaused(true)
        askPanel.present(over: window, tailUp: config.anchor == "top", width: min(config.askMaxWidth, 360))
    }
    func ask(_ q: String, snapshotAndExit: Bool = false) {
        walker.setReading(true)
        showOneLiner("…", seconds: config.askTimeoutSec + 5)
        asker.ask(q, history: askHistory) { [weak self] ans, err in
            guard let s = self else { return }
            guard let a = ans else {
                Log.write("ask: 실패 \(err ?? "?")"); s.walker.endBubblePose()
                s.showOneLiner("답을 못 만들었어: \((err ?? "?").prefix(120)). 로그: out/ask.log · out/pet.log", seconds: 20)
                if snapshotAndExit { DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { s.snapshot(); exit(1) } }
                return
            }
            Log.write("ask: 답 \(a.text.count)자 mood=\(a.mood) source=\(a.source) cost=\(a.cost.map { String(format: "%.4f", $0) } ?? "-")")
            s.askHistory.append(["q": q, "a": a.text]); if s.askHistory.count > 6 { s.askHistory.removeFirst() }
            s.walker.setTalking(true)
            s.showAnswer(q: q, a: a)
            s.speakIfOn(a.text)
            if snapshotAndExit { DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) { s.snapshot(); exit(0) } }
        }
    }
    func showAnswer(q: String, a: AskRunner.Answer) {
        let s = NSMutableAttributedString()
        let para = NSMutableParagraphStyle(); para.lineSpacing = 2; para.paragraphSpacing = 4
        s.append(NSAttributedString(string: "Q. \(q)\n", attributes: [.font: NSFont.systemFont(ofSize: 11), .foregroundColor: NSColor.secondaryLabelColor, .paragraphStyle: para]))
        let mark = a.mood == "good" ? "🟢 " : (a.mood == "caution" ? "🔴 " : "")
        s.append(NSAttributedString(string: mark + a.text, attributes: [.font: NSFont.systemFont(ofSize: 13), .foregroundColor: NSColor.labelColor, .paragraphStyle: para]))
        if a.source != "claude" { s.append(NSAttributedString(string: "\n※ 템플릿 답(Claude 실패)", attributes: [.font: NSFont.systemFont(ofSize: 11), .foregroundColor: NSColor.secondaryLabelColor])) }
        bubble.present(s, over: window, maxWidth: config.askMaxWidth, tailUp: config.anchor == "top", seconds: config.askAnswerSec)
    }
    var speakOn: Bool { state.speak ?? false }
    func speakIfOn(_ text: String) { if speakOn { speaker.speak(text, voice: config.speakVoice, rate: config.speakRate) } }

    // ── PetViewDelegate ───────────────────────────────
    func petClicked() { if bubble.isShowing { bubble.dismiss() } else { showCard(preview: false, manual: true) } }
    func petAskRequested() { if askPanel.isShowing { askPanel.dismiss() } else { openAsk() } }
    func petRightClicked(at p: NSPoint) { let m = buildMenu(); m.popUp(positioning: nil, at: p, in: view) }
    func petDragBegan() { bubble.dismiss(); walker.setPaused(true) }
    func petDragEnded() {
        social.cooldown.removeAll()   // 옆에 끌어다 놓으면 바로 인사
        var o = window.frame.origin
        let r = walkRange(); o.x = min(max(o.x, r.lowerBound), r.upperBound)
        if let y = anchoredY() { o.y = y }
        window.setFrameOrigin(o)
        state.x = Double(o.x); state.y = Double(o.y); saveState()
        walker.setPaused(false)
    }
    func saveState() { state.save() }

    // ── 상태바·메뉴 ───────────────────────────────────
    func setupStatusItem() {
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        statusItem.button?.title = "○ 일진"
        let m = NSMenu(); m.delegate = self; statusItem.menu = m
        statusItem.isVisible = true
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) { [weak self] in
            guard let s = self else { return }
            Log.write("statusitem: visible=\(s.statusItem.isVisible) len=\(s.statusItem.length) win=\(s.statusItem.button?.window.map { "\($0.frame) level=\($0.level.rawValue) onscreen=\($0.isVisible)" } ?? "nil")")
        }
    }
    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()
        for it in buildMenu().items { menu.addItem(it.copy() as! NSMenuItem) }
    }
    func buildMenu() -> NSMenu {
        let m = NSMenu()
        func add(_ t: String, _ sel: Selector?, _ key: String = "", enabled: Bool = true) -> NSMenuItem {
            let i = NSMenuItem(title: t, action: sel, keyEquivalent: key); i.target = self; i.isEnabled = enabled; m.addItem(i); return i
        }
        if let f = store.today { let h = add("\(f.statusTitle) \(f.ganji_ko ?? "") · \(f.gradeKo) \(f.score.map { String(format: "(%+.1f)", $0) } ?? "")", nil); h.isEnabled = false }
        _ = add("오늘 카드 보기", #selector(actCard))
        _ = add("내일 미리보기", #selector(actTomorrow), enabled: store.tomorrow != nil)
        _ = add("오늘 시간대 보기", #selector(actHours), enabled: store.today?.hours != nil)
        _ = add("내 원국 요약", #selector(actProfile), enabled: profile != nil)
        m.addItem(.separator())
        _ = add("말 걸기… (⌥클릭·더블클릭)", #selector(actAsk), "a", enabled: !asker.running)
        _ = add("한마디 해줘", #selector(actSay))
        _ = add("내년 운세 물어보기", #selector(actNextYear), enabled: !asker.running)
        let peers = social.presence.peers
        if !peers.isEmpty { _ = add(peers.count == 1 ? "\(peers[0].name)에게 가기" : "다른 펫에게 가기(\(peers.count)마리)", #selector(actVisit)) }
        let sp = add(speakOn ? "소리로 말하기 끄기" : "소리로 말하기 켜기(\(config.speakVoice))", #selector(actSpeak)); sp.state = speakOn ? .on : .off
        m.addItem(.separator())
        let fb = NSMenuItem(title: "오늘 체감 기록(−5~+5)", action: nil, keyEquivalent: "")
        let sub = NSMenu()
        for v in stride(from: 5, through: -5, by: -1) {
            let i = NSMenuItem(title: String(format: "%+d", v), action: #selector(actFeedback(_:)), keyEquivalent: ""); i.target = self; i.tag = v; sub.addItem(i)
        }
        fb.submenu = sub; m.addItem(fb)
        m.addItem(.separator())
        let muted = (state.muteUntil ?? .distantPast) > Date()
        _ = add(muted ? "조용히 해제" : "1시간 조용히", #selector(actMute))
        _ = add(isHidden ? "펫 보이기" : "펫 숨기기(메뉴바에서 다시 보이기)", #selector(actHide), "h")
        _ = add("엔진 지금 실행(Claude)", #selector(actEngine), enabled: !engine.running)
        _ = add("일진 다시 읽기", #selector(actReload))
        m.addItem(.separator())
        _ = add("원국 설정…", #selector(actSetup))
        _ = add("설정 파일 열기", #selector(actOpenConfig))
        _ = add("로그 열기", #selector(actOpenLog))
        _ = add("펫 위치 초기화", #selector(actResetPos))
        m.addItem(.separator())
        _ = add("종료", #selector(actQuit), "q")
        return m
    }
    @objc func actCard() { showCard(preview: false, manual: true) }
    @objc func actHours() {
        guard let f = store.today else { return }
        cardShowing = true; walker.setReading(true)
        bubble.present(f.hoursText(), over: window, maxWidth: config.askMaxWidth, tailUp: config.anchor == "top", seconds: config.cardSec)
    }
    @objc func actProfile() {
        guard let p = profile else { return }
        let fav = (p.favorable ?? []).joined(separator: "·"), unfav = (p.unfavorable ?? []).joined(separator: "·")
        let t = "\(p.name)의 일주 \(p.day_pillar)(\(p.day_pillar_ko ?? "")) → \(p.title)\n희신 \(fav) · 기신 \(unfav) (\(p.favorable_source ?? ""))\n\(p.yongshin_summary ?? "")"
        cardShowing = true; walker.setReading(true)
        showOneLiner(t, seconds: config.cardSec)
    }
    @objc func actSetup() { openSetup() }
    @objc func actAsk() { openAsk() }
    @objc func actSay() { sayOneLiner() }
    @objc func actNextYear() { bubble.dismiss(); ask("내년 운세는 어때? 좋은 달이랑 조심할 달 알려줘") }
    @objc func actSpeak() {
        state.speak = !speakOn; saveState()
        if speakOn { speaker.speak("켰어. 이제 말풍선을 읽어 줄게.", voice: config.speakVoice, rate: config.speakRate) } else { speaker.stop() }
    }
    @objc func actTomorrow() { showCard(preview: true, manual: true) }
    @objc func actMute() {
        if (state.muteUntil ?? .distantPast) > Date() { state.muteUntil = nil } else { state.muteUntil = Date().addingTimeInterval(3600); bubble.dismiss() }
        saveState()
    }
    @objc func actHide() { setHidden(!isHidden) }
    @objc func actVisit() { visitPeer() }
    @objc func actEngine() { engine.run(manual: true, extra: ["--force"]) ; showOneLiner("엔진 실행 중… 잠시 뒤 갱신") }
    @objc func actReload() { store.reload(); updateStatusTitle() }
    @objc func actOpenConfig() {
        if !FileManager.default.fileExists(atPath: Paths.config) { writeDefaultConfig() }
        NSWorkspace.shared.open(URL(fileURLWithPath: Paths.config))
    }
    @objc func actOpenLog() { NSWorkspace.shared.open(URL(fileURLWithPath: Log.path)) }
    @objc func actResetPos() { state.x = nil; state.y = nil; saveState(); placeInitial() }
    @objc func actQuit() { NSApp.terminate(nil) }
    @objc func actFeedback(_ sender: NSMenuItem) {
        let v = sender.tag
        let p = Process(); p.executableURL = URL(fileURLWithPath: Paths.root + "/.venv/bin/python")
        p.arguments = [Paths.root + "/scripts/feedback.py", "--felt", String(v)]
        p.currentDirectoryURL = URL(fileURLWithPath: Paths.root)
        let log = FileHandle(forWritingAtPath: Log.path); log?.seekToEndOfFile(); p.standardOutput = log; p.standardError = log
        do { try p.run(); showOneLiner(String(format: "체감 %+d 기록했음", v)) } catch { Log.write("feedback: \(error)") }
    }
    func writeDefaultConfig() {
        let s = """
        {
          "_doc": "펫 설정. 빈 항목은 기본값. character: auto(일주 동물+일간 오행 색) | dragon 등 동물 이름(원래 색) | pixel-agent. size: 펫 높이(pt). claudePath: Claude Code 경로(비우면 자동 탐색).",
          "claudePath": null,
          "character": "auto",
          "spriteRoot": null,
          "outfit": {"body": "flat", "eyes": "plain", "eyeRows": "bottom", "hair": "short", "top": "tshirt", "pants": "jeans", "shoes": "sneakers", "full": null, "jacket": null, "hat": null, "palettes": {}},
          "size": 150, "fps": 8, "anchor": "bottom", "screen": "main",
          "walkSpeed": 40, "idleSec": [2, 12], "walkSec": [3, 10],
          "bubbleIntervalMin": 90, "oneLinerSec": 12, "cardSec": 60, "bubbleMaxWidth": 320,
          "quietHours": [{"from": "22:00", "to": "08:00"}],
          "engineCommand": [".venv/bin/python", "scripts/daily.py"], "engineTimeoutSec": 240, "engineMinIntervalSec": 300,
          "askCommand": [".venv/bin/python", "scripts/ask.py"], "askTimeoutSec": 100, "askAnswerSec": 90, "askMaxWidth": 360,
          "speakVoice": "Yuna", "speakRate": 200
        }
        """
        try? s.write(toFile: Paths.config, atomically: true, encoding: .utf8)
    }

    // ── 시그널·스냅샷 ────────────────────────────────
    func setupSignals() {
        for (sig, act) in [(SIGUSR1, 0), (SIGTERM, 1), (SIGINT, 1)] {
            signal(sig, SIG_IGN)
            let s = DispatchSource.makeSignalSource(signal: sig, queue: .main)
            s.setEventHandler { [weak self] in if act == 0 { self?.snapshot() } else { NSApp.terminate(nil) } }
            s.resume(); sigSources.append(s)
        }
    }
    /// 현재 펫 프레임 + 말풍선을 out/snapshot.png 로 (화면 캡처 권한 없이 자체 렌더)
    func snapshot() {
        let petF = window.frame
        var union = petF
        var bubbleRep: NSBitmapImageRep? = nil
        if bubble.isShowing {
            union = union.union(bubble.frame)
            if let rep = bubble.bubbleView.bitmapImageRepForCachingDisplay(in: bubble.bubbleView.bounds) {
                bubble.bubbleView.cacheDisplay(in: bubble.bubbleView.bounds, to: rep); bubbleRep = rep
            }
        }
        var askRep: NSBitmapImageRep? = nil
        if askPanel.isShowing, let v = askPanel.contentView, let rep = v.bitmapImageRepForCachingDisplay(in: v.bounds) {
            v.cacheDisplay(in: v.bounds, to: rep); askRep = rep; union = union.union(askPanel.frame)
        }
        union = union.insetBy(dx: -8, dy: -8)
        let img = NSImage(size: union.size)
        img.lockFocus()
        NSColor(calibratedWhite: 0.92, alpha: 1).setFill(); NSRect(origin: .zero, size: union.size).fill()
        NSGraphicsContext.current?.imageInterpolation = sheet.smooth ? .high : .none
        if let comp = view.composite() { NSImage(cgImage: comp, size: petSize).draw(in: NSRect(x: petF.minX - union.minX, y: petF.minY - union.minY, width: petSize.width, height: petSize.height)) }
        if let rep = bubbleRep {
            let bf = bubble.frame
            rep.draw(in: NSRect(x: bf.minX - union.minX, y: bf.minY - union.minY, width: bf.width, height: bf.height))
        }
        if let rep = askRep {
            let af = askPanel.frame
            rep.draw(in: NSRect(x: af.minX - union.minX, y: af.minY - union.minY, width: af.width, height: af.height))
        }
        img.unlockFocus()
        if let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff), let png = rep.representation(using: .png, properties: [:]) {
            try? png.write(to: URL(fileURLWithPath: Paths.out + "/snapshot.png"))
            Log.write("snapshot: out/snapshot.png pet=\(Int(petF.minX)),\(Int(petF.minY)) dir=\(walker.dir) col=\(walker.col) bubble=\(bubble.isShowing)")
        }
    }
}
