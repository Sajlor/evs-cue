import AppKit

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
func rgb(_ value: Int) -> NSColor {
    NSColor(srgbRed: CGFloat(value >> 16) / 255, green: CGFloat((value >> 8) & 255) / 255,
            blue: CGFloat(value & 255) / 255, alpha: 1)
}
for points in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let n = points * scale
        let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n,
            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
            colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
        let transform = NSAffineTransform()
        transform.scale(by: CGFloat(n) / 1024)
        transform.concat()
        let tile = NSBezierPath(roundedRect: NSRect(x: 86, y: 86, width: 852, height: 852),
                                xRadius: 193, yRadius: 193)
        NSGradient(starting: rgb(0x344579), ending: rgb(0x0a1028))!.draw(in: tile, angle: -90)
        rgb(0x506293).setStroke()
        tile.lineWidth = 6
        tile.stroke()
        for (i, colour) in [0x24d4bc, 0x409bff, 0xff514a].enumerated() {
            let y = CGFloat(258 + i * 182)
            let bar = NSBezierPath(roundedRect: NSRect(x: 223, y: y, width: 578, height: 141),
                                   xRadius: 36, yRadius: 36)
            rgb(colour).setFill()
            bar.fill()
        }
        let cue = NSBezierPath()
        cue.move(to: NSPoint(x: 285, y: 649))
        cue.line(to: NSPoint(x: 285, y: 736))
        cue.line(to: NSPoint(x: 363, y: 692))
        cue.close()
        NSColor.white.setFill()
        cue.fill()
        NSGraphicsContext.restoreGraphicsState()
        let suffix = scale == 1 ? "" : "@2x"
        try rep.representation(using: .png, properties: [:])!.write(to:
            folder.appendingPathComponent("icon_\(points)x\(points)\(suffix).png"))
    }
}
