import Foundation
import dnssd

/// All registrations and callback delivery use the main queue.
final class Bonjour {
    private var connection: DNSServiceRef?
    private var service: DNSServiceRef?
    private var index: UInt32 = 0
    private var port: UInt16 = 0
    private var report: ((URL?) -> Void)?
    private let host = "evs-cue.local."

    func publish(interface: String, url: URL, report: @escaping (URL?) -> Void) {
        stop()
        self.report = report
        index = if_nametoindex(interface)
        var ip = in_addr()
        guard index != 0, let address = url.host, let number = url.port,
              inet_pton(AF_INET, address, &ip) == 1,
              DNSServiceCreateConnection(&connection) == 0, let connection else {
            fail()
            return
        }
        port = UInt16(number)
        var record: DNSRecordRef?
        let result = DNSServiceRegisterRecord(connection, &record, UInt32(kDNSServiceFlagsUnique),
            index, host, UInt16(kDNSServiceType_A), UInt16(kDNSServiceClass_IN), 4, &ip, 30,
            { ref, _, _, error, context in
                guard let context else { return }
                let owner = Unmanaged<Bonjour>.fromOpaque(context).takeUnretainedValue()
                guard ref == owner.connection else { return }
                if error == 0 { owner.advertise() } else { owner.fail() }
            }, Unmanaged.passUnretained(self).toOpaque())
        if result != 0 || DNSServiceSetDispatchQueue(connection, .main) != 0 { fail() }
    }

    private func advertise() {
        guard service == nil else { return }
        let path = Array("path=/monitor".utf8)
        let txt = [UInt8(path.count)] + path
        let result = DNSServiceRegister(&service, 0, index, "EVS Cue", "_http._tcp", "local.",
            host, port.bigEndian, UInt16(txt.count), txt,
            { ref, _, error, _, _, _, context in
                guard let context else { return }
                let owner = Unmanaged<Bonjour>.fromOpaque(context).takeUnretainedValue()
                guard owner.service == ref else { return }
                if error != 0 { owner.fail(); return }
                owner.report?(URL(string: "http://evs-cue.local:\(owner.port)/monitor"))
            }, Unmanaged.passUnretained(self).toOpaque())
        guard result == 0, let service, DNSServiceSetDispatchQueue(service, .main) == 0 else {
            fail()
            return
        }
    }

    private func fail() {
        let callback = report
        stop()
        callback?(nil)
    }

    func stop() {
        if let service { DNSServiceRefDeallocate(service) }
        if let connection { DNSServiceRefDeallocate(connection) }
        service = nil
        connection = nil
        report = nil
    }

    deinit { stop() }
}
