import XCTest
import CoreImage
@testable import EVSCue

@MainActor
final class NetworkTests: XCTestCase {
    let a = Interface(name: "en7", id: "192.168.10.11")
    let b = Interface(name: "en7", id: "192.168.10.12")
    let other = Interface(name: "en0", id: "192.168.20.21")

    func testAddressChangesAndQR() async throws {
        let model = Console()
        model.status = "READY"
        var changes = [String?]()
        model.monitorBinding = { ip in
            changes.append(ip)
            return ip.flatMap { URL(string: "http://\($0):8080/monitor") }
        }
        await model.reconcile([a, other])
        await model.setSharing(a.id)
        await model.reconcile([other, b, a])
        XCTAssertEqual(changes, [a.id])
        try verifyCode(model.webURL, host: a.id)
        await model.reconcile([other, b])
        try verifyCode(model.webURL, host: b.id)
        await model.reconcile([other])
        XCTAssertNil(model.webURL)
        XCTAssertEqual(model.sharingInterface, "en7")
        await model.reconcile([other, a])
        XCTAssertEqual(model.webURL?.host, a.id)
        await model.setSharing(nil)
        await model.reconcile([other, b])
        XCTAssertNil(model.webURL)
        XCTAssertNil(model.sharingInterface)
        XCTAssertEqual(changes, [a.id, b.id, nil, a.id, nil])
        try verifyCode(URL(string: "http://evs-cue.local:8080/monitor"), host: "evs-cue.local")
    }

    private func verifyCode(_ url: URL?, host: String) throws {
        let code = try XCTUnwrap(MonitorSharing.qr(XCTUnwrap(url)))
        let image = CIImage(cgImage: code).transformed(by: .init(scaleX: 10, y: 10))
        let padded = image.composited(over: CIImage(color: .white).cropped(to: image.extent.insetBy(dx: -50, dy: -50)))
        let detector = try XCTUnwrap(CIDetector(ofType: CIDetectorTypeQRCode, context: nil))
        let feature = detector.features(in: padded).first as? CIQRCodeFeature
        XCTAssertEqual(feature?.messageString, "http://\(host):8080/monitor")
    }

    func testStopWhileWaitingAndRetryFailedBind() async {
        let model = Console()
        model.status = "READY"
        var attempts = 0
        model.monitorBinding = { ip in
            attempts += 1
            if attempts == 1 { throw URLError(.cannotConnectToHost) }
            return ip.flatMap { URL(string: "http://\($0):8177/monitor") }
        }
        await model.reconcile([a])
        await model.setSharing(a.id)
        XCTAssertNil(model.webURL)
        await model.reconcile([a])
        XCTAssertEqual(model.webURL?.port, 8177)
        await model.reconcile([])
        await model.setSharing(nil)
        await model.reconcile([a])
        XCTAssertNil(model.webURL)
        XCTAssertEqual(attempts, 4)
    }
}
