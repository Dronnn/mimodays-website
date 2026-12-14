// The home page's silent videos, put together from the clips: swift tools/clips.swift <spec.json> <out.mp4>
// spec: {"w": 576, "h": 1024, "fps": 24, "kbps": 1300, "parts": [{"back": "a.mp4", "from": 1, "dur": 1.3, "selfie": "b.mp4", "selfieFrom": 1, "y": 0.5}]}
// "y" is the part of the picture kept in view when the crop is shorter than the clip. The selfie window is the app's (CardSelfieBlob, -5.4 degrees).
import AVFoundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

struct Part: Decodable { let back: String; let from: Double; let dur: Double; let selfie: String?; let selfieFrom: Double?; let y: Double? }
struct Spec: Decodable { let w: Int; let h: Int; let fps: Double; let kbps: Int; let parts: [Part] }
let spec = try JSONDecoder().decode(Spec.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
let out = URL(fileURLWithPath: CommandLine.arguments[2])
try? FileManager.default.removeItem(at: out)
let W = CGFloat(spec.w), H = CGFloat(spec.h)
let blob: [[CGFloat]] = [[0.1796, 0.0057], [0.2436, 0.0, 0.3847, 0.0032, 0.4872, 0.009], [0.5898, 0.0147, 0.7325, 0.0325, 0.7948, 0.0405], [0.8572, 0.0484, 0.8407, 0.0484, 0.8612, 0.0568], [0.8817, 0.0652, 0.9021, 0.0761, 0.9178, 0.0911], [0.9334, 0.106, 0.9468, 0.0981, 0.9549, 0.1464], [0.963, 0.1947, 0.9646, 0.3028, 0.9664, 0.3809], [0.9681, 0.4591, 0.96, 0.5373, 0.9652, 0.6154], [0.9706, 0.6936, 0.996, 0.7972, 0.9981, 0.8499], [1.0, 0.9027, 0.9936, 0.9084, 0.9773, 0.9321], [0.961, 0.9558, 0.9306, 0.9852, 0.9001, 0.9922], [0.8697, 0.999, 0.8636, 0.9744, 0.7948, 0.9737], [0.726, 0.973, 0.5898, 0.9835, 0.4872, 0.9877], [0.3847, 0.9918, 0.2467, 1.0, 0.1796, 0.9983], [0.1126, 0.9966, 0.1123, 0.9901, 0.0851, 0.9775], [0.058, 0.9651, 0.0305, 0.9444, 0.0169, 0.9232], [0.0034, 0.9019, 0.0062, 0.9013, 0.004, 0.8499], [0.0018, 0.7986, 0.0, 0.6936, 0.004, 0.6154], [0.008, 0.5373, 0.0244, 0.4591, 0.0281, 0.3809], [0.0318, 0.3028, 0.0221, 0.1951, 0.026, 0.1464], [0.0299, 0.0977, 0.0389, 0.106, 0.0518, 0.0888], [0.0646, 0.0716, 0.0819, 0.0571, 0.1033, 0.0433], [0.1246, 0.0294, 0.1157, 0.0114, 0.1796, 0.0057]]

func generator(_ path: String) -> AVAssetImageGenerator {
    let g = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: path)))
    g.appliesPreferredTrackTransform = true
    g.requestedTimeToleranceBefore = CMTime(value: 1, timescale: 60); g.requestedTimeToleranceAfter = CMTime(value: 1, timescale: 60)
    return g
}
func fill(_ c: CGContext, _ image: CGImage, _ r: CGRect, y: CGFloat) {
    let k = max(r.width / CGFloat(image.width), r.height / CGFloat(image.height))
    let w = CGFloat(image.width) * k, h = CGFloat(image.height) * k
    c.draw(image, in: CGRect(x: r.midX - w / 2, y: r.minY - (h - r.height) * (1 - y), width: w, height: h))
}
func window(_ c: CGContext, _ image: CGImage) {
    // 89 of 341 points wide and 12 points in, as on the app's card.
    let w = W * 0.27, h = w * 150 / 112
    c.saveGState()
    c.translateBy(x: W - W * 0.05 - w / 2, y: H - W * 0.06 - h / 2); c.rotate(by: 5.4 * .pi / 180); c.translateBy(x: -w / 2, y: -h / 2)
    let p = CGMutablePath()
    func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x * w, y: (1 - y) * h) }
    for (i, v) in blob.enumerated() { i == 0 ? p.move(to: pt(v[0], v[1])) : p.addCurve(to: pt(v[4], v[5]), control1: pt(v[0], v[1]), control2: pt(v[2], v[3])) }
    p.closeSubpath()
    let cream = CGColor(srgbRed: 0.984, green: 0.965, blue: 0.937, alpha: 1)
    c.saveGState(); c.setShadow(offset: CGSize(width: 0, height: -5), blur: 16, color: CGColor(gray: 0, alpha: 0.35)); c.addPath(p); c.setFillColor(cream); c.fillPath(); c.restoreGState()
    c.saveGState(); c.addPath(p); c.clip(); fill(c, image, CGRect(x: 0, y: 0, width: w, height: h), y: 0.3); c.restoreGState()
    c.addPath(p); c.setStrokeColor(cream); c.setLineWidth(w * 0.065); c.setLineJoin(.round); c.strokePath()
    c.restoreGState()
}

let writer = try AVAssetWriter(outputURL: out, fileType: .mp4)
writer.shouldOptimizeForNetworkUse = true
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: spec.w, AVVideoHeightKey: spec.h,
    AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2, AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2, AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: spec.kbps * 1000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel, AVVideoMaxKeyFrameIntervalKey: 96, AVVideoExpectedSourceFrameRateKey: spec.fps],
])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: spec.w, kCVPixelBufferHeightKey as String: spec.h])
writer.add(input); writer.startWriting(); writer.startSession(atSourceTime: .zero)
var frame = 0
for part in spec.parts {
    let back = generator(part.back), selfie = part.selfie.map(generator)
    for i in 0..<Int((part.dur * spec.fps).rounded()) {
        try autoreleasepool {
            let t = Double(i) / spec.fps
            var buffer: CVPixelBuffer?
            CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &buffer)
            let b = buffer!
            CVPixelBufferLockBaseAddress(b, [])
            let c = CGContext(data: CVPixelBufferGetBaseAddress(b), width: spec.w, height: spec.h, bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(b),
                              space: CGColorSpace(name: CGColorSpace.itur_709)!, bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
            c.interpolationQuality = .high
            fill(c, try back.copyCGImage(at: CMTime(seconds: part.from + t, preferredTimescale: 600), actualTime: nil), CGRect(x: 0, y: 0, width: W, height: H), y: CGFloat(part.y ?? 0.5))
            if let selfie { window(c, try selfie.copyCGImage(at: CMTime(seconds: (part.selfieFrom ?? 0) + t, preferredTimescale: 600), actualTime: nil)) }
            if frame == 0, let image = c.makeImage(), let d = CGImageDestinationCreateWithURL(out.deletingPathExtension().appendingPathExtension("jpg") as CFURL, UTType.jpeg.identifier as CFString, 1, nil) {
                CGImageDestinationAddImage(d, image, [kCGImageDestinationLossyCompressionQuality: 0.7] as CFDictionary); CGImageDestinationFinalize(d)
            }
            CVPixelBufferUnlockBaseAddress(b, [])
            while !input.isReadyForMoreMediaData { usleep(2000) }
            adaptor.append(b, withPresentationTime: CMTime(value: CMTimeValue(frame), timescale: CMTimeScale(spec.fps)))
            frame += 1
        }
    }
}
input.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()
print(out.lastPathComponent, frame, "frames", writer.status == .completed ? "ok" : "\(String(describing: writer.error))")
