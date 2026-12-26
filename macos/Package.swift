// swift-tools-version: 5.9
import PackageDescription

let package = Package(name: "EVSCue", platforms: [.macOS(.v14)],
                      targets: [.executableTarget(name: "EVSCue"),
                                .testTarget(name: "EVSCueTests", dependencies: ["EVSCue"])])
