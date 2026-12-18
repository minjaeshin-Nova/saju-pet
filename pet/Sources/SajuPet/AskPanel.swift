import AppKit

/// 펫에게 말 거는 입력창(펫 창의 child). Enter 전송 · Esc 닫기.
final class AskPanel: NSPanel, NSTextFieldDelegate {
    private let box = AskBoxView(frame: NSRect(x: 0, y: 0, width: 320, height: 46))
    private let field = NSTextField(frame: .zero)
    var onSubmit: ((String) -> Void)?
    var onClose: (() -> Void)?
    var isShowing: Bool { isVisible }
    var placeholder: String { get { field.placeholderString ?? "" } set { field.placeholderString = newValue } }

    init() {
        super.init(contentRect: box.frame, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        isOpaque = false; backgroundColor = .clear; hasShadow = true
        level = .floating
        collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]
        hidesOnDeactivate = false; isReleasedWhenClosed = false
        becomesKeyOnlyIfNeeded = false
        contentView = box
        field.frame = NSRect(x: 14, y: 12, width: box.frame.width - 28, height: 22)
        field.font = NSFont.systemFont(ofSize: 13)
        field.placeholderString = "용에게 물어보기 · Enter 전송 · Esc 닫기"
        field.isBordered = false; field.drawsBackground = false; field.focusRingType = .none
        field.lineBreakMode = .byTruncatingTail; field.usesSingleLineMode = true
        field.delegate = self
        box.addSubview(field)
    }
    override var canBecomeKey: Bool { true }
    override var canBecomeMain: Bool { false }

    func present(over pet: NSWindow, tailUp: Bool, width: CGFloat) {
        let w = max(240, width)
        box.setFrameSize(NSSize(width: w, height: 46))
        field.frame = NSRect(x: 14, y: 12, width: w - 28, height: 22)
        let petF = pet.frame
        let vis = (pet.screen ?? NSScreen.main)?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1440, height: 900)
        var x = petF.midX - w / 2
        x = max(vis.minX + 4, min(x, vis.maxX - w - 4))
        let y = tailUp ? petF.minY - 46 - 6 : petF.maxY + 6
        if parent == nil { pet.addChildWindow(self, ordered: .above) }
        setFrame(NSRect(x: x, y: y, width: w, height: 46), display: true)
        field.stringValue = ""
        NSApp.activate(ignoringOtherApps: true)
        makeKeyAndOrderFront(nil)
        field.becomeFirstResponder()
    }
    func dismiss() {
        let was = isVisible
        parent?.removeChildWindow(self)
        orderOut(nil)
        if was { onClose?() }
    }

    func control(_ control: NSControl, textView: NSTextView, doCommandBy sel: Selector) -> Bool {
        if sel == #selector(NSResponder.insertNewline(_:)) {
            let q = field.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)
            if !q.isEmpty { dismiss(); onSubmit?(q) }
            return true
        }
        if sel == #selector(NSResponder.cancelOperation(_:)) { dismiss(); return true }
        return false
    }
}

final class AskBoxView: NSView {
    override var isFlipped: Bool { false }
    override func draw(_ dirtyRect: NSRect) {
        let r = bounds.insetBy(dx: 0.5, dy: 0.5)
        let p = NSBezierPath(roundedRect: r, xRadius: 12, yRadius: 12)
        NSColor.windowBackgroundColor.withAlphaComponent(0.98).setFill(); p.fill()
        NSColor.controlAccentColor.withAlphaComponent(0.8).setStroke(); p.lineWidth = 1.5; p.stroke()
    }
}

/// ask.py 실행(stdin JSON → stdout JSON). 한 번에 하나만.
final class AskRunner {
    struct Answer { let text: String; let mood: String; let source: String; let cost: Double? }
    private var proc: Process?
    let config: PetConfig
    init(config: PetConfig) { self.config = config }
    var running: Bool { proc?.isRunning ?? false }

    func ask(_ question: String, history: [[String: String]], done: @escaping (Answer?, String?) -> Void) {
        if running { done(nil, "아직 지난 질문에 답하는 중"); return }
        var cmd = config.askCommand
        guard !cmd.isEmpty else { done(nil, "askCommand 비어 있음"); return }
        if !cmd[0].hasPrefix("/") { cmd[0] = Paths.root + "/" + cmd[0] }
        let p = Process()
        p.executableURL = URL(fileURLWithPath: cmd[0]); p.arguments = Array(cmd.dropFirst())
        p.currentDirectoryURL = URL(fileURLWithPath: Paths.root)
        var env = ProcessInfo.processInfo.environment
        env["PATH"] = NSString(string: "~/.local/bin").expandingTildeInPath + ":/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
        env["HOME"] = NSHomeDirectory(); p.environment = env
        let inPipe = Pipe(), outPipe = Pipe()
        p.standardInput = inPipe; p.standardOutput = outPipe
        p.standardError = FileHandle(forWritingAtPath: Log.path) ?? FileHandle.standardError
        (p.standardError as? FileHandle)?.seekToEndOfFile()
        guard let payload = try? JSONSerialization.data(withJSONObject: ["question": question, "history": history]) else { done(nil, "payload"); return }
        p.terminationHandler = { pr in
            let data = outPipe.fileHandleForReading.readDataToEndOfFile()
            DispatchQueue.main.async {
                guard pr.terminationStatus == 0, let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                      let text = obj["answer"] as? String else {
                    done(nil, "ask.py 종료 code=\(pr.terminationStatus)"); return
                }
                done(Answer(text: text, mood: obj["mood"] as? String ?? "neutral", source: obj["source"] as? String ?? "?", cost: obj["cost_usd"] as? Double), nil)
            }
        }
        do { try p.run() } catch { done(nil, "실행 실패 \(error)"); return }
        proc = p
        inPipe.fileHandleForWriting.write(payload); try? inPipe.fileHandleForWriting.close()
        Log.write("ask: 시작 (\(question.count)자)")
        DispatchQueue.main.asyncAfter(deadline: .now() + config.askTimeoutSec) { [weak self] in
            if let q = self?.proc, q === p, q.isRunning { Log.write("ask: 타임아웃, 종료"); q.terminate() }
        }
    }
}

/// macOS say 로 읽어 주기. 새 문장이 오면 이전 것은 끊는다.
final class Speaker {
    private var proc: Process?
    func speak(_ text: String, voice: String, rate: Int) {
        stop()
        let p = Process(); p.executableURL = URL(fileURLWithPath: "/usr/bin/say")
        p.arguments = ["-v", voice, "-r", String(rate), text]
        do { try p.run(); proc = p } catch { Log.write("say: \(error)") }
    }
    func stop() { if let p = proc, p.isRunning { p.terminate() }; proc = nil }
}
