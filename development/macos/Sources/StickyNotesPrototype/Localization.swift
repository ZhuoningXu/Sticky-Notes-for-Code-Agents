import Foundation

@MainActor
extension NotebookStore {
    func displayName(for host: Host) -> String {
        switch host {
        case .codex: return tr("Codex", "Codex")
        case .claudeCode: return tr("Claude Code", "Claude Code")
        case .other: return tr("Other / local demo", "其他 / 本地演示")
        }
    }

    func displayName(for style: PaperStyle) -> String {
        switch style {
        case .yellow: return tr("Soft yellow", "淡黄色")
        case .neutral: return tr("System appearance", "跟随系统")
        }
    }

    func displayName(for language: AppLanguage) -> String {
        switch language {
        case .english: return tr("English", "英语")
        case .chinese: return tr("简体中文", "简体中文")
        }
    }

    func displayName(for mode: DeliveryMode) -> String {
        switch mode {
        case .manual: return tr("Manual insert", "手动插入")
        case .automatic: return tr("Automatic (Codex hooks)", "自动（Codex hooks）")
        }
    }

}
