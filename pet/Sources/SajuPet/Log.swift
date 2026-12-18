import Foundation

enum Log {
    static var path: String = Paths.root + "/out/pet.log"
    private static let fmt: DateFormatter = { let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd HH:mm:ss"; return f }()

    static func write(_ s: String) {
        let line = fmt.string(from: Date()) + " " + s + "\n"
        rotateIfNeeded()
        if let h = FileHandle(forWritingAtPath: path) {
            h.seekToEndOfFile(); h.write(line.data(using: .utf8)!); h.closeFile()
        } else {
            FileManager.default.createFile(atPath: path, contents: line.data(using: .utf8))
        }
        FileHandle.standardError.write(line.data(using: .utf8)!)
    }

    private static func rotateIfNeeded() {
        guard let attrs = try? FileManager.default.attributesOfItem(atPath: path),
              let size = attrs[.size] as? Int, size > 1_000_000 else { return }
        try? FileManager.default.removeItem(atPath: path + ".1")
        try? FileManager.default.moveItem(atPath: path, toPath: path + ".1")
    }
}

enum Paths {
    static let root: String = {
        if let r = ProcessInfo.processInfo.environment["SAJU_PET_ROOT"], !r.isEmpty { return r }
        return NSString(string: "~/work/saju-pet").expandingTildeInPath
    }()
    static var out: String { root + "/out" }
    static var data: String { root + "/data" }
    static var today: String { out + "/today.json" }
    static var tomorrow: String { out + "/tomorrow.json" }
    static var config: String { data + "/pet.json" }
    static var state: String { data + "/pet-state.json" }
    static var natal: String { data + "/natal.json" }
    static var profile: String { out + "/profile.json" }
    static var sprites: String { data + "/sprites" }
}
