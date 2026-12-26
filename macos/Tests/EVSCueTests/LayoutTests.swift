import XCTest
@testable import EVSCue

final class LayoutTests: XCTestCase {
    func layout() -> DeckLayout {
        DeckLayout(Snapshot(buttons: Array(DeckLayout.presets.prefix(7)), queue: [],
                            setup_keys: [:], next_keys: [:], clear_keys: [:],
                            colour_layouts: [:], monitor_title: "EVS Cue", logo_version: nil))
    }

    func testIndependentAssignmentsAndControlCollision() {
        var config = layout()
        config.place(1, at: 0, size: 32)
        XCTAssertEqual(config.slots(32)[1], 0)
        XCTAssertEqual(config.slots(6)[0], 0)
        config.move(.next, to: 0, size: 32)
        XCTAssertEqual(config.slots(32)[30], 1)
        XCTAssertNil(config.slots(32)[0])
        config.move(.clear, to: 0, size: 32)
        XCTAssertEqual(config.position(.clear, 32), 31)
        config.place(2, at: 0, size: 32)
        XCTAssertNil(config.slots(32)[0])
    }

    func testRemoveAndReorderKeepExplicitAssignments() {
        var config = layout()
        config.place(3, at: 20, size: 32)
        config.remove(0)
        XCTAssertEqual(config.slots(32)[20], 2)
        config.reorder(2, 1)
        XCTAssertEqual(config.slots(32)[20], 1)
        XCTAssertEqual(config.resolved.buttons[1].name, "YELLOW")
        config.add("#888888")
        XCTAssertEqual(config.slots(32)[0], 6)
        XCTAssertEqual(config.resolved.buttons.last?.name, "#888888")
    }

    func testNamesAndLimits() {
        var config = layout()
        config.buttons[0].color = "#00FFFF"
        XCTAssertEqual(config.resolved.buttons[0].name, "CYAN")
        config.buttons[0].name = " Replay "
        XCTAssertEqual(config.resolved.buttons[0].name, "Replay")
        for _ in 0..<32 { config.add("#123456") }
        XCTAssertEqual(config.buttons.count, 30)
        for _ in 0..<32 { config.remove(0) }
        XCTAssertEqual(config.buttons.count, 1)
    }
}
