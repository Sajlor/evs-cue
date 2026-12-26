import Foundation

struct Cue: Codable, Equatable {
    var name: String
    var color: String
}

struct Snapshot: Decodable {
    let buttons: [Cue]
    let queue: [Cue]
    let setup_keys: [String: Int]
    let next_keys: [String: Int]
    let clear_keys: [String: Int]
    let colour_layouts: [String: [Int?]]
    let monitor_title: String
    let logo_version: String?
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
    private var deck: Process?
    private var deckInput: Pipe?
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
        #if STANDALONE
        let runtime = resources.appendingPathComponent("Runtime", isDirectory: true)
        child.executableURL = runtime.appendingPathComponent("CueWorker")
        child.currentDirectoryURL = runtime
        child.arguments = ["engine"]
        child.environment = ["HOME": NSHomeDirectory(), "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"]
        #else
        let runtime = try String(contentsOf: resources.appendingPathComponent("runtime.txt"),
                                 encoding: .utf8).components(separatedBy: "\n")
        guard runtime.count >= 2 else { throw URLError(.fileDoesNotExist) }
        child.executableURL = URL(fileURLWithPath: runtime[0])
        child.currentDirectoryURL = resources.appendingPathComponent("backend")
        child.arguments = ["-B", "-s", "-m", "macos.native"]
        child.environment = ["PYTHONPATH": runtime[1], "HOME": NSHomeDirectory(),
                             "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"]
        #endif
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

    private func request(_ path: String, method: String = "GET", data: Data? = nil,
                         type: String = "application/json") async throws -> Data {
        guard let base, child.isRunning else { throw URLError(.notConnectedToInternet) }
        let url = path == "logo.png" ? base.deletingLastPathComponent().appendingPathComponent(path)
                                    : base.appendingPathComponent(path)
        var req = URLRequest(url: url)
        req.setValue(token, forHTTPHeaderField: "X-EVS-Session")
        if method != "GET" {
            req.httpMethod = method
            req.httpBody = data
            req.setValue(type, forHTTPHeaderField: "Content-Type")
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
        try JSONDecoder().decode(Snapshot.self, from: await request("state"))
    }

    func send(_ command: Command) async throws {
        _ = try await request("action", method: "POST",
                              data: JSONSerialization.data(withJSONObject: command.body))
    }

    func share(_ address: String?) async throws -> URL? {
        struct Result: Decodable { let url: URL? }
        let body = try JSONSerialization.data(withJSONObject: ["address": address as Any])
        let data = try await request("sharing", method: "POST", data: body)
        return try JSONDecoder().decode(Result.self, from: data).url
    }

    func configure(_ draft: DeckLayout) async throws {
        _ = try await request("config", method: "POST",
                              data: JSONEncoder().encode(draft.resolved))
    }

    func title(_ text: String) async throws {
        _ = try await request("monitor-title", method: "POST",
                              data: JSONSerialization.data(withJSONObject: ["title": text]))
    }

    func logo() async throws -> Data { try await request("logo.png") }

    func setLogo(_ image: Data?) async throws {
        guard let image else {
            _ = try await request("logo", method: "DELETE")
            return
        }
        let boundary = UUID().uuidString
        var body = Data("--\(boundary)\r\nContent-Disposition: form-data; name=\"logo\"; filename=\"logo\"\r\nContent-Type: application/octet-stream\r\n\r\n".utf8)
        body.append(image)
        body.append(Data("\r\n--\(boundary)--\r\n".utf8))
        _ = try await request("logo", method: "POST", data: body,
                              type: "multipart/form-data; boundary=\(boundary)")
    }

    func stop() {
        disconnectXL()
        session.invalidateAndCancel()
        try? input.fileHandleForWriting.close()
    }
}

extension Engine {
    @MainActor
    func connectXL() async throws {
        guard let port = base?.port, child.isRunning, deck == nil else {
            throw URLError(.cannotConnectToHost)
        }
        let worker = Process()
        let control = Pipe()
        let feedback = Pipe()
        worker.executableURL = child.executableURL
        worker.currentDirectoryURL = child.currentDirectoryURL
        #if STANDALONE
        worker.arguments = ["xl"]
        worker.environment = child.environment
        #else
        worker.arguments = ["-B", "-s", "-m", "macos.xl"]
        var environment = child.environment ?? [:]
        environment["PATH"] = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
        if let deps = environment["PYTHONPATH"], !deps.isEmpty {
            environment["DYLD_FALLBACK_LIBRARY_PATH"] = deps
        }
        worker.environment = environment
        #endif
        worker.standardInput = control
        worker.standardOutput = feedback
        try worker.run()
        deck = worker
        deckInput = control
        try control.fileHandleForWriting.write(contentsOf: Data("\(port) \(token)\n".utf8))
        let reader = feedback.fileHandleForReading
        let result = await Task.detached { reader.availableData }.value
        guard deck === worker, worker.isRunning, result == Data("READY\n".utf8) else {
            throw URLError(.cannotConnectToHost)
        }
    }

    var xlRunning: Bool { deck?.isRunning == true }

    func disconnectXL() {
        try? deckInput?.fileHandleForWriting.close()
        deckInput = nil
        deck = nil
    }
}
