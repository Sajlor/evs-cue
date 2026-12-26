import SwiftUI

@MainActor
final class Console: ObservableObject {
    @Published var snapshot: Snapshot?
    @Published var logo: NSImage?
    private var logoVersion: String?
    @Published var status = "STARTING"
    @Published var notice = ""
    @Published var xl = "Connect XL"
    @Published var deckWarning = ""
    @Published var webURL: URL?
    @Published var networks: [Interface] = []
    @Published var sharingInterface: String?
    @Published var bonjourURL: URL?
    @Published var bonjourFailed = false
    let bonjour = Bonjour()
    var monitorBinding: ((String?) async throws -> URL?)?
    @Published var sharingBusy = false
    @Published var sharingError = ""
    @Published var sharingAddress = ""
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
        resetSharing()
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
                if state.logo_version != logoVersion {
                    var image: NSImage?
                    if state.logo_version != nil, let bytes = try? await client.logo() {
                        image = NSImage(data: bytes)
                    }
                    guard id == generation else { return }
                    logo = image
                    logoVersion = state.logo_version
                }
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
            resetSharing()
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
    var ink: Color { rgb.0 * 0.299 + rgb.1 * 0.587 + rgb.2 * 0.114 > 150.0 / 255.0 ? .black : .white }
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
    @Environment(\.openWindow) private var openWindow
    @Environment(\.dismissWindow) private var dismissWindow
    @State private var monitorOnly = false
    private let navy = Color(red: 21/255, green: 27/255, blue: 59/255)
    private let line = Color(red: 52/255, green: 64/255, blue: 103/255)
    private let muted = Color(red: 165/255, green: 177/255, blue: 207/255)
    private var buttons: [Cue] { model.snapshot?.buttons ?? [] }

    var body: some View {
        VStack(spacing: 0) {
            GeometryReader { geo in
                let w = geo.size.width
                let h = geo.size.height
                let unit = min(w, h)
                let size = min(80, w * 0.036, h * 0.068)
                VStack(spacing: 0) {
                    header(w, h, size)
                    VStack(spacing: unit * 0.005) {
                        ForEach(0..<7, id: \.self) { i in
                            if let cue = queue.dropFirst(i).first {
                                Text(cue.name).tracking(size * 0.04)
                                    .font(.system(size: size, weight: .bold))
                                    .lineLimit(1).minimumScaleFactor(0.35)
                                    .foregroundStyle(cue.ink)
                                    .padding(.horizontal, size * 0.6)
                                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                                    .background(cue.tint, in: RoundedRectangle(cornerRadius: unit * 0.0055))
                            } else {
                                Color.clear
                            }
                        }
                    }
                    .padding(.horizontal, w * 0.018).padding(.vertical, unit * 0.01)
                }
            }
            if !model.deckWarning.isEmpty {
                HStack {
                    Text(model.deckWarning)
                    Spacer()
                    Button("Dismiss") { model.deckWarning = "" }
                }.padding(8).foregroundStyle(.orange)
            }
            if !model.notice.isEmpty {
                HStack {
                    Text(model.notice)
                    Spacer()
                    if model.status == "READY" { Button("Dismiss") { model.notice = "" } }
                    else { Button("Restart Engine") { model.restart() } }
                }.padding(8).foregroundStyle(.orange)
            }
            if model.sharingInterface != nil || !monitorOnly || !model.sharingError.isEmpty {
                MonitorSharing(model: model)
            }
            if !monitorOnly { controls }
        }
        .frame(minWidth: 840, minHeight: 560)
        .foregroundStyle(Color(red: 244/255, green: 246/255, blue: 1))
        .background(Color(red: 14/255, green: 19/255, blue: 41/255))
        .preferredColorScheme(.dark)
        .onDisappear { dismissWindow(id: "configuration") }
        .alert("Restart Cue Engine?", isPresented: $restart) {
            Button("Cancel", role: .cancel) {}
            Button("Restart", role: .destructive) { model.restart() }
        } message: { Text("This empties the queue and keeps your saved configuration.") }
    }

    private func header(_ w: CGFloat, _ h: CGFloat, _ size: CGFloat) -> some View {
        ZStack {
            Text(model.snapshot?.monitor_title ?? "EVS Cue")
                .font(.system(size: size, weight: .bold))
                .lineLimit(1).minimumScaleFactor(0.55).frame(width: w * 0.44)
            HStack(spacing: w * 0.01) {
                BrandMark(custom: model.logo)
                    .frame(width: model.logo == nil ? min(150, w * 0.08) : w * 0.21,
                           height: h * 0.086, alignment: .leading)
                Spacer()
                HStack(spacing: 8) {
                    Text("Queue")
                    Text(model.snapshot == nil ? "—" : String(queue.count)).bold()
                }.monospacedDigit().font(.system(size: min(26, w * 0.0155)))
                    .padding(.horizontal, 10).padding(.vertical, 4)
                    .background(Color(red: 32/255, green: 43/255, blue: 82/255), in: Capsule())
                    .overlay(Capsule().stroke(line))
                VStack(alignment: .trailing, spacing: 1) {
                    TimelineView(.periodic(from: .now, by: 1)) { context in
                        Text(context.date, format: .verbatim("\(hour: .twoDigits(clock: .twentyFourHour, hourCycle: .zeroBased)):\(minute: .twoDigits):\(second: .twoDigits)", timeZone: .current, calendar: .current))
                            .font(.system(size: min(44, w * 0.0225), weight: .bold)).monospacedDigit()
                    }
                    Button(monitorOnly ? "Show controls" : "Monitor only") { monitorOnly.toggle() }
                        .buttonStyle(.plain).foregroundStyle(muted).font(.system(size: min(17, max(10, w * 0.01))))
                        .keyboardShortcut("m", modifiers: [.command, .shift])
                }
            }.padding(.horizontal, w * 0.018)
        }.frame(height: h * 0.11).background(navy)
            .overlay(alignment: .bottom) { line.frame(height: 1) }
    }

    private var controls: some View {
        VStack(spacing: 10) {
            HStack(spacing: 10) {
                Circle().fill(model.status == "READY" ? Color.mint : Color.orange).frame(width: 8)
                Text(model.status).font(.caption.monospaced().bold())
                Spacer()
                Button { model.toggleXL() } label: { Label(model.xl, systemImage: "square.grid.3x3.fill") }
                    .disabled(model.status != "READY" || model.xl == "Connecting…")
                    .help(model.xl == "XL connected" ? "Disconnect XL" : "Connect Stream Deck XL")
                Button { openWindow(id: "configuration") } label: { Label("Configuration", systemImage: "slider.horizontal.3") }
                    .disabled(model.snapshot == nil).keyboardShortcut(",", modifiers: .command)
                Menu {
                    Button("Restart Cue Engine…") { restart = true }
                } label: { Image(systemName: "gearshape") }
                .menuStyle(.borderlessButton).fixedSize().help("Setup")
            }
            HStack(spacing: 8) {
                GeometryReader { area in
                    ScrollView(.horizontal, showsIndicators: buttons.count > 7) {
                        HStack(spacing: 6) {
                            ForEach(buttons.indices, id: \.self) { i in
                                let cue = buttons[i]
                                Button(cue.name) { model.enqueue(.add(i)) }
                                    .buttonStyle(Pad(fill: cue.tint, ink: cue.ink))
                                    .frame(width: (area.size.width - 36) / 7, height: 48)
                                    .disabled(queue.count >= 500)
                            }
                        }
                    }
                }
                Button("NEXT") { model.enqueue(.next) }
                    .buttonStyle(Pad(fill: .white, ink: .black)).frame(width: 99)
                    .keyboardShortcut(.return, modifiers: []).disabled(queue.isEmpty)
                Button("CLEAR") { model.enqueue(.clear) }
                    .buttonStyle(Pad(fill: line, ink: .white)).frame(width: 88).disabled(queue.isEmpty)
            }.frame(height: 48)
        }.padding(.horizontal, 16).padding(.vertical, 12).background(navy)
            .overlay(alignment: .top) { line.frame(height: 1) }
    }
}
