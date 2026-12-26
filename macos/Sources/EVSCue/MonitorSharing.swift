import SwiftUI
import CoreImage.CIFilterBuiltins

private struct Interface: Identifiable {
    let name: String
    let id: String

    static func available() -> [Interface] {
        var head: UnsafeMutablePointer<ifaddrs>?
        guard getifaddrs(&head) == 0, let head else { return [] }
        defer { freeifaddrs(head) }
        var result: [Interface] = []
        for ptr in sequence(first: head, next: { $0.pointee.ifa_next }) {
            let item = ptr.pointee
            guard let addr = item.ifa_addr, addr.pointee.sa_family == UInt8(AF_INET),
                  item.ifa_flags & UInt32(IFF_UP) != 0 else { continue }
            let name = String(cString: item.ifa_name)
            guard name.hasPrefix("en") || name.hasPrefix("bridge") else { continue }
            var buffer = [CChar](repeating: 0, count: Int(NI_MAXHOST))
            guard getnameinfo(addr, socklen_t(addr.pointee.sa_len), &buffer, socklen_t(buffer.count),
                              nil, 0, NI_NUMERICHOST) == 0 else { continue }
            let ip = String(cString: buffer)
            let parts = ip.split(separator: ".").compactMap { Int($0) }
            guard parts.count == 4, parts[0] == 10 || ip.hasPrefix("192.168.") ||
                    (parts[0] == 172 && (16...31).contains(parts[1])) else { continue }
            result.append(Interface(name: name, id: ip))
        }
        return result
    }
}

struct MonitorSharing: View {
    @ObservedObject var model: Console
    @State private var show = false
    @State private var networks: [Interface] = []
    var configuration = false
    @State private var copied = false

    private func refreshNetworks() {
        networks = Interface.available()
        if let host = model.webURL?.host {
            model.sharingAddress = host
        } else if !networks.contains(where: { $0.id == model.sharingAddress }) {
            model.sharingAddress = networks.count == 1 ? networks[0].id : ""
        }
    }

    var body: some View {
        if configuration {
            HStack(spacing: 14) {
                Toggle("Web sharing", isOn: Binding(
                    get: { model.webURL != nil },
                    set: { change($0 ? model.sharingAddress : nil) }
                )).toggleStyle(.switch).tint(.blue).fixedSize()
                    .disabled(model.webURL == nil && model.sharingAddress.isEmpty)
                if let url = model.webURL {
                    Link(url.absoluteString, destination: url).monospacedDigit()
                    Button { copied = false; show = true } label: {
                        Label("QR code", systemImage: "qrcode")
                    }.popover(isPresented: $show) { options }
                    Spacer()
                    Text("View only").foregroundStyle(.mint)
                } else {
                    networkPicker.frame(width: 290)
                    Button { refreshNetworks() } label: { Image(systemName: "arrow.clockwise") }
                        .help("Refresh networks")
                    Spacer()
                    Text("View-only HTTP · Use a trusted network").foregroundStyle(.secondary)
                }
            }.font(.callout).padding(.horizontal, 22).padding(.top, 14)
                .disabled(model.sharingBusy || model.status != "READY")
                .onAppear { refreshNetworks() }
                .onChange(of: model.webURL) { refreshNetworks() }
            if !model.sharingError.isEmpty {
                Text(model.sharingError).foregroundStyle(.orange).font(.callout)
            }
        } else {
            monitorBar
        }
    }

    private var networkPicker: some View {
        Picker("Network", selection: $model.sharingAddress) {
            Text(networks.isEmpty ? "No private network" : "Choose network").tag("")
            ForEach(networks) { network in
                Text("\(network.id)  ·  \(network.name)").tag(network.id)
            }
        }
    }

    private var monitorBar: some View {
        HStack(spacing: 12) {
            Button {
                refreshNetworks()
                copied = false
                model.sharingError = ""
                show = true
            } label: {
                Label("Web monitor", systemImage: model.webURL == nil ? "globe" : "qrcode")
            }.buttonStyle(.plain).foregroundStyle(Color(red: 107/255, green: 171/255, blue: 1))
                .disabled(model.status != "READY")
                .popover(isPresented: $show, arrowEdge: .top) { options }
            if let url = model.webURL {
                Link(url.absoluteString, destination: url).foregroundStyle(.white).monospacedDigit()
                Button { copy(url) } label: {
                    Image(systemName: copied ? "checkmark" : "doc.on.doc")
                }.buttonStyle(.plain).help("Copy monitor link")
                Spacer()
                Text("VIEW ONLY").font(.caption.bold()).foregroundStyle(.mint)
            } else {
                Text("Sharing off").foregroundStyle(.secondary)
                Spacer()
            }
        }.font(.callout).padding(.horizontal, 16).padding(.vertical, 7)
    }

    private var options: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("Web monitor").font(.title2.bold())
            if let url = model.webURL {
                if let image = qr(url) {
                    Image(decorative: image, scale: 1).interpolation(.none).resizable()
                        .frame(width: 174, height: 174).padding(16).background(.white)
                        .frame(maxWidth: .infinity)
                }
                Text("Scan with an iPad on the same network or open this address in a browser.")
                Text(url.absoluteString).textSelection(.enabled).font(.body.monospaced())
                HStack {
                    Button(copied ? "Copied" : "Copy link") { copy(url) }
                    Spacer()
                    Button("Stop sharing", role: .destructive) { change(nil) }
                }
            } else if networks.isEmpty {
                Text("Connect to a private Wi-Fi or Ethernet network, then reopen this menu.")
            } else {
                networkPicker
                Text("Anyone who can reach this address can view cues, title and logo over unencrypted HTTP. Use a trusted network. Controls stay private.")
                Button("Start sharing") { change(model.sharingAddress) }.disabled(model.sharingAddress.isEmpty).buttonStyle(.borderedProminent)
            }
            if !model.sharingError.isEmpty { Text(model.sharingError).foregroundStyle(.orange) }
        }.disabled(model.sharingBusy).padding(20).frame(width: 354).fixedSize(horizontal: false, vertical: true)
    }

    private func copy(_ url: URL) {
        NSPasteboard.general.clearContents()
        copied = NSPasteboard.general.setString(url.absoluteString, forType: .string)
    }

    private func change(_ host: String?) {
        guard !model.sharingBusy, host != "" else { return }
        model.sharingBusy = true
        model.sharingError = ""
        let engine = model.engine
        Task {
            defer { model.sharingBusy = false }
            do {
                let url = try await engine.share(host)
                guard model.engine === engine else { return }
                model.webURL = url
                copied = false
                model.sharingError = ""
                show = false
            } catch {
                model.sharingError = "Unable to confirm sharing. Check the network or restart the engine to stop sharing."
            }
        }
    }

    private func qr(_ url: URL) -> CGImage? {
        let filter = CIFilter.qrCodeGenerator()
        filter.message = Data(url.absoluteString.utf8)
        guard let output = filter.outputImage else { return nil }
        return CIContext().createCGImage(output, from: output.extent)
    }
}
