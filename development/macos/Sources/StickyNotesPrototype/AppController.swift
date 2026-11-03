import AppKit
import Combine
import SwiftUI

final class NotePanel: NSPanel {
    override var canBecomeKey: Bool { true }
    override var canBecomeMain: Bool { true }
}

@MainActor
final class AppController: NSObject, NSApplicationDelegate, NSWindowDelegate {
    private let store: NotebookStore
    private var panel: NotePanel!
    private var managementWindow: NSWindow?
    private var statusItem: NSStatusItem?
    private var observation: AnyCancellable?
    private var workspaceObservation: NSObjectProtocol?
    private var menuLanguage: AppLanguage?

    init(directory: URL) { store = NotebookStore(directory: directory); super.init() }

    func applicationDidFinishLaunching(_ notification: Notification) {
        installMenus()
        observeActiveApplications()
        panel = NotePanel(contentRect: NSRect(x: 0, y: 0, width: 385, height: 500),
                          styleMask: [.titled, .closable, .resizable, .fullSizeContentView],
                          backing: .buffered, defer: false)
        panel.title = store.tr("Sticky Notes · Local prototype", "Sticky Notes · 本地原型")
        panel.titleVisibility = .hidden
        panel.titlebarAppearsTransparent = true
        panel.isMovableByWindowBackground = true
        panel.hidesOnDeactivate = false
        panel.isReleasedWhenClosed = false
        panel.minSize = NSSize(width: 345, height: 320)
        panel.delegate = self
        panel.contentView = NSHostingView(rootView: StickyNoteView(store: store, showSettings: { [weak self] in
            self?.showSettings()
        }))
        panel.center()
        panel.level = store.notebook.alwaysOnTop ? .floating : .normal
        // Initial display does not activate another app or interrupt typing elsewhere.
        panel.orderFront(nil)
        // Receive after @Published's willSet so tr() reads the new language.
        observation = store.$notebook.receive(on: RunLoop.main).sink { [weak self] notebook in
            guard let self else { return }
            self.panel?.level = notebook.alwaysOnTop ? .floating : .normal
            self.managementWindow?.level = notebook.alwaysOnTop ? .floating : .normal
            if self.menuLanguage != notebook.language {
                self.installMenus()
                self.panel?.title = self.store.tr("Sticky Notes · Local prototype", "Sticky Notes · 本地原型")
                self.managementWindow?.title = self.store.tr("Sticky Notes · Settings", "Sticky Notes · 管理与设置")
            }
        }
    }

    private func observeActiveApplications() {
        if let application = NSWorkspace.shared.frontmostApplication {
            store.observeApplication(application)
        }
        workspaceObservation = NSWorkspace.shared.notificationCenter.addObserver(
            forName: NSWorkspace.didActivateApplicationNotification, object: nil, queue: .main
        ) { [weak self] notification in
            guard let application = notification.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication else { return }
            Task { @MainActor [weak self] in self?.store.observeApplication(application) }
        }
    }

    private func installMenus() {
        menuLanguage = store.notebook.language
        let main = NSMenu()
        let appMenu = NSMenu()
        let appRoot = NSMenuItem(); appRoot.submenu = appMenu; main.addItem(appRoot)
        appMenu.addItem(item(store.tr("Show note", "显示便签"), action: #selector(showNote), key: "1"))
        appMenu.addItem(item(store.tr("Settings…", "管理与设置…"), action: #selector(showSettings), key: ","))
        appMenu.addItem(.separator())
        appMenu.addItem(NSMenuItem(title: store.tr("Quit Sticky Notes", "退出 Sticky Notes"),
                                  action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q"))
        let editTitle = store.tr("Edit", "编辑")
        let editMenu = NSMenu(title: editTitle)
        let editRoot = NSMenuItem(title: editTitle, action: nil, keyEquivalent: ""); editRoot.submenu = editMenu
        for (title, selector, key) in [
            (store.tr("Undo", "撤销"), Selector(("undo:")), "z"),
            (store.tr("Cut", "剪切"), #selector(NSText.cut(_:)), "x"),
            (store.tr("Copy", "复制"), #selector(NSText.copy(_:)), "c"),
            (store.tr("Paste", "粘贴"), #selector(NSText.paste(_:)), "v"),
            (store.tr("Select All", "全选"), #selector(NSText.selectAll(_:)), "a")
        ] { editMenu.addItem(NSMenuItem(title: title, action: selector, keyEquivalent: key)) }
        main.addItem(editRoot)
        NSApplication.shared.mainMenu = main
        if statusItem == nil {
            statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.squareLength)
        }
        statusItem?.button?.image = NSImage(systemSymbolName: "note.text",
                                           accessibilityDescription: store.tr("Sticky Notes", "便签"))
        let menu = NSMenu()
        menu.addItem(item(store.tr("Show note", "显示便签"), action: #selector(showNote)))
        menu.addItem(item(store.tr("Settings…", "管理与设置…"), action: #selector(showSettings)))
        menu.addItem(.separator())
        menu.addItem(NSMenuItem(title: store.tr("Quit", "退出"), action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q"))
        statusItem?.menu = menu
    }

    private func item(_ title: String, action: Selector, key: String = "") -> NSMenuItem {
        let item = NSMenuItem(title: title, action: action, keyEquivalent: key)
        item.target = self
        return item
    }

    @objc private func showNote() {
        panel.makeKeyAndOrderFront(nil)
        NSApplication.shared.activate(ignoringOtherApps: true)
    }

    @objc private func showSettings() {
        if managementWindow == nil {
            let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 620, height: 560),
                                  styleMask: [.titled, .closable, .resizable, .miniaturizable],
                                  backing: .buffered, defer: false)
            window.title = store.tr("Sticky Notes · Settings", "Sticky Notes · 管理与设置")
            window.contentView = NSHostingView(rootView: ManagementView(store: store))
            window.minSize = NSSize(width: 600, height: 500)
            window.isReleasedWhenClosed = false
            window.center()
            managementWindow = window
        }
        managementWindow?.level = panel.level
        managementWindow?.makeKeyAndOrderFront(nil)
        NSApplication.shared.activate(ignoringOtherApps: true)
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { false }
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        showNote(); return true
    }

    func applicationWillTerminate(_ notification: Notification) {
        store.stopBridge()
        if let workspaceObservation { NSWorkspace.shared.notificationCenter.removeObserver(workspaceObservation) }
    }
}
