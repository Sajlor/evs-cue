import SwiftUI

final class Delegate: NSObject, NSApplicationDelegate {
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

@main
struct EVSCueApp: App {
    @NSApplicationDelegateAdaptor(Delegate.self) var delegate
    @StateObject private var console = Console()

    var body: some Scene {
        Window("EVS Cue", id: "console") {
            Dashboard(model: console)
                .task { await console.run() }
                .task { await console.watchInterfaces() }
                .onReceive(NotificationCenter.default.publisher(for: NSApplication.willTerminateNotification)) { _ in
                    console.resetSharing()
                    console.engine.stop()
                }
        }.defaultSize(width: 900, height: 610)
        #if STANDALONE
        .commands {
            CommandGroup(replacing: .appInfo) {
                Button("About EVS Cue") {
                    NSApplication.shared.orderFrontStandardAboutPanel(options: [
                        .applicationName: "EVS Cue",
                        .applicationVersion: "1.0-beta.1",
                        .version: "1",
                        .credits: NSAttributedString(string: "Apple Silicon • Internal test build")
                    ])
                }
            }
        }
        #endif
        Window("EVS Cue Configuration", id: "configuration") {
            ConfigurationView(model: console)
        }.defaultSize(width: 1050, height: 680)
    }
}
