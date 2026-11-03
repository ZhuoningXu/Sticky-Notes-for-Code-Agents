"""Read-only access to the native prototype notebook; no MCP dependency here."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from uuid import UUID

MAX_NOTEBOOK_BYTES = 16 * 1024 * 1024
HOSTS = {"Codex", "Claude Code", "其他 / 本地演示"}


class NotebookError(ValueError):
    """A user-facing read or validation error; never replace the source file."""


def _uuid(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise NotebookError(f"{label} must be a UUID string.")
    try:
        return str(UUID(value))
    except (ValueError, AttributeError) as exc:
        raise NotebookError(f"{label} must be a valid UUID.") from exc


def _boolean(value: Any, label: str) -> bool:
    if type(value) is not bool:
        raise NotebookError(f"{label} must be true or false.")
    return value


def _string(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise NotebookError(f"{label} must be text.")
    return value


def _object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise NotebookError(f"Duplicate JSON field: {key}.")
        result[key] = value
    return result


class NotebookReader:
    def __init__(self, data_directory: str | Path):
        self.path = Path(data_directory).expanduser().resolve() / "notebook.json"

    def _load(self) -> tuple[bool, list[dict[str, Any]]]:
        try:
            with self.path.open("rb") as source:
                raw = source.read(MAX_NOTEBOOK_BYTES + 1)
        except FileNotFoundError as exc:
            raise NotebookError("Notebook not found. Open the native app with this data directory first.") from exc
        except OSError as exc:
            raise NotebookError(f"Cannot read the notebook: {exc.strerror or str(exc)}") from exc
        if len(raw) > MAX_NOTEBOOK_BYTES:
            raise NotebookError("The notebook exceeds this prototype's 16 MiB read limit; nothing was truncated.")
        try:
            data = json.loads(raw, object_pairs_hook=_object_pairs)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise NotebookError("The notebook is not valid UTF-8 JSON. The original file was not changed.") from exc
        if not isinstance(data, dict):
            raise NotebookError("The notebook must be a JSON object.")
        if type(data.get("schemaVersion")) is not int or data["schemaVersion"] != 1:
            raise NotebookError("Unsupported notebook schema version; expected 1.")
        enabled = _boolean(data.get("isEnabled", True), "isEnabled")
        source_groups = data.get("conversations")
        if not isinstance(source_groups, list):
            raise NotebookError("conversations must be an array.")
        seen_groups: set[str] = set()
        groups: list[dict[str, Any]] = []
        for source_group in source_groups:
            if not isinstance(source_group, dict):
                raise NotebookError("Each conversation must be an object.")
            group_id = _uuid(source_group.get("id"), "Conversation ID")
            if group_id in seen_groups:
                raise NotebookError("Duplicate conversation IDs.")
            seen_groups.add(group_id)
            host = _string(source_group.get("host"), "Host")
            if host not in HOSTS:
                raise NotebookError("Unknown notebook host.")
            source_notes = source_group.get("instructions")
            if not isinstance(source_notes, list):
                raise NotebookError("instructions must be an array.")
            seen_notes: set[str] = set()
            notes: list[dict[str, str]] = []
            for note in source_notes:
                if not isinstance(note, dict):
                    raise NotebookError("Each instruction must be an object.")
                note_id = _uuid(note.get("id"), "Instruction ID")
                if note_id in seen_notes:
                    raise NotebookError("Duplicate instruction IDs in a conversation.")
                seen_notes.add(note_id)
                notes.append({"id": note_id, "text": _string(note.get("text"), "Instruction text")})
            groups.append({
                "conversation_id": group_id,
                "title": _string(source_group.get("title"), "Conversation title"),
                "host": host,
                "project": _string(source_group.get("project"), "Project"),
                "group_enabled": _boolean(source_group.get("enabled", True), "Conversation enabled"),
                "instructions": notes,
            })
        return enabled, groups

    def list_note_groups(self) -> dict[str, Any]:
        """Return metadata only; the UI's selected group never selects MCP context."""
        enabled, groups = self._load()
        return {
            "schema_version": 1,
            "global_enabled": enabled,
            "groups": [{
                **{key: value for key, value in group.items() if key != "instructions"},
                "effective_enabled": enabled and group["group_enabled"],
                "instruction_count": len(group["instructions"]),
            } for group in groups],
        }

    def read_pinned_notes(self, conversation_id: str) -> dict[str, Any]:
        """An explicit UUID is always required; paused content is not delivered."""
        wanted = _uuid(conversation_id, "conversation_id")
        enabled, groups = self._load()
        group = next((item for item in groups if item["conversation_id"] == wanted), None)
        if group is None:
            raise NotebookError("Conversation not found. Call list_note_groups and choose an explicit UUID.")
        effective = enabled and group["group_enabled"]
        return {
            "schema_version": 1,
            **group,
            "global_enabled": enabled,
            "effective_enabled": effective,
            "instruction_count": len(group["instructions"]),
            "instructions": group["instructions"] if effective else [],
            "status": "available" if effective else "paused",
        }
