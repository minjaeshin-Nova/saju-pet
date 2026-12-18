import AppKit

/// 첫 실행·메뉴 「원국 설정」: 생년월일시·성별·야자시·출생지를 받아 data/natal.json(600)에 쓴다.
/// 이 창 밖으로는 생년월일이 나가지 않는다(엔진이 out/profile.json 에 일주·동물만 쓴다).
final class SetupWindow: NSWindow {
    private let nameField = NSTextField(string: "")
    private let datePicker = NSDatePicker()
    private let timePicker = NSDatePicker()
    private let hourUnknown = NSButton(checkboxWithTitle: "태어난 시간을 모름(시주 없이 계산)", target: nil, action: nil)
    private let gender = NSPopUpButton(frame: .zero, pullsDown: false)
    private let lateZi = NSButton(checkboxWithTitle: "23시 이후 출생은 다음 날 일주로(끄면 야자시: 일주는 당일)", target: nil, action: nil)
    private let place = NSPopUpButton(frame: .zero, pullsDown: false)
    private let note = NSTextField(wrappingLabelWithString: "")
    private let saveButton = NSButton(title: "저장하고 일진 계산", target: nil, action: nil)
    var onSaved: (() -> Void)?
    static let places: [(String, Double)] = [("서울·경기 (127.5°E)", 127.5), ("부산·울산 (129.0°E)", 129.0), ("대구 (128.6°E)", 128.6), ("광주 (126.9°E)", 126.9),
                                            ("대전 (127.4°E)", 127.4), ("강릉 (128.9°E)", 128.9), ("제주 (126.5°E)", 126.5), ("인천 (126.7°E)", 126.7)]

    init() {
        super.init(contentRect: NSRect(x: 0, y: 0, width: 440, height: 400), styleMask: [.titled, .closable], backing: .buffered, defer: false)
        title = "사주 펫 · 원국 설정"
        isReleasedWhenClosed = false
        let v = NSView(frame: contentRect(forFrameRect: frame)); contentView = v
        var y: CGFloat = v.bounds.height - 44
        func row(_ label: String, _ ctl: NSView, height: CGFloat = 24) {
            let l = NSTextField(labelWithString: label); l.frame = NSRect(x: 20, y: y, width: 110, height: 20); l.alignment = .right
            ctl.frame = NSRect(x: 140, y: y - 2, width: 280, height: height)
            v.addSubview(l); v.addSubview(ctl); y -= height + 12
        }
        nameField.placeholderString = "펫이 부를 이름"
        row("이름", nameField)
        datePicker.datePickerStyle = .textField; datePicker.datePickerElements = [.yearMonthDay]
        datePicker.minDate = Calendar.current.date(from: DateComponents(year: 1900, month: 1, day: 1)); datePicker.maxDate = Date()
        datePicker.dateValue = Calendar.current.date(from: DateComponents(year: 1990, month: 1, day: 1)) ?? Date()
        row("생년월일(양력)", datePicker)
        timePicker.datePickerStyle = .textField; timePicker.datePickerElements = [.hourMinute]
        timePicker.dateValue = Calendar.current.date(from: DateComponents(year: 2000, month: 1, day: 1, hour: 12, minute: 0)) ?? Date()
        row("태어난 시각", timePicker)
        hourUnknown.target = self; hourUnknown.action = #selector(toggleHour)
        row("", hourUnknown)
        gender.addItems(withTitles: ["남", "여"])
        row("성별(대운 방향)", gender)
        for (n, _) in SetupWindow.places { place.addItem(withTitle: n) }
        row("출생지(진태양시)", place)
        lateZi.state = .on
        row("", lateZi, height: 36)
        note.stringValue = "저장 위치: data/natal.json (내 계정만 읽기). 표준시·서머타임 보정은 자동. 희신·기신은 억부·조후로 추정하고 natal.json의 favorable_elements로 덮어쓸 수 있음."
        note.font = NSFont.systemFont(ofSize: 11); note.textColor = .secondaryLabelColor
        note.frame = NSRect(x: 20, y: 56, width: 400, height: 48); v.addSubview(note)
        saveButton.target = self; saveButton.action = #selector(save); saveButton.keyEquivalent = "\r"
        saveButton.frame = NSRect(x: 240, y: 16, width: 180, height: 30); v.addSubview(saveButton)
    }

    @objc private func toggleHour() { timePicker.isEnabled = hourUnknown.state == .off }

    /// 기존 natal.json 값으로 채움(있을 때)
    func load() {
        guard let d = FileManager.default.contents(atPath: Paths.natal),
              let j = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return }
        nameField.stringValue = j["name"] as? String ?? ""
        if let b = j["birth_local"] as? String, b.count >= 16 {
            let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd'T'HH:mm"; f.timeZone = TimeZone.current
            if let dt = f.date(from: b) { datePicker.dateValue = dt; timePicker.dateValue = dt }
        }
        hourUnknown.state = (j["hour_unknown"] as? Bool ?? false) ? .on : .off; toggleHour()
        gender.selectItem(at: (j["gender"] as? String) == "F" ? 1 : 0)
        lateZi.state = (j["late_zi_next_day"] as? Bool ?? true) ? .on : .off
        if let lon = j["longitude"] as? Double, let i = SetupWindow.places.firstIndex(where: { abs($0.1 - lon) < 0.05 }) { place.selectItem(at: i) }
    }

    func present() {
        load()
        center(); NSApp.activate(ignoringOtherApps: true); makeKeyAndOrderFront(nil)
    }

    @objc private func save() {
        let cal = Calendar.current
        let dc = cal.dateComponents([.year, .month, .day], from: datePicker.dateValue)
        let tc = cal.dateComponents([.hour, .minute], from: timePicker.dateValue)
        let unknown = hourUnknown.state == .on
        let hh = unknown ? 12 : (tc.hour ?? 12), mm = unknown ? 0 : (tc.minute ?? 0)
        let birth = String(format: "%04d-%02d-%02dT%02d:%02d", dc.year ?? 1990, dc.month ?? 1, dc.day ?? 1, hh, mm)
        var existing: [String: Any] = [:]
        if let d = FileManager.default.contents(atPath: Paths.natal), let j = try? JSONSerialization.jsonObject(with: d) as? [String: Any] { existing = j }
        var j = existing
        j["_comment"] = "개인정보. 이 파일 밖(메모리·로그·today.json·프롬프트)으로 생년월일시를 내보내지 않는다. late_zi_next_day: true=23시 이후 다음 날 일주, false=야자시(일주 당일). time_correction_minutes: null이면 표준시·서머타임·경도로 자동."
        j["name"] = nameField.stringValue.trimmingCharacters(in: .whitespaces).isEmpty ? "친구" : nameField.stringValue.trimmingCharacters(in: .whitespaces)
        j["birth_local"] = birth; j["timezone"] = "Asia/Seoul"
        j["time_correction_minutes"] = existing["time_correction_minutes"] is NSNumber ? existing["time_correction_minutes"] : NSNull()
        j["longitude"] = SetupWindow.places[max(0, place.indexOfSelectedItem)].1
        j["gender"] = gender.indexOfSelectedItem == 1 ? "F" : "M"
        j["late_zi_next_day"] = lateZi.state == .on
        j["hour_unknown"] = unknown
        if j["favorable_elements"] == nil { j["favorable_elements"] = NSNull() }
        j.removeValue(forKey: "expected_pillars")
        guard let data = try? JSONSerialization.data(withJSONObject: j, options: [.prettyPrinted, .sortedKeys]) else { return }
        try? FileManager.default.createDirectory(atPath: Paths.data, withIntermediateDirectories: true)
        let ok = FileManager.default.createFile(atPath: Paths.natal, contents: data, attributes: [.posixPermissions: 0o600])
        try? FileManager.default.setAttributes([.posixPermissions: 0o600], ofItemAtPath: Paths.natal)
        Log.write("setup: natal.json \(ok ? "저장" : "저장 실패") (내용은 기록하지 않음)")
        if ok { close(); onSaved?() }
    }
}
