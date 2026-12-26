import SwiftUI
import UniformTypeIdentifiers

struct BrandMark: View {
    let custom: NSImage?
    private static let nep = Bundle.main.url(forResource: "nep-logo", withExtension: "svg")
        .flatMap { NSImage(contentsOf: $0) }

    var body: some View {
        if let image = custom ?? Self.nep {
            Image(nsImage: image).resizable().scaledToFit()
                .accessibilityLabel(custom == nil ? "NEP" : "Custom logo")
        } else {
            Text("NEP").bold()
        }
    }
}

struct Branding: View {
    @ObservedObject var model: Console
    @Environment(\.dismiss) private var dismiss
    @State private var name = ""
    @State private var message = ""
    @State private var busy = false

    private func save(_ operation: @escaping () async throws -> Void) {
        busy = true
        message = ""
        Task {
            defer { busy = false }
            do {
                try await operation()
                message = "Saved"
            } catch {
                message = "Could not save. Check the engine, title length or image limits."
            }
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Monitor name and logo").font(.title2.bold())
            HStack {
                TextField("EVS Cue", text: $name)
                Button("Save name") {
                    let text = name.trimmingCharacters(in: .whitespacesAndNewlines)
                    save {
                        try await model.engine.title(text)
                        name = text.isEmpty ? "EVS Cue" : text
                    }
                }.disabled(name.unicodeScalars.count > 50)
            }
            Text("Up to 50 characters. Save a blank name to restore EVS Cue.").foregroundStyle(.secondary)
            Divider()
            HStack(spacing: 18) {
                BrandMark(custom: model.logo).frame(width: 110, height: 66)
                VStack(alignment: .leading, spacing: 8) {
                    HStack {
                        Button("Choose logo…") {
                            let panel = NSOpenPanel()
                            panel.allowedContentTypes = [.png, .jpeg]
                            guard panel.runModal() == .OK, let url = panel.url else { return }
                            save {
                                let size = try url.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
                                guard size < 4 * 1024 * 1024 else { throw URLError(.dataLengthExceedsMaximum) }
                                try await model.engine.setLogo(Data(contentsOf: url))
                            }
                        }
                        Button("Restore NEP") { save { try await model.engine.setLogo(nil) } }
                            .disabled(model.snapshot?.logo_version == nil)
                    }
                    Text("PNG or JPEG, up to 4 MP and under 4 MB.").foregroundStyle(.secondary)
                }
            }
            Divider()
            HStack {
                Text(message).font(.callout)
                Spacer()
                Button("Done") { dismiss() }.keyboardShortcut(.cancelAction)
            }
        }.disabled(busy).padding(24).frame(width: 510)
            .onAppear { name = model.snapshot?.monitor_title ?? "EVS Cue" }
    }
}
