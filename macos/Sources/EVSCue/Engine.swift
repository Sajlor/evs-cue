import Foundation

struct Cue: Codable, Equatable {
    let name: String
    let color: String
}

struct Snapshot: Decodable {
    let buttons: [Cue]
    let queue: [Cue]
}

enum Command {
    case add(Int), next, clear

    var body: [String: Any] {
        switch self {
        case .add(let index): return ["action": "add", "index": index]
        case .next: return ["action": "next"]
        case .clear: return ["action": "clear"]
        }
    }
}

final class Engine {
    private let child = Process()
    private let input = Pipe()
    private let output = Pipe()
    private var base: URL?
    private var token = ""
    private let session: URLSession = {
        let config = URLSessionConfiguration.ephemeral
        config.timeoutIntervalForRequest = 2
        config.urlCache = nil
        config.connectionProxyDictionary = [:]
        return URLSession(configuration: config)
    }()

    func start() async throws {
        let resources = Bundle.main.resourceURL!
        let runtime = try String(contentsOf: resources.appendingPathComponent("runtime.txt"),
                                 encoding: .utf8).components(separatedBy: "\n")
        guard runtime.count >= 2 else { throw URLError(.fileDoesNotExist) }
        child.executableURL = URL(fileURLWithPath: runtime[0])
        child.currentDirectoryURL = resources.appendingPathComponent("backend")
        child.arguments = ["-B", "-s", "-m", "macos.native"]
        child.environment = ["PYTHONPATH": runtime[1], "HOME": NSHomeDirectory(),
                             "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"]
        child.standardInput = input
        child.standardOutput = output
        try child.run()
        let pipe = output.fileHandleForReading
        let line = try await Task.detached {
            var bytes = Data()
            while bytes.count < 128, let byte = try pipe.read(upToCount: 1)?.first {
                if byte == 10 { break }
                bytes.append(byte)
            }
            return String(decoding: bytes, as: UTF8.self)
        }.value
        let parts = line.split(separator: " ")
        guard parts.count == 2, let port = UInt16(parts[0]), parts[1].count == 64 else {
            throw URLError(.cannotConnectToHost)
        }
        token = String(parts[1])
        base = URL(string: "http://127.0.0.1:\(port)/api/")
    }

    private func request(_ command: Command?) async throws -> Data {
        guard let base, child.isRunning else { throw URLError(.notConnectedToInternet) }
        var req = URLRequest(url: base.appendingPathComponent(command == nil ? "state" : "action"))
        req.setValue(token, forHTTPHeaderField: "X-EVS-Session")
        if let command {
            req.httpMethod = "POST"
            req.httpBody = try JSONSerialization.data(withJSONObject: command.body)
            req.setValue("application/json", forHTTPHeaderField: "Content-Type")
            let auth = Data("admin:\(token)".utf8).base64EncodedString()
            req.setValue("Basic " + auth, forHTTPHeaderField: "Authorization")
        }
        let (data, response) = try await session.data(for: req)
        guard (response as? HTTPURLResponse)?.statusCode == 200 else {
            throw URLError(.badServerResponse)
        }
        return data
    }

    func read() async throws -> Snapshot {
        try JSONDecoder().decode(Snapshot.self, from: await request(nil))
    }

    func send(_ command: Command) async throws {
        _ = try await request(command)
    }

    func stop() {
        session.invalidateAndCancel()
        try? input.fileHandleForWriting.close()
    }
}
