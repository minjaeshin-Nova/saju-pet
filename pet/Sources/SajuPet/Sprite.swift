import AppKit

enum Direction: Int, CaseIterable { case down = 0, up = 1, right = 2, left = 3
    var row: Int { self == .left ? 2 : rawValue }
}

/// 일간 오행 → 색. data/sprites/tints.json. 채도 있는 픽셀만 hue 로 바꾸고 명암은 그대로.
struct Tint {
    let name: String; let hue: Double; let sat: Double; let light: Double; let minSat: Double
    /// 주조색에서 벗어난 색상 차이를 얼마나 남길지(0=한 색, 1=원래 차이 그대로). 두 가지 색 동물의 대비를 지킨다.
    let spread: Double
    static func load(element: String) -> Tint? {
        guard let d = FileManager.default.contents(atPath: Paths.sprites + "/tints.json"),
              let j = try? JSONSerialization.jsonObject(with: d) as? [String: Any],
              let els = j["elements"] as? [String: Any], let e = els[element] as? [String: Any],
              let hue = e["hue"] as? Double else { return nil }
        return Tint(name: element, hue: hue, sat: e["sat"] as? Double ?? 1, light: e["light"] as? Double ?? 0,
                    minSat: j["minSat"] as? Double ?? 0.12, spread: j["spread"] as? Double ?? 0.3)
    }
}

/// 시트 = 8열×3행(아래·위·오른쪽, 왼쪽은 반전). 칸 크기는 시트에서 유도(픽셀 에이전트 16×32).
/// 정사각형 그림 한 장(data/sprites/<동물>.png, Fluent Emoji 3D 256×256, 왼쪽 보기)은 expand()가 기울임·눌림으로 8열×3행을 만든다.
/// 열: 0 walk1 · 1 walk2(서 있음) · 2 walk3 · 3,4 talk · 5,6 read · 7 seated
final class SpriteSheet {
    static let cols = 8, rows = 3
    let cell: (w: Int, h: Int)
    private(set) var frames: [Direction: [CGImage]] = [:]
    let isFallback: Bool
    let name: String
    /// 매끈한 그림(보간 켜서 표시) · 도트는 nearest
    let smooth: Bool

    init(frames: [Direction: [CGImage]], cell: (w: Int, h: Int), isFallback: Bool, name: String, smooth: Bool = false) {
        self.frames = frames; self.cell = cell; self.isFallback = isFallback; self.name = name; self.smooth = smooth
    }

    func frame(_ d: Direction, _ col: Int) -> CGImage { frames[d]![min(max(col, 0), SpriteSheet.cols - 1)] }

    // ── 선택 ──────────────────────────────────────────
    /// character: "pixel-agent"(확장 옷 합성) | 이름(data/sprites/<이름>.png) | 절대 경로. auto 면 일주 동물 + 일간 오행 색.
    static func build(config: PetConfig, profile: Profile?) -> SpriteSheet {
        var c = config.character
        var tint: Tint? = nil
        if c == "auto" {
            c = profile?.animal ?? "dragon"
            tint = Tint.load(element: profile?.element ?? "fire")
        }
        if c != "pixel-agent" {
            let path = c.hasPrefix("/") ? c : Paths.sprites + "/" + c + ".png"
            if let sheet = load(path: path, name: c, tint: tint) {
                Log.write("sprite: \(path) cell=\(sheet.cell) tint=\(tint?.name ?? "-") smooth=\(sheet.smooth)"); return sheet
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

    /// 정사각형이면 그림 한 장 → expand, 아니면 8열×3행 시트
    static func load(path: String, name: String, tint: Tint? = nil) -> SpriteSheet? {
        guard var img = NSImage(contentsOfFile: path)?.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return nil }
        if let t = tint, let r = tinted(img, t) { img = r }
        if img.width == img.height {
            guard let full = expand(img) else { return nil }
            let cell = (w: full.width / cols, h: full.height / rows)
            return SpriteSheet(frames: slice(full, cell: cell), cell: cell, isFallback: false, name: name, smooth: cell.w >= 96)
        }
        guard img.width % cols == 0, img.height % rows == 0, img.width >= cols * 8, img.height >= rows * 8 else {
            Log.write("sprite: 시트 크기 \(img.width)×\(img.height)가 8열×3행에 안 맞음"); return nil
        }
        let cell = (w: img.width / cols, h: img.height / rows)
        return SpriteSheet(frames: slice(img, cell: cell), cell: cell, isFallback: false, name: name, smooth: cell.w >= 96)
    }

    // ── 그림 한 장 → 8열×3행 ─────────────────────────
    private struct Pose { let rot: Double; let sx: Double; let sy: Double; let dy: Double }
    /// 열별 자세: 걷기는 좌우로 기울이며 살짝 뜀, 말할 땐 늘었다 줄고, 읽을 땐 고개 들기, 앉기는 눌림
    private static let poses: [Pose] = [
        Pose(rot: 6, sx: 1, sy: 1, dy: 0.025), Pose(rot: 0, sx: 1, sy: 1, dy: 0), Pose(rot: -6, sx: 1, sy: 1, dy: 0.025),
        Pose(rot: 0, sx: 0.96, sy: 1.05, dy: 0), Pose(rot: 0, sx: 1.04, sy: 0.95, dy: 0),
        Pose(rot: -4, sx: 1, sy: 1, dy: 0), Pose(rot: 0, sx: 1, sy: 0.97, dy: 0),
        Pose(rot: 0, sx: 1.08, sy: 0.88, dy: 0)]

    static func expand(_ img: CGImage) -> CGImage? {
        let cell = Double(max(img.width, img.height))
        let W = Int(cell) * cols, H = Int(cell) * rows
        guard let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4,
                                  space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        ctx.interpolationQuality = .high
        let k = 0.86   // 기울여도 칸 밖으로 안 나가게 여백
        let dw = Double(img.width) * k, dh = Double(img.height) * k
        let base = CGRect(x: (cell - dw) / 2, y: cell * 0.06, width: dw, height: dh)
        for row in 0..<rows { for col in 0..<cols {
            let p = poses[col]
            ctx.saveGState()
            ctx.translateBy(x: CGFloat(col) * cell, y: CGFloat(rows - 1 - row) * cell)   // 행 0이 위
            ctx.setFillColor(CGColor(gray: 0, alpha: 0.16))   // 발밑 그림자(몸이 떠도 제자리)
            ctx.fillEllipse(in: CGRect(x: cell * 0.20, y: cell * 0.035, width: cell * 0.60, height: cell * 0.07))
            if row == 2 { ctx.translateBy(x: cell, y: 0); ctx.scaleBy(x: -1, y: 1) }   // 오른쪽 행은 반전
            ctx.translateBy(x: 0, y: p.dy * cell)
            let px = cell / 2, py = base.minY
            ctx.translateBy(x: px, y: py); ctx.rotate(by: p.rot * .pi / 180); ctx.scaleBy(x: p.sx, y: p.sy); ctx.translateBy(x: -px, y: -py)
            ctx.draw(img, in: base)
            ctx.restoreGState()
        } }
        return ctx.makeImage()
    }

    // ── 오행 색 입히기 ────────────────────────────────
    private static func rgbToHls(_ r: Double, _ g: Double, _ b: Double) -> (Double, Double, Double) {
        let maxc = max(r, g, b), minc = min(r, g, b)
        let l = (minc + maxc) / 2
        if minc == maxc { return (0, l, 0) }
        let d = maxc - minc
        let s = l <= 0.5 ? d / (maxc + minc) : d / (2 - maxc - minc)
        let rc = (maxc - r) / d, gc = (maxc - g) / d, bc = (maxc - b) / d
        var h: Double
        if r == maxc { h = bc - gc } else if g == maxc { h = 2 + rc - bc } else { h = 4 + gc - rc }
        h = (h / 6).truncatingRemainder(dividingBy: 1); if h < 0 { h += 1 }
        return (h, l, s)
    }
    private static func hlsToRgb(_ h: Double, _ l: Double, _ s: Double) -> (Double, Double, Double) {
        if s == 0 { return (l, l, l) }
        let m2 = l <= 0.5 ? l * (1 + s) : l + s - l * s
        let m1 = 2 * l - m2
        func v(_ hue: Double) -> Double {
            var x = hue.truncatingRemainder(dividingBy: 1); if x < 0 { x += 1 }
            if x < 1 / 6 { return m1 + (m2 - m1) * x * 6 }
            if x < 0.5 { return m2 }
            if x < 2 / 3 { return m1 + (m2 - m1) * (2 / 3 - x) * 6 }
            return m1
        }
        return (v(h + 1 / 3), v(h), v(h - 1 / 3))
    }
    /// 채도 ≥ minSat 인 픽셀만 색상을 바꾼다(흰자·검은 눈·회색은 그대로). 반투명 가장자리는 역곱 뒤 처리.
    /// 1차로 주조색(채도·불투명도 가중 색상 분포의 최빈 구간 평균)을 찾고, 각 픽셀은 목표 색상 + (원래 색상 − 주조색)×spread 로.
    static func tinted(_ img: CGImage, _ t: Tint) -> CGImage? {
        let w = img.width, h = img.height
        var buf = [UInt8](repeating: 0, count: w * h * 4)
        guard let c = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                                space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        c.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
        var hls = [(Double, Double, Double, Double)](); hls.reserveCapacity(w * h)   // (h, l, s, weight) — 채도 낮으면 weight 0
        var bins = [Double](repeating: 0, count: 24)
        var i = 0
        while i < buf.count {
            let a = Double(buf[i + 3])
            if a > 0 {
                let r = min(1, Double(buf[i]) / a), g = min(1, Double(buf[i + 1]) / a), b = min(1, Double(buf[i + 2]) / a)
                let (hh, l, s) = rgbToHls(r, g, b)
                let wgt = s >= t.minSat ? s * a / 255 : 0
                if wgt > 0 { bins[min(23, Int(hh * 24))] += wgt }
                hls.append((hh, l, s, wgt))
            } else { hls.append((0, 0, 0, 0)) }
            i += 4
        }
        func wrap(_ d: Double) -> Double { var x = d.truncatingRemainder(dividingBy: 1); if x > 0.5 { x -= 1 }; if x <= -0.5 { x += 1 }; return x }
        var dom = 0.0
        if let k = bins.indices.max(by: { bins[$0] < bins[$1] }), bins[k] > 0 {
            let center = (Double(k) + 0.5) / 24
            var sx = 0.0, sy = 0.0
            for (hh, _, _, wgt) in hls where wgt > 0 && abs(wrap(hh - center)) <= 1.0 / 24 { sx += wgt * cos(hh * 2 * .pi); sy += wgt * sin(hh * 2 * .pi) }
            dom = atan2(sy, sx) / (2 * .pi); if dom < 0 { dom += 1 }
        }
        i = 0; var n = 0
        while i < buf.count {
            let (hh, l, s, wgt) = hls[n]; n += 1
            if wgt > 0 {
                let a = Double(buf[i + 3])
                let h2 = (t.hue / 360 + wrap(hh - dom) * t.spread).truncatingRemainder(dividingBy: 1)
                let (r2, g2, b2) = hlsToRgb(h2 < 0 ? h2 + 1 : h2, min(1, max(0, l + t.light)), min(1, s * t.sat))
                buf[i] = UInt8(r2 * a + 0.5); buf[i + 1] = UInt8(g2 * a + 0.5); buf[i + 2] = UInt8(b2 * a + 0.5)
            }
            i += 4
        }
        return c.makeImage()
    }

    // ── 픽셀 에이전트 옷 합성 ─────────────────────────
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

    /// 디버그: 모든 프레임을 한 장(4행×8열)으로 PNG 저장. 도트는 4배, 매끈한 그림은 반으로.
    func dump(to path: String) {
        let s: Double = smooth ? 0.5 : 4
        let cw = Int(Double(cell.w) * s), ch = Int(Double(cell.h) * s)
        let w = cw * SpriteSheet.cols, h = ch * 4
        guard let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return }
        c.setFillColor(CGColor(gray: 0.9, alpha: 1)); c.fill(CGRect(x: 0, y: 0, width: w, height: h))
        c.interpolationQuality = smooth ? .high : .none
        for d in Direction.allCases { for col in 0..<SpriteSheet.cols {
            let f = frame(d, col)
            c.draw(f, in: CGRect(x: col * cw, y: (3 - d.rawValue) * ch, width: cw, height: ch)) } }
        if let img = c.makeImage() { SpriteSheet.writePNG(img, path) }
    }
    static func writePNG(_ img: CGImage, _ path: String) {
        let rep = NSBitmapImageRep(cgImage: img)
        if let d = rep.representation(using: .png, properties: [:]) { try? d.write(to: URL(fileURLWithPath: path)) }
    }
}
