import SwiftUI

private enum Pick: Equatable {
    case row(Int), control(DeckControl)
}

private let panel = Color(red: 23/255, green: 31/255, blue: 61/255)
private let keyBorder = Color(red: 52/255, green: 64/255, blue: 103/255)
private let muted = Color(red: 165/255, green: 177/255, blue: 207/255)
private let accent = Color(red: 107/255, green: 171/255, blue: 1)

struct ConfigurationView: View {
    @ObservedObject var model: Console
    @State private var branding = false

    var body: some View {
        VStack(spacing: 0) {
            HStack(spacing: 18) {
                BrandMark(custom: model.logo).frame(width: 82, height: 42)
                Text("Configuration").font(.title2.bold())
                Spacer()
                Button { branding = true } label: { Label("Name & logo", systemImage: "photo") }
                Text(model.xl == "XL connected" ? "XL connected" : model.status)
                    .font(.callout.weight(.medium)).foregroundStyle(.mint)
            }.padding(.horizontal, 22).frame(height: 74)
                .background(Color(red: 21/255, green: 27/255, blue: 59/255))
            MonitorSharing(model: model, configuration: true)
            if let state = model.snapshot {
                Editor(model: model, state: state)
            } else {
                Text(model.status).frame(maxWidth: .infinity, maxHeight: .infinity)
            }
        }
        .frame(minWidth: 970, minHeight: 680)
        .background(Color(red: 14/255, green: 19/255, blue: 41/255))
        .preferredColorScheme(.dark)
        .sheet(isPresented: $branding) { Branding(model: model) }
    }
}

private struct Editor: View {
    let model: Console
    let state: Snapshot
    @State private var draft: DeckLayout
    @State private var saved: DeckLayout
    @State private var size = 32
    @State private var pick: Pick?
    @State private var message = ""
    @State private var saving = false
    @State private var hoverKey: Int?
    @Environment(\.dismiss) private var dismiss

    init(model: Console, state: Snapshot) {
        self.model = model
        self.state = state
        let config = DeckLayout(state)
        _draft = State(initialValue: config)
        _saved = State(initialValue: config)
    }

    private var dirty: Bool { draft != saved }
    private var columns: Int { size == 32 ? 8 : size == 15 ? 5 : 3 }

    var body: some View {
        VStack(spacing: 0) {
            HStack(alignment: .top, spacing: 16) {
                VStack(alignment: .leading, spacing: 14) {
                    HStack {
                        Text("Stream Deck").font(.headline)
                        Spacer()
                        Picker("Model", selection: $size) {
                            Text("Mini · 6").tag(6)
                            Text("Standard / MK.2 · 15").tag(15)
                            Text("XL · 32").tag(32)
                        }.labelsHidden().frame(width: 202).onChange(of: size) { pick = nil }
                    }
                    preview
                    HStack {
                        ForEach(DeckControl.allCases, id: \.self) { control in
                            Button("Assign " + control.rawValue) { select(.control(control)) }
                                .buttonStyle(.borderedProminent)
                                .tint(pick == .control(control) ? Color.blue : keyBorder)
                        }
                    }
                    Text(hint).font(.callout).foregroundStyle(pick == nil ? muted : accent)
                        .frame(height: 32, alignment: .topLeading)
                }.padding(16).frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
                    .background(panel, in: RoundedRectangle(cornerRadius: 12))
                cueEditor.frame(width: 372).background(panel, in: RoundedRectangle(cornerRadius: 12))
            }.padding(16)
            Divider()
            HStack(spacing: 14) {
                Text(message.isEmpty ? (dirty ? "Unsaved changes" : "Changes apply to new cues after saving.") : message)
                    .foregroundStyle(muted).lineLimit(2)
                Spacer()
                Button("Revert") { draft = saved; pick = nil; message = "" }.disabled(!dirty)
                Button(dirty ? "Cancel" : "Done") { dismiss() }
                Button("Save configuration") { save() }.buttonStyle(.borderedProminent)
                    .keyboardShortcut("s", modifiers: .command).disabled(!dirty)
            }.padding(18)
        }.disabled(saving)
    }

    private var hint: String {
        switch pick {
        case .control(let c): return "Select a colour or empty key for " + c.rawValue + "."
        case .row(let i): return "Select a key for " + draft.buttons[i].label + ". Occupied colours swap places."
        case nil: return "Drag colours onto keys or select Move. Right-click a colour key to unassign it."
        }
    }

    private var preview: some View {
        GeometryReader { area in
            let rows = size / columns
            let side = min(94, (area.size.width - CGFloat(columns - 1) * 7) / CGFloat(columns),
                           (area.size.height - CGFloat(rows - 1) * 7) / CGFloat(rows))
            let slots = draft.slots(size)
            LazyVGrid(columns: Array(repeating: GridItem(.fixed(side), spacing: 7), count: columns), spacing: 7) {
                ForEach(0..<size, id: \.self) { key in
                    keyView(key, slots[key]).frame(width: side, height: side)
                }
            }.frame(maxWidth: .infinity, maxHeight: .infinity)
        }.padding(12).background(Color.black.opacity(0.52), in: RoundedRectangle(cornerRadius: 13))
    }

    private func keyView(_ key: Int, _ row: Int?) -> some View {
        let control = draft.control(at: key, size: size)
        let cue = row.map { draft.buttons[$0] }
        let title = control?.rawValue ?? cue?.label ?? ""
        let ink = cue?.ink ?? Color.white
        return Button {
            if let pick { apply(pick, key) }
            else if let row { select(.row(row)) }
            else if let control { select(.control(control)) }
        } label: {
            ZStack(alignment: .topLeading) {
                RoundedRectangle(cornerRadius: 8).fill(cue?.tint ?? (control == nil ? panel : .black))
                Text(String(key + 1)).font(.system(size: 10, weight: .medium)).opacity(0.72).padding(5)
                Text(control == .next ? "NEXT\n\(state.queue.count)" : title)
                    .font(.system(size: 13, weight: .bold)).multilineTextAlignment(.center)
                    .lineLimit(2).minimumScaleFactor(0.55).padding(.horizontal, 3).padding(.top, 9)
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
            }.foregroundStyle(ink)
                .overlay(RoundedRectangle(cornerRadius: 8).stroke(hoverKey == key ? accent : keyBorder, lineWidth: hoverKey == key ? 3 : 1))
        }.buttonStyle(.plain)
        .accessibilityLabel("Key \(key + 1) " + (title.isEmpty ? "Empty" : title))
        .draggable(row.map { "cue:\($0)" } ?? "none")
        .dropDestination(for: String.self) { items, _ in
            guard control == nil, let payload = items.first else { return false }
            let parts = payload.split(separator: ":")
            guard parts.count == 2, let i = Int(parts[1]) else { return false }
            if parts[0] == "preset", DeckLayout.presets.indices.contains(i), draft.buttons.count < 30 {
                draft.add(DeckLayout.presets[i].color)
                apply(.row(draft.buttons.count - 1), key)
            } else if parts[0] == "cue", draft.buttons.indices.contains(i) {
                apply(.row(i), key)
            } else { return false }
            return true
        } isTargeted: { hovering in
            if hovering && control == nil { hoverKey = key }
            else if hoverKey == key { hoverKey = nil }
        }
        .contextMenu {
            if row != nil {
                Button("Unassign key") {
                    var slots = draft.slots(size)
                    slots[key] = nil
                    draft.colour_layouts[String(size)] = slots
                    select(nil)
                }
            }
        }
    }

    private func select(_ value: Pick?) {
        pick = value == pick ? nil : value
        message = ""
    }

    private func apply(_ value: Pick, _ key: Int) {
        if let reserved = draft.control(at: key, size: size) {
            if value == .control(reserved) { select(nil) }
            else { message = "That key is reserved for " + reserved.rawValue + "." }
            return
        }
        switch value {
        case .row(let i): draft.place(i, at: key, size: size)
        case .control(let control): draft.move(control, to: key, size: size)
        }
        select(nil)
    }

    private var cueEditor: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Common colours").font(.headline)
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 6), count: 7), spacing: 6) {
                ForEach(DeckLayout.presets.indices, id: \.self) { i in
                    let preset = DeckLayout.presets[i]
                    Button {
                        draft.add(preset.color)
                        select(nil)
                    } label: {
                        RoundedRectangle(cornerRadius: 6).fill(preset.tint).frame(height: 27)
                            .overlay(RoundedRectangle(cornerRadius: 6).stroke(.white.opacity(0.18)))
                    }.buttonStyle(.plain).help("Add " + preset.name)
                        .accessibilityLabel("Add " + preset.name)
                        .draggable("preset:\(i)").disabled(draft.buttons.count >= 30)
                }
            }
            Divider()
            HStack {
                Text("Colour order").font(.headline)
                Spacer()
                Text("\(draft.buttons.count) / 30").foregroundStyle(muted).monospacedDigit()
            }
            ScrollViewReader { reader in
                ScrollView {
                    VStack(spacing: 5) {
                        ForEach(draft.buttons.indices, id: \.self) { i in
                            rowView(i).id(i)
                        }
                    }
                }.onChange(of: draft.buttons.count) { old, new in
                    if new > old { reader.scrollTo(new - 1) }
                }
            }
            HStack {
                Button("Add button") { draft.add("#888888"); select(nil) }.disabled(draft.buttons.count >= 30)
                Button("Clear names") {
                    for i in draft.buttons.indices { draft.buttons[i].name = "" }
                    select(nil)
                }.help("Restore default colour names")
            }
        }.padding(16)
    }

    private func rowView(_ i: Int) -> some View {
        let row = draft.buttons[i]
        let key = draft.slots(size).firstIndex(of: i)
        return HStack(spacing: 6) {
            Text(key.map { String($0 + 1) } ?? "–").font(.caption.monospacedDigit())
                .foregroundStyle(muted).frame(width: 19).help("Assigned key")
            ColorPicker("Colour", selection: Binding(get: { row.tint }, set: { value in
                guard draft.buttons.indices.contains(i), let rgb = NSColor(value).usingColorSpace(.sRGB) else { return }
                let parts = [rgb.redComponent, rgb.greenComponent, rgb.blueComponent].map { Int((min(1, max(0, $0)) * 255).rounded()) }
                draft.buttons[i].color = String(format: "#%02x%02x%02x", parts[0], parts[1], parts[2])
                message = ""
            }), supportsOpacity: false).labelsHidden().help(row.color.uppercased())
            TextField(row.fallback, text: Binding(get: { row.name }, set: { name in
                guard draft.buttons.indices.contains(i) else { return }
                draft.buttons[i].name = String(name.unicodeScalars.prefix(40))
                message = ""
            })).accessibilityLabel("Name for " + row.fallback)
            Button { swap(i, i-1) } label: { Image(systemName: "chevron.up") }
                .buttonStyle(.plain).disabled(i == 0).help("Move up")
            Button { swap(i, i+1) } label: { Image(systemName: "chevron.down") }
                .buttonStyle(.plain).disabled(i + 1 == draft.buttons.count).help("Move down")
            Button("Move") { select(.row(i)) }.draggable("cue:\(i)")
                .buttonStyle(.borderedProminent).tint(pick == .row(i) ? Color.blue : keyBorder)
            Button { select(nil); draft.remove(i) } label: { Image(systemName: "trash") }
                .buttonStyle(.plain).disabled(draft.buttons.count == 1).help("Remove cue")
        }.padding(.vertical, 4).padding(.horizontal, 4)
            .background(pick == .row(i) ? keyBorder : Color.clear, in: RoundedRectangle(cornerRadius: 6))
    }

    private func swap(_ a: Int, _ b: Int) {
        select(nil)
        draft.reorder(a, b)
    }

    private func save() {
        saving = true
        pick = nil
        let config = draft
        Task {
            defer { saving = false }
            do {
                try await model.engine.configure(config)
                saved = config
                message = "Configuration saved."
            } catch {
                message = "Save failed. Check the engine and key assignments."
            }
        }
    }
}
