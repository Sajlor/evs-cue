import SwiftUI

@MainActor
final class Console: ObservableObject {
    @Published var snapshot: Snapshot?
    @Published var status = "STARTING"
    @Published var notice = ""
    @Published var xl = "Connect XL"
    @Published var deckWarning = ""
    var engine = Engine()
    private var wantsXL = false

    func toggleXL() {
        deckWarning = ""
        if xl == "XL connected" {
            wantsXL = false
            engine.disconnectXL()
            xl = "Connect XL"
            return
        }
        let client = engine
        wantsXL = true
        xl = "Connecting…"
        Task {
            do {
                try await client.connectXL()
                if client === engine { xl = "XL connected" }
            } catch {
                guard client === engine else { return }
                client.disconnectXL()
                wantsXL = false
                xl = "Connect XL"
                deckWarning = "XL unavailable. Check USB and HIDAPI, quit Elgato Stream Deck if running, then retry."
            }
        }
    }
    private var pending: [Command] = []
    private var generation = 0

    func enqueue(_ command: Command) {
        guard status == "READY" else { return }
        pending.append(command)
    }

    func restart() {
        generation += 1
        status = "RESTARTING"
        snapshot = nil
        pending.removeAll()
        notice = ""
        xl = "Connect XL"
        deckWarning = ""
        engine.stop()
        engine = Engine()
        Task { await run() }
    }

    func run() async {
        let id = generation
        let client = engine
        do {
            try await client.start()
            while id == generation && !Task.isCancelled {
                if !pending.isEmpty {
                    let command = pending.removeFirst()
                    do {
                        try await client.send(command)
                    } catch {
                        guard id == generation else { return }
                        pending.removeAll()
                        notice = "Command unconfirmed. Check the queue before continuing."
                    }
                }
                let state = try await client.read()
                guard id == generation else { return }
                snapshot = state
                if status != "READY" && wantsXL { toggleXL() }
                status = "READY"
                if xl == "XL connected" && !client.xlRunning {
                    client.disconnectXL()
                    xl = "Connect XL"
                    wantsXL = false
                    deckWarning = "XL disconnected. Check the queue before reconnecting."
                }
                if pending.isEmpty { try await Task.sleep(for: .milliseconds(80)) }
            }
        } catch {
            guard id == generation else { return }
            client.stop()
            snapshot = nil
            pending.removeAll()
            xl = "Connect XL"
            status = "ENGINE FAULT"
            notice = "Check the Python environment and restart the cue engine."
        }
    }
}

extension Cue {
    var rgb: (Double, Double, Double) {
        let value = Int(color.trimmingCharacters(in: CharacterSet(charactersIn: "#")), radix: 16) ?? 0
        return (Double(value >> 16) / 255, Double((value >> 8) & 255) / 255, Double(value & 255) / 255)
    }
    var tint: Color { Color(red: rgb.0, green: rgb.1, blue: rgb.2) }
    var ink: Color { rgb.0 * 0.299 + rgb.1 * 0.587 + rgb.2 * 0.114 > 0.47 ? .black : .white }
}

struct Pad: ButtonStyle {
    let fill: Color
    let ink: Color
    @Environment(\.isEnabled) var enabled
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.font(.system(size: 15, weight: .bold)).lineLimit(1)
            .minimumScaleFactor(0.55).foregroundStyle(ink)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(fill, in: RoundedRectangle(cornerRadius: 10))
            .opacity(enabled ? (configuration.isPressed ? 0.62 : 1) : 0.4)
            .contentShape(Rectangle())
    }
}

struct Dashboard: View {
    @ObservedObject var model: Console
    @State private var restart = false
    private var queue: [Cue] { model.snapshot?.queue ?? [] }
    private let panel = Color(red: 0.105, green: 0.132, blue: 0.20)

    var body: some View {
        VStack(spacing: 20) {
            HStack(spacing: 12) {
                Image(systemName: "square.stack.3d.up.fill").foregroundStyle(.cyan)
                Text("EVS Cue").font(.title2.bold())
                Text("M2 DEV").font(.caption.monospaced()).foregroundStyle(.secondary)
                Spacer()
                Button { model.toggleXL() } label: {
                    Label(model.xl, systemImage: "square.grid.3x3.fill")
                }
                .tint(model.xl == "XL connected" ? Color.mint : Color.secondary)
                .disabled(model.status != "READY" || model.xl == "Connecting…")
                .help(model.xl == "XL connected" ? "Disconnect XL" : "Connect Stream Deck XL")
                Circle().fill(model.status == "READY" ? Color.mint : Color.orange).frame(width: 8)
                Text(model.status).font(.system(.caption, design: .monospaced).bold())
                Menu {
                    Button("Restart Cue Engine…") { restart = true }
                } label: { Image(systemName: "gearshape") }
                .menuStyle(.borderlessButton).fixedSize().help("Setup")
            }.frame(height: 32)
            if !model.deckWarning.isEmpty {
                HStack {
                    Text(model.deckWarning)
                    Spacer()
                    Button("Dismiss") { model.deckWarning = "" }
                }.foregroundStyle(.orange)
            }
            if !model.notice.isEmpty {
                HStack {
                    Text(model.notice)
                    Spacer()
                    if model.status == "READY" { Button("Dismiss") { model.notice = "" } }
                    else { Button("Restart Engine") { model.restart() } }
                }.foregroundStyle(.orange)
            }
            HStack(spacing: 16) {
                VStack(spacing: 14) {
                    ZStack {
                        RoundedRectangle(cornerRadius: 16).fill(queue.first?.tint ?? panel)
                        VStack(spacing: 12) {
                            Text("CURRENT CUE").tracking(2).font(.caption.bold())
                            Text(queue.first?.name ?? (model.status == "READY" ? "Standby" : "—"))
                                .font(.system(size: 76, weight: .heavy, design: .rounded))
                                .lineLimit(1).minimumScaleFactor(0.2)
                        }.padding().foregroundStyle(queue.first?.ink ?? Color.white.opacity(0.75))
                    }
                    HStack(spacing: 12) {
                        Button { model.enqueue(.next) } label: {
                            Label("NEXT", systemImage: "forward.end.fill")
                        }.buttonStyle(Pad(fill: .white, ink: .black)).keyboardShortcut(.return, modifiers: [])
                        Button { model.enqueue(.clear) } label: {
                            Label("CLEAR", systemImage: "trash")
                        }.buttonStyle(Pad(fill: panel, ink: .white)).frame(width: 135)
                    }.frame(height: 60).disabled(queue.isEmpty)
                }
                VStack(alignment: .leading, spacing: 14) {
                    HStack {
                        Text("UP NEXT").tracking(1.5).font(.caption.bold())
                        Spacer()
                        Text("\(queue.count) total").monospacedDigit().foregroundStyle(.secondary)
                    }
                    Divider()
                    if queue.count < 2 {
                        Spacer()
                        Text("No upcoming cues").foregroundStyle(.secondary).frame(maxWidth: .infinity)
                        Spacer()
                    } else {
                        ScrollView {
                            LazyVStack(spacing: 12) {
                                ForEach(1..<max(1, queue.count), id: \.self) { i in
                                    if queue.indices.contains(i) {
                                        HStack {
                                            Text(String(format: "%02d", i)).font(.body.monospacedDigit()).foregroundStyle(.secondary)
                                            RoundedRectangle(cornerRadius: 4).fill(queue[i].tint).frame(width: 24, height: 24)
                                            Text(queue[i].name).bold().lineLimit(1)
                                            Spacer()
                                        }
                                    }
                                }
                            }
                        }
                    }
                }.padding(18).frame(width: 260).background(panel, in: RoundedRectangle(cornerRadius: 16))
            }
            HStack {
                Text("ADD CUE").tracking(1.5).font(.caption.bold())
                Spacer()
                Text("Return   →   Next").foregroundStyle(.secondary).font(.caption)
            }
            let buttons = model.snapshot?.buttons ?? []
            ScrollView(.horizontal, showsIndicators: buttons.count > 7) {
                HStack(spacing: 10) {
                    ForEach(buttons.indices, id: \.self) { i in
                        let cue = buttons[i]
                        Button(cue.name) { model.enqueue(.add(i)) }
                            .buttonStyle(Pad(fill: cue.tint, ink: cue.ink))
                            .frame(width: 103, height: 78)
                            .disabled(queue.count >= 500)
                    }
                }
            }.frame(height: 88)
        }
        .padding(24).frame(minWidth: 840, minHeight: 540)
        .background(Color(red: 0.048, green: 0.064, blue: 0.112))
        .preferredColorScheme(.dark)
        .alert("Restart Cue Engine?", isPresented: $restart) {
            Button("Cancel", role: .cancel) {}
            Button("Restart", role: .destructive) { model.restart() }
        } message: { Text("This empties the queue and keeps your saved configuration.") }
    }
}
