import AppKit
import Foundation

@main
struct PrototypeMain {
    @MainActor
    static func main() {
        do {
            let options = try Options(arguments: Array(CommandLine.arguments.dropFirst()))
            if options.help {
                print("StickyNotesPrototype [--data-directory PATH] [--self-check | --describe-notebook]")
                print("Default data: \(options.directory.path)")
                return
            }
            if options.describeNotebook {
                let notebook = try NotebookFile(directory: options.directory).load()
                let rows: [[String: Any]] = notebook.conversations.map {
                    ["id": $0.id.uuidString, "bytes": AutomaticPayload.bytes($0), "preview": AutomaticPayload.preview($0)]
                }
                let data = try JSONSerialization.data(withJSONObject: rows, options: [.sortedKeys])
                print(String(decoding: data, as: UTF8.self))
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
    var describeNotebook = false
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
            case "--describe-notebook": describeNotebook = true
            case "--help", "-h": help = true
            // Finder launch can provide a process serial number on older macOS versions.
            case let argument where argument.hasPrefix("-psn_"): break
            default: throw SelfCheck.Failure(detail: "Unknown argument: \(arguments[index])")
            }
            index += 1
        }
    }
}
