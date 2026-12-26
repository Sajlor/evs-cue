import Foundation

enum DeckControl: String, CaseIterable {
    case setup = "Setup", next = "NEXT", clear = "CLEAR"
}

struct DeckLayout: Codable, Equatable {
    var buttons: [Cue]
    var setup_keys: [String: Int]
    var next_keys: [String: Int]
    var clear_keys: [String: Int]
    var colour_layouts: [String: [Int?]]

    static let presets = [
        ("RED", "#e53935"), ("GREEN", "#43a047"), ("BLUE", "#1565c0"),
        ("YELLOW", "#ffeb3b"), ("ORANGE", "#fb8c00"), ("PURPLE", "#8e24aa"),
        ("WHITE", "#ffffff"), ("BROWN", "#8b4513"), ("PINK", "#ff82b2"),
        ("CYAN", "#00ffff"), ("MAGENTA", "#d81b60"), ("GOLD", "#ffd700"),
        ("SILVER", "#c0c0c0")
    ].map { Cue(name: $0.0, color: $0.1) }

    init(_ state: Snapshot) {
        buttons = state.buttons.map { $0.name == $0.fallback ? Cue(name: "", color: $0.color) : $0 }
        setup_keys = state.setup_keys
        next_keys = state.next_keys
        clear_keys = state.clear_keys
        colour_layouts = state.colour_layouts
    }

    var resolved: DeckLayout {
        var result = self
        result.buttons = buttons.map { Cue(name: $0.label, color: $0.color) }
        return result
    }

    func position(_ control: DeckControl, _ size: Int) -> Int {
        switch control {
        case .setup: return setup_keys[String(size)] ?? size - 3
        case .next: return next_keys[String(size)] ?? size - 2
        case .clear: return clear_keys[String(size)] ?? size - 1
        }
    }

    func control(at key: Int, size: Int) -> DeckControl? {
        DeckControl.allCases.first { position($0, size) == key }
    }

    func slots(_ size: Int) -> [Int?] {
        if let saved = colour_layouts[String(size)] { return saved }
        var rows = buttons.indices.makeIterator()
        return (0..<size).map { control(at: $0, size: size) == nil ? rows.next() : nil }
    }

    mutating func move(_ control: DeckControl, to key: Int, size: Int) {
        guard (0..<size).contains(key), self.control(at: key, size: size) == nil else { return }
        let model = String(size)
        var keys = slots(size)
        keys.swapAt(position(control, size), key)
        colour_layouts[model] = keys
        switch control {
        case .setup: setup_keys[model] = key
        case .next: next_keys[model] = key
        case .clear: clear_keys[model] = key
        }
    }

    mutating func place(_ row: Int, at key: Int, size: Int) {
        guard buttons.indices.contains(row), (0..<size).contains(key),
              control(at: key, size: size) == nil else { return }
        var keys = slots(size)
        if let from = keys.firstIndex(of: row) {
            keys.swapAt(from, key)
        } else {
            let displaced = keys[key]
            keys[key] = row
            if let free = keys.indices.first(where: { keys[$0] == nil && control(at: $0, size: size) == nil }) {
                keys[free] = displaced
            }
        }
        colour_layouts[String(size)] = keys
    }

    mutating func add(_ hex: String) {
        guard buttons.count < 30 else { return }
        buttons.append(Cue(name: "", color: hex))
        for size in [6, 15, 32] {
            guard let keys = colour_layouts[String(size)],
                  let free = keys.indices.first(where: { keys[$0] == nil && control(at: $0, size: size) == nil }) else { continue }
            colour_layouts[String(size)]?[free] = buttons.count - 1
        }
    }

    mutating func remove(_ row: Int) {
        guard buttons.count > 1, buttons.indices.contains(row) else { return }
        buttons.remove(at: row)
        colour_layouts = colour_layouts.mapValues { keys in
            keys.map { value in
                guard let index = value, index != row else { return nil }
                return index > row ? index - 1 : index
            }
        }
    }

    mutating func reorder(_ row: Int, _ other: Int) {
        guard buttons.indices.contains(row), buttons.indices.contains(other) else { return }
        buttons.swapAt(row, other)
        colour_layouts = colour_layouts.mapValues { keys in
            keys.map { $0 == row ? other : ($0 == other ? row : $0) }
        }
    }
}

extension Cue {
    var fallback: String {
        DeckLayout.presets.first { $0.color == color.lowercased() }?.name ?? color.uppercased()
    }
    var label: String {
        let trimmed = name.trimmingCharacters(in: .whitespacesAndNewlines)
        return trimmed.isEmpty ? fallback : trimmed
    }
}
