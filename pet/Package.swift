// swift-tools-version:5.9
import PackageDescription
let package = Package(
    name: "SajuPet",
    platforms: [.macOS(.v13)],
    targets: [
        .executableTarget(name: "SajuPet", path: "Sources/SajuPet",
                          linkerSettings: [.linkedFramework("AppKit")])
    ]
)
