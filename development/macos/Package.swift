// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "StickyNotesPrototype",
    platforms: [.macOS(.v13)],
    products: [.executable(name: "StickyNotesPrototype", targets: ["StickyNotesPrototype"])],
    targets: [.executableTarget(name: "StickyNotesPrototype")]
)
