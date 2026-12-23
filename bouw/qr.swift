// Gebruik: swift qr.swift <bestand met link> <uitvoer zonder extensie>  -- maakt SVG en PNG en decodeert de PNG
// Gebruik: swift qr.swift --plaatje <svg> <png>                        -- 1200x630 voorbeeldplaatje
import AppKit
import CoreImage
func png(_ w: Int, _ h: Int, _ pad: String, _ teken: (CGContext) -> Void) {
  let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
  teken(c); let r = NSBitmapImageRep(cgImage: c.makeImage()!)
  try! r.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: pad))
}
let a = CommandLine.arguments
if a[1] == "--plaatje" {
  let im = NSImage(contentsOfFile: a[2])!
  png(1200, 630, a[3]) { c in
    NSGraphicsContext.current = NSGraphicsContext(cgContext: c, flipped: false)
    im.draw(in: NSRect(x: 0, y: 0, width: 1200, height: 680))
  }
  exit(0)
}
let link = try! String(contentsOfFile: a[1], encoding: .utf8).trimmingCharacters(in: .whitespacesAndNewlines)
let f = CIFilter(name: "CIQRCodeGenerator")!
f.setValue(link.data(using: .utf8)!, forKey: "inputMessage"); f.setValue("M", forKey: "inputCorrectionLevel")
let o = f.outputImage!, n = Int(o.extent.width)
var px = [UInt8](repeating: 255, count: n*n*4)
CIContext().render(o, toBitmap: &px, rowBytes: n*4, bounds: o.extent, format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
var cel = [(Int, Int)](); for y in 0..<n { for x in 0..<n where px[(y*n+x)*4] < 128 { cel.append((x, y)) } }
let x0 = cel.map{$0.0}.min()!, x1 = cel.map{$0.0}.max()!, y0 = cel.map{$0.1}.min()!
let m = x1-x0+1, t = m+8
let d = cel.map { "M\($0.0-x0+4) \($0.1-y0+4)h1v1h-1z" }.joined()
try! "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"25mm\" height=\"25mm\" viewBox=\"0 0 \(t) \(t)\" shape-rendering=\"crispEdges\"><path fill=\"#fff\" d=\"M0 0h\(t)v\(t)H0z\"/><path d=\"\(d)\"/></svg>\n".write(toFile: a[2]+".svg", atomically: true, encoding: .utf8)
let s = 24
png(t*s, t*s, a[2]+".png") { c in
  c.setFillColor(CGColor(gray: 1, alpha: 1)); c.fill(CGRect(x: 0, y: 0, width: t*s, height: t*s)); c.setFillColor(CGColor(gray: 0, alpha: 1))
  for (x, y) in cel { c.fill(CGRect(x: (x-x0+4)*s, y: (t-1-(y-y0+4))*s, width: s, height: s)) }
}
func lees(_ im: CIImage) -> String? { (CIDetector(ofType: CIDetectorTypeQRCode, context: nil, options: [CIDetectorAccuracy: CIDetectorAccuracyHigh])!.features(in: im).first as? CIQRCodeFeature)?.messageString }
let p = CIImage(contentsOf: URL(fileURLWithPath: a[2]+".png"))!
let sv = NSImage(contentsOfFile: a[2]+".svg")!; var r = NSRect(x: 0, y: 0, width: 600, height: 600)
let q = CIImage(cgImage: sv.cgImage(forProposedRect: &r, context: nil, hints: nil)!)
print("modules \(m)x\(m), \(String(format: "%.2f", 25.0/Double(t))) mm per module bij 25 mm")
print("PNG gedecodeerd:", lees(p) == link ? "GESLAAGD" : "MISLUKT", " SVG gedecodeerd:", lees(q) == link ? "GESLAAGD" : "MISLUKT")
