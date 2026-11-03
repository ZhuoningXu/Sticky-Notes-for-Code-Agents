import AppKit
import Foundation

@main
struct PrototypeMain {
    @MainActor
    static func main() {
        do {
            let options = try Options(arguments: Array(CommandLine.arguments.dropFirst()))
            if options.help {
                print("StickyNotesPrototype [--data-directory PATH] [--self-check]")
                print("Default data: \(options.directory.path)")
                return
            }
            if options.selfCheck {
                try SelfCheck.run(in: options.directory)
                return
            }
            let app = NSApplication.shared
            app.setActivationPolicy(.regular)
            let controller = AppController(directory: options.directory)
            app.delegate = controller
            app.run()
            withExtendedLifetime(controller) { }
        } catch {
            fputs("Sticky Notes: \(error.localizedDescription)\n", stderr)
            exit(1)
        }
    }
}

private struct Options {
    var directory: URL
    var selfCheck = false
    var help = false

    init(arguments: [String]) throws {
        let packageRoot = URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
        directory = packageRoot.deletingLastPathComponent().appendingPathComponent(".data/native-ui-prototype")
        var index = 0
        while index < arguments.count {
            switch arguments[index] {
            case "--data-directory":
                index += 1
                guard index < arguments.count, !arguments[index].hasPrefix("--") else {
                    throw SelfCheck.Failure(detail: "--data-directory requires a path")
                }
                directory = URL(fileURLWithPath: arguments[index], isDirectory: true).standardizedFileURL
            case "--self-check": selfCheck = true
            case "--help", "-h": help = true
            // Finder launch can provide a process serial number on older macOS versions.
            case let argument where argument.hasPrefix("-psn_"): break
            default: throw SelfCheck.Failure(detail: "Unknown argument: \(arguments[index])")
            }
            index += 1
        }
    }
}
