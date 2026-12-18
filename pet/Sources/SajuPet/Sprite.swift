import AppKit

enum Direction: Int, CaseIterable { case down = 0, up = 1, right = 2, left = 3
    var row: Int { self == .left ? 2 : rawValue }
}

/// 시트 = 8열×3행(아래·위·오른쪽, 왼쪽은 반전). 칸 크기는 시트에서 유도(픽셀 에이전트 16×32, 동물 32×32).
/// 열: 0 walk1 · 1 walk2(서 있음) · 2 walk3 · 3,4 talk(type) · 5,6 read · 7 seated
final class SpriteSheet {
    static let cols = 8, rows = 3
    let cell: (w: Int, h: Int)
    private(set) var frames: [Direction: [CGImage]] = [:]
    let isFallback: Bool
    let name: String

    init(frames: [Direction: [CGImage]], cell: (w: Int, h: Int), isFallback: Bool, name: String) {
        self.frames = frames; self.cell = cell; self.isFallback = isFallback; self.name = name
    }

    func frame(_ d: Direction, _ col: Int) -> CGImage { frames[d]![min(max(col, 0), SpriteSheet.cols - 1)] }

    // ── 선택 ──────────────────────────────────────────
    /// character: "pixel-agent"(확장 옷 합성) | 이름(data/sprites/<이름>.png) | 절대 경로
    static func build(config: PetConfig, profile: Profile?) -> SpriteSheet {
        var c = config.character
        var palette: [UInt32: UInt32] = [:]
        if c == "auto" {
            c = profile?.animal ?? "dragon"
            palette = paletteTable(element: profile?.element ?? "fire")
        }
        if c != "pixel-agent" {
            let path = c.hasPrefix("/") ? c : Paths.sprites + "/" + c + ".png"
            if let sheet = loadSheet(path: path, name: c, palette: palette) {
                Log.write("sprite: \(path) cell=\(sheet.cell) palette=\(profile?.element ?? "-")(\(palette.count)색)"); return sheet
            }
            Log.write("sprite: \(path) 못 읽음, 픽셀 에이전트로 대체")
        }
        if let root = config.resolvedSpriteRoot(), let sheet = compose(root: root, outfit: config.outfit) {
            Log.write("sprite: \(root)")
            return sheet
        }
        Log.write("sprite: 확장 스프라이트 없음, 내장 폴백 사용")
        return fallback()
    }

    /// data/sprites/palettes.json 의 오행별 치환표(기본 火색 → 그 오행 색)
    static func paletteTable(element: String) -> [UInt32: UInt32] {
        guard let d = FileManager.default.contents(atPath: Paths.sprites + "/palettes.json"),
              let j = try? JSONSerialization.jsonObject(with: d) as? [String: Any],
              let t = j[element] as? [String: String] else { return [:] }
        var out: [UInt32: UInt32] = [:]
        for (k, v) in t { if let a = hex(k), let b = hex(v), a != b { out[a] = b } }
        return out
    }

    static func loadSheet(path: String, name: String, palette: [UInt32: UInt32] = [:]) -> SpriteSheet? {
        guard var img = NSImage(contentsOfFile: path)?.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return nil }
        if !palette.isEmpty, let r = recolor(img, palette) { img = r }
        guard img.width % cols == 0, img.height % rows == 0, img.width >= cols * 8, img.height >= rows * 8 else {
            Log.write("sprite: 시트 크기 \(img.width)×\(img.height)가 8열×3행에 안 맞음"); return nil
        }
        let cell = (w: img.width / cols, h: img.height / rows)
        return SpriteSheet(frames: slice(img, cell: cell), cell: cell, isFallback: false, name: name)
    }

    private struct Layer { let path: String; let part: String?; let id: String? }

    private static func layers(root: String, o: Outfit) -> [Layer] {
        var L: [Layer] = []
        func add(_ rel: String, _ part: String? = nil, _ id: String? = nil) { L.append(Layer(path: root + "/" + rel, part: part, id: id)) }
        add("body/\(o.body).png", "body", o.body)
        if o.pants == nil && o.full == nil { add("under/\(o.body).png") }
        if o.top == nil && o.full == nil { add("utop/\(o.body).png") }
        add("eyes/\(o.eyes)/whites.png"); add("eyes/\(o.eyes)/iris.\(o.eyeRows).png", "eyes", o.eyes); add("eyes/\(o.eyes)/lashes.png")
        if let p = o.pants, o.full == nil { add("pants/\(p).png", "pants", p) }
        if let t = o.top, o.full == nil { add("top/\(t).png", "top", t) }
        if let f = o.full { add("full/\(f).png", "full", f); if f == "suit_and_tie" { add("tie/tie.png") } }
        if let j = o.jacket { add("jacket/\(j).png", "jacket", j) }
        if let s = o.shoes { add("shoes/\(s).png", "shoes", s) }
        if let h = o.hair { add("hair/\(h).png", "hair", h) }
        if let h = o.hat { add("hat/\(h).png", "hat", h) }
        add("props/paper.png")
        return L
    }

    private static func compose(root: String, outfit: Outfit) -> SpriteSheet? {
        let cell = (w: 16, h: 32)
        let W = cell.w * cols, H = cell.h * rows
        guard let wdata = FileManager.default.contents(atPath: root + "/wardrobe.json"),
              let wjson = try? JSONSerialization.jsonObject(with: wdata) as? [String: Any],
              let parts = wjson["parts"] as? [String: Any] else { return nil }
        let cs = CGColorSpaceCreateDeviceRGB()
        guard let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: cs,
                                  bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        ctx.interpolationQuality = .none
        var drawn = 0
        for l in layers(root: root, o: outfit) {
            guard let img = NSImage(contentsOfFile: l.path)?.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
                if l.part != nil { Log.write("sprite: 레이어 없음 \(l.path)") }
                continue
            }
            let swaps = swapTable(parts: parts, part: l.part, id: l.id, palette: outfit.palettes[l.part ?? ""])
            let src = swaps.isEmpty ? img : (recolor(img, swaps) ?? img)
            ctx.draw(src, in: CGRect(x: 0, y: 0, width: W, height: H))
            drawn += 1
        }
        guard drawn > 0, let full = ctx.makeImage() else { return nil }
        return SpriteSheet(frames: slice(full, cell: cell), cell: cell, isFallback: false, name: "pixel-agent")
    }

    /// wardrobe.json parts.<part>[id].swaps[palette] — 팔레트 미지정이면 Original(있을 때)
    private static func swapTable(parts: [String: Any], part: String?, id: String?, palette: String?) -> [UInt32: UInt32] {
        guard let part = part, let id = id else { return [:] }
        var entry: [String: Any]? = nil
        if let arr = parts[part] as? [[String: Any]] { entry = arr.first { ($0["id"] as? String) == id } }
        else if let dict = parts[part] as? [String: Any] { entry = dict[id] as? [String: Any] }
        guard let swaps = entry?["swaps"] as? [String: Any] else { return [:] }
        let name = palette ?? (swaps["Original"] != nil ? "Original" : "")
        guard let table = swaps[name] as? [String: String] else { return [:] }
        var out: [UInt32: UInt32] = [:]
        for (k, v) in table { if let a = hex(k), let b = hex(v) { out[a] = b } }
        return out
    }
    private static func hex(_ s: String) -> UInt32? { UInt32(s.dropFirst(), radix: 16) }

    private static func recolor(_ img: CGImage, _ table: [UInt32: UInt32]) -> CGImage? {
        let w = img.width, h = img.height
        var buf = [UInt8](repeating: 0, count: w * h * 4)
        let cs = CGColorSpaceCreateDeviceRGB()
        guard let c = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: cs,
                                bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }  // 픽셀아트는 alpha 0/255라 premultiplied 무관
        c.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
        var i = 0
        while i < buf.count {
            if buf[i + 3] > 1 {
                let key = (UInt32(buf[i]) << 16) | (UInt32(buf[i + 1]) << 8) | UInt32(buf[i + 2])
                if let v = table[key] { buf[i] = UInt8(v >> 16 & 0xff); buf[i + 1] = UInt8(v >> 8 & 0xff); buf[i + 2] = UInt8(v & 0xff) }
            }
            i += 4
        }
        return c.makeImage()
    }

    private static func slice(_ full: CGImage, cell: (w: Int, h: Int)) -> [Direction: [CGImage]] {
        var out: [Direction: [CGImage]] = [:]
        for d in Direction.allCases {
            var arr: [CGImage] = []
            for col in 0..<cols {
                let r = CGRect(x: col * cell.w, y: d.row * cell.h, width: cell.w, height: cell.h)
                guard var f = full.cropping(to: r) else { continue }
                if d == .left, let flipped = flip(f) { f = flipped }
                arr.append(f)
            }
            out[d] = arr
        }
        return out
    }

    private static func flip(_ img: CGImage) -> CGImage? {
        let w = img.width, h = img.height
        guard let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                                space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        c.translateBy(x: CGFloat(w), y: 0); c.scaleBy(x: -1, y: 1)
        c.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
        return c.makeImage()
    }

    // ── 폴백: 코드 내장 16×32 두 프레임 ─────────────────
    private static func fallback() -> SpriteSheet {
        let a = ["................", "................", "......####......", ".....#....#.....", "....#.####.#....", "....#.#..#.#....", "....#......#....", "....#.#..#.#....", ".....#....#.....", "......####......", "......#..#......", ".....######.....", "....#.#..#.#....", "....#.#..#.#....", "....#.#..#.#....", ".....######.....", "......#..#......", "......#..#......", "......#..#......", "......#..#......", "......#..#......", "......#..#......", "......#..#......", ".....##..##.....", "................", "................", "................", "................", "................", "................", "................", "................"]
        var b = a; b[22] = ".....#....#....."; b[23] = "....##....##...."
        func img(_ rows: [String]) -> CGImage {
            var buf = [UInt8](repeating: 0, count: 16 * 32 * 4)
            for (y, r) in rows.enumerated() { for (x, ch) in r.enumerated() where ch == "#" {
                let i = (y * 16 + x) * 4; buf[i] = 0x33; buf[i + 1] = 0x33; buf[i + 2] = 0x44; buf[i + 3] = 255 } }
            let c = CGContext(data: &buf, width: 16, height: 32, bitsPerComponent: 8, bytesPerRow: 64, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
            return c.makeImage()!
        }
        let f0 = img(a), f1 = img(b)
        var out: [Direction: [CGImage]] = [:]
        for d in Direction.allCases { out[d] = [f1, f0, f1, f0, f0, f0, f0, f0] }
        return SpriteSheet(frames: out, cell: (w: 16, h: 32), isFallback: true, name: "fallback")
    }

    /// 디버그: 모든 프레임을 한 장(4행×8열, 배율)으로 PNG 저장
    func dump(to path: String, scale: Int = 4) {
        let w = cell.w * SpriteSheet.cols * scale, h = cell.h * 4 * scale
        guard let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return }
        c.setFillColor(CGColor(gray: 0.9, alpha: 1)); c.fill(CGRect(x: 0, y: 0, width: w, height: h))
        c.interpolationQuality = .none
        for d in Direction.allCases { for col in 0..<SpriteSheet.cols {
            let f = frame(d, col)
            c.draw(f, in: CGRect(x: col * cell.w * scale, y: (3 - d.rawValue) * cell.h * scale, width: cell.w * scale, height: cell.h * scale)) } }
        if let img = c.makeImage() { SpriteSheet.writePNG(img, path) }
    }
    static func writePNG(_ img: CGImage, _ path: String) {
        let rep = NSBitmapImageRep(cgImage: img)
        if let d = rep.representation(using: .png, properties: [:]) { try? d.write(to: URL(fileURLWithPath: path)) }
    }
}
