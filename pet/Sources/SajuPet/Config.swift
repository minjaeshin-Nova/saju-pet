import Foundation

struct Outfit: Codable {
    var body = "flat"            // flat | bust
    var eyes = "plain"           // plain | lashes | lidded | stern
    var eyeRows = "bottom"       // bottom | top | both
    var hair: String? = "short"
    var top: String? = "tshirt"
    var pants: String? = "jeans"
    var full: String? = nil
    var shoes: String? = "sneakers"
    var jacket: String? = nil
    var hat: String? = nil
    var palettes: [String: String] = [:]   // 파츠 → 팔레트 이름. 없으면 Original(있을 때)

    init() {}
    init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        body = try c.decodeIfPresent(String.self, forKey: .body) ?? body
        eyes = try c.decodeIfPresent(String.self, forKey: .eyes) ?? eyes
        eyeRows = try c.decodeIfPresent(String.self, forKey: .eyeRows) ?? eyeRows
        hair = try c.decodeIfPresent(String.self, forKey: .hair) ?? hair
        top = try c.decodeIfPresent(String.self, forKey: .top) ?? top
        pants = try c.decodeIfPresent(String.self, forKey: .pants) ?? pants
        full = try c.decodeIfPresent(String.self, forKey: .full)
        shoes = try c.decodeIfPresent(String.self, forKey: .shoes) ?? shoes
        jacket = try c.decodeIfPresent(String.self, forKey: .jacket)
        hat = try c.decodeIfPresent(String.self, forKey: .hat)
        palettes = try c.decodeIfPresent([String: String].self, forKey: .palettes) ?? [:]
    }
}

struct QuietHours: Codable { var from: String; var to: String }

struct PetConfig: Codable {
    var character = "auto"         // auto(일주 동물+일간 색) | dragon 등 동물 이름 | pixel-agent | 절대 경로
    var spriteRoot: String? = nil
    var outfit = Outfit()
    var size = 150                 // 펫 높이(pt). 0이면 scale×칸
    var scale = 4                  // size 가 0일 때만: 도트 배율
    var fps = 8.0
    var anchor = "bottom"          // bottom | top | free
    var screen = "main"            // main | 0,1,...
    var walkSpeed = 40.0           // pt/s
    var idleSec: [Double] = [2, 12]
    var walkSec: [Double] = [3, 10]
    var bubbleIntervalMin = 90.0
    var oneLinerSec = 12.0
    var cardSec = 60.0
    var bubbleMaxWidth = 320.0
    var quietHours: [QuietHours] = [QuietHours(from: "22:00", to: "08:00")]
    var engineCommand: [String] = [".venv/bin/python", "scripts/daily.py"]
    var engineTimeoutSec = 240.0
    var engineMinIntervalSec = 300.0
    var askCommand: [String] = [".venv/bin/python", "scripts/ask.py"]
    var askTimeoutSec = 100.0
    var askAnswerSec = 90.0        // 답 말풍선 유지(클릭하면 바로 닫힘)
    var askMaxWidth = 360.0
    var speakVoice = "Yuna"        // say -v 목소리. 켜고 끄기는 메뉴(상태 파일에 저장)
    var speakRate = 200
    var hourNotes = true           // 시진이 바뀔 때 좋음·주의 시간대면 한 줄

    init() {}
    init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        character = try c.decodeIfPresent(String.self, forKey: .character) ?? character
        spriteRoot = try c.decodeIfPresent(String.self, forKey: .spriteRoot)
        outfit = try c.decodeIfPresent(Outfit.self, forKey: .outfit) ?? outfit
        size = try c.decodeIfPresent(Int.self, forKey: .size) ?? size
        scale = try c.decodeIfPresent(Int.self, forKey: .scale) ?? scale
        fps = try c.decodeIfPresent(Double.self, forKey: .fps) ?? fps
        anchor = try c.decodeIfPresent(String.self, forKey: .anchor) ?? anchor
        screen = try c.decodeIfPresent(String.self, forKey: .screen) ?? screen
        walkSpeed = try c.decodeIfPresent(Double.self, forKey: .walkSpeed) ?? walkSpeed
        idleSec = try c.decodeIfPresent([Double].self, forKey: .idleSec) ?? idleSec
        walkSec = try c.decodeIfPresent([Double].self, forKey: .walkSec) ?? walkSec
        bubbleIntervalMin = try c.decodeIfPresent(Double.self, forKey: .bubbleIntervalMin) ?? bubbleIntervalMin
        oneLinerSec = try c.decodeIfPresent(Double.self, forKey: .oneLinerSec) ?? oneLinerSec
        cardSec = try c.decodeIfPresent(Double.self, forKey: .cardSec) ?? cardSec
        bubbleMaxWidth = try c.decodeIfPresent(Double.self, forKey: .bubbleMaxWidth) ?? bubbleMaxWidth
        quietHours = try c.decodeIfPresent([QuietHours].self, forKey: .quietHours) ?? quietHours
        engineCommand = try c.decodeIfPresent([String].self, forKey: .engineCommand) ?? engineCommand
        engineTimeoutSec = try c.decodeIfPresent(Double.self, forKey: .engineTimeoutSec) ?? engineTimeoutSec
        engineMinIntervalSec = try c.decodeIfPresent(Double.self, forKey: .engineMinIntervalSec) ?? engineMinIntervalSec
        askCommand = try c.decodeIfPresent([String].self, forKey: .askCommand) ?? askCommand
        askTimeoutSec = try c.decodeIfPresent(Double.self, forKey: .askTimeoutSec) ?? askTimeoutSec
        askAnswerSec = try c.decodeIfPresent(Double.self, forKey: .askAnswerSec) ?? askAnswerSec
        askMaxWidth = try c.decodeIfPresent(Double.self, forKey: .askMaxWidth) ?? askMaxWidth
        speakVoice = try c.decodeIfPresent(String.self, forKey: .speakVoice) ?? speakVoice
        speakRate = try c.decodeIfPresent(Int.self, forKey: .speakRate) ?? speakRate
        hourNotes = try c.decodeIfPresent(Bool.self, forKey: .hourNotes) ?? hourNotes
    }

    static func load() -> PetConfig {
        guard let data = FileManager.default.contents(atPath: Paths.config) else {
            Log.write("config: pet.json 없음, 기본값"); return PetConfig()
        }
        do { return try JSONDecoder().decode(PetConfig.self, from: data) }
        catch { Log.write("config: pet.json 파싱 실패(\(error)), 기본값"); return PetConfig() }
    }

    /// 스프라이트 루트: 설정 → 확장 폴더 glob 최신 → nil(폴백 스프라이트)
    func resolvedSpriteRoot() -> String? {
        if let r = spriteRoot, FileManager.default.fileExists(atPath: r) { return r }
        let ext = NSString(string: "~/.vscode/extensions").expandingTildeInPath
        guard let names = try? FileManager.default.contentsOfDirectory(atPath: ext) else { return nil }
        let cands = names.filter { $0.hasPrefix("pablodelucca.pixel-agents-") }.sorted { $0.compare($1, options: .numeric) == .orderedDescending }
        for n in cands {
            let p = ext + "/" + n + "/dist/assets/wardrobe"
            if FileManager.default.fileExists(atPath: p + "/wardrobe.json") { return p }
        }
        return nil
    }

    func isQuiet(_ date: Date = Date()) -> Bool {
        let c = Calendar.current.dateComponents([.hour, .minute], from: date)
        let now = (c.hour ?? 0) * 60 + (c.minute ?? 0)
        func m(_ s: String) -> Int { let p = s.split(separator: ":").compactMap { Int($0) }; return p.count == 2 ? p[0] * 60 + p[1] : 0 }
        for q in quietHours {
            let a = m(q.from), b = m(q.to)
            if a <= b { if now >= a && now < b { return true } }
            else if now >= a || now < b { return true }
        }
        return false
    }
}

struct PetState: Codable {
    var x: Double? = nil
    var y: Double? = nil
    var lastCardDate: String? = nil
    var muteUntil: Date? = nil
    var lastSide: String? = nil
    var lastBubbleAt: Date? = nil
    var speak: Bool? = nil         // 소리로 말하기(메뉴 토글)
    var hidden: Bool? = nil        // 펫 숨김(메뉴바에서 다시 보이기)

    static func load() -> PetState {
        guard let d = FileManager.default.contents(atPath: Paths.state),
              let s = try? JSONDecoder().decode(PetState.self, from: d) else { return PetState() }
        return s
    }
    func save() {
        if let d = try? JSONEncoder().encode(self) { try? d.write(to: URL(fileURLWithPath: Paths.state), options: .atomic) }
    }
}
