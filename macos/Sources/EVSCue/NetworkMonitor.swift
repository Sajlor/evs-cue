import Foundation

extension Console {
    func watchInterfaces() async {
        while !Task.isCancelled {
            await reconcile(Interface.available())
            try? await Task.sleep(for: .seconds(1))
        }
    }

    func resetSharing() {
        bonjour.stop()
        bonjourURL = nil
        bonjourFailed = false
        webURL = nil
        sharingInterface = nil
        sharingError = ""
        sharingBusy = false
    }

    func reconcile(_ interfaces: [Interface]) async {
        if networks != interfaces { networks = interfaces }
        guard !sharingBusy, status == "READY", let selected = sharingInterface else { return }
        let target = Interface.address(on: selected, preferred: sharingAddress, in: interfaces)
        if target != webURL?.host || !sharingError.isEmpty {
            await bindMonitor(target, interface: selected)
        }
    }

    func setSharing(_ address: String?) async {
        guard !sharingBusy, status == "READY" else { return }
        if let address {
            guard let match = networks.first(where: { $0.id == address }) else { return }
            await bindMonitor(address, interface: match.name)
        } else {
            await bindMonitor(nil, interface: nil)
        }
    }

    private func bindMonitor(_ address: String?, interface: String?) async {
        let client = engine
        let previous = sharingInterface
        sharingBusy = true
        sharingError = ""
        bonjour.stop()
        bonjourURL = nil
        bonjourFailed = false
        webURL = nil
        sharingInterface = interface ?? previous
        defer { if client === engine { sharingBusy = false } }
        do {
            let url = try await (monitorBinding ?? client.share)(address)
            guard engine === client else { return }
            sharingInterface = interface
            guard let address, let url, let interface else { return }
            sharingAddress = address
            webURL = url
            if monitorBinding == nil {
                bonjour.publish(interface: interface, url: url) { [weak self] result in
                    self?.bonjourURL = result
                    self?.bonjourFailed = result == nil
                }
            }
        } catch {
            guard engine === client else { return }
            sharingError = "Monitor change unconfirmed. Retrying…"
            if interface == nil {
                // A failed stop must never result in an automatic start.
                sharingInterface = nil
                sharingError = "Stop unconfirmed. Restart the engine to ensure sharing is off."
            }
        }
    }
}
