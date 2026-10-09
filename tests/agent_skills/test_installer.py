import json
import os
from pathlib import Path
from unittest.mock import patch

import pytest

from codex_bot.agent_skills.cli import main
from codex_bot.agent_skills.fs_transaction import FSError
from codex_bot.agent_skills.manifest_rules import ManifestError, parse_manifest
from codex_bot.agent_skills.orchestrator import OrchestratorError, check_status, perform_delete, perform_install

pytestmark = pytest.mark.unit
PAYLOAD = {"SKILL.md": b"# Library skill\n", "references/use.md": b"# Use\n"}


def _owned_dir(project: Path) -> Path:
    return project / ".agents" / "skills" / "codex-bot"


def test_lifecycle_preserves_project_instructions_and_unowned_files(tmp_path: Path) -> None:
    agents = tmp_path / "AGENTS.md"
    agents.write_bytes(b"# Project rules\n")
    with patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD):
        assert check_status(tmp_path)[0] is False
        perform_install(tmp_path)
        assert check_status(tmp_path)[0] is True
        assert agents.read_bytes().startswith(b"# Project rules\n")
        assert (_owned_dir(tmp_path) / "references" / "use.md").read_bytes() == PAYLOAD["references/use.md"]
        (_owned_dir(tmp_path) / "local.md").write_text("keep")
        new_payload = {"SKILL.md": b"# Updated\n"}
        with patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=new_payload):
            assert check_status(tmp_path)[0] is False
            perform_install(tmp_path, update=True)
            assert check_status(tmp_path)[0] is True
        assert not (_owned_dir(tmp_path) / "references" / "use.md").exists()
        perform_delete(tmp_path)
    assert agents.read_bytes() == b"# Project rules\n"
    assert (_owned_dir(tmp_path) / "local.md").read_text() == "keep"


def test_update_refuses_unowned_payload_collision(tmp_path: Path) -> None:
    with patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD):
        perform_install(tmp_path)
    local = _owned_dir(tmp_path) / "local.md"
    local.write_text("custom guidance")
    expanded_payload = {**PAYLOAD, "local.md": b"package guidance"}
    with (
        patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=expanded_payload),
        pytest.raises(OrchestratorError, match="colliding with existing unowned file"),
    ):
        perform_install(tmp_path, update=True)
    assert local.read_text() == "custom guidance"


def test_update_and_delete_reject_local_edits(tmp_path: Path) -> None:
    with patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD):
        perform_install(tmp_path)
        (_owned_dir(tmp_path) / "SKILL.md").write_text("custom rule")
        assert check_status(tmp_path)[0] is False
        with pytest.raises(OrchestratorError, match="locally|changed"):
            perform_install(tmp_path, update=True)
        with pytest.raises(OrchestratorError, match="locally|changed"):
            perform_delete(tmp_path)
        assert (_owned_dir(tmp_path) / "SKILL.md").read_text() == "custom rule"


def test_unowned_destination_and_invalid_marker_are_preserved(tmp_path: Path) -> None:
    (_owned_dir(tmp_path)).mkdir(parents=True)
    with (
        patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD),
        pytest.raises(OrchestratorError, match="without ownership manifest"),
    ):
        perform_install(tmp_path)
    assert not (tmp_path / "AGENTS.md").exists()

    (_owned_dir(tmp_path)).rmdir()
    (tmp_path / "AGENTS.md").write_text("<!-- codex-bot:skill:start -->\nmodified\n")
    with (
        patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD),
        pytest.raises(OrchestratorError, match="Corrupt AGENTS.md"),
    ):
        perform_install(tmp_path)


def test_package_payload_contains_skill_and_references() -> None:
    from codex_bot.agent_skills.orchestrator import get_payload_files

    payload = get_payload_files()
    assert "SKILL.md" in payload
    assert "references/features.md" in payload
    assert b"name: codex-bot" in payload["SKILL.md"]


def test_manifest_rejects_traversal_without_touching_project(tmp_path: Path) -> None:
    with patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD):
        perform_install(tmp_path)
    manifest_path = _owned_dir(tmp_path) / ".manifest.json"
    data = json.loads(manifest_path.read_text())
    data["files"]["../outside.md"] = "0" * 64
    manifest_path.write_text(json.dumps(data))
    with pytest.raises(ManifestError, match="Invalid relative path|Invalid path segment"):
        parse_manifest(manifest_path.read_bytes())
    with pytest.raises(OrchestratorError, match="Corrupt ownership manifest"):
        perform_delete(tmp_path)
    assert (_owned_dir(tmp_path) / "SKILL.md").read_bytes() == PAYLOAD["SKILL.md"]


def test_update_partial_write_failure_rolls_back(tmp_path: Path) -> None:
    agents = tmp_path / "AGENTS.md"
    agents.write_bytes(b"# Existing instructions\n")
    with patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD):
        perform_install(tmp_path)
    owned = _owned_dir(tmp_path)
    before = {name: (owned / name).read_bytes() for name in ("SKILL.md", "references/use.md", ".manifest.json")}
    agents_before = agents.read_bytes()
    original_replace = os.replace
    calls = 0

    def fail_second_replace(source: object, destination: object) -> None:
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("injected write failure")
        original_replace(source, destination)

    changed_payload = {"SKILL.md": b"# Changed\n", "references/use.md": b"# Changed use\n"}
    with (
        patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=changed_payload),
        patch("codex_bot.agent_skills.fs_transaction.os.replace", side_effect=fail_second_replace),
        pytest.raises(FSError, match="rolled back"),
    ):
        perform_install(tmp_path, update=True)
    assert calls == 2
    assert agents.read_bytes() == agents_before
    assert {name: (owned / name).read_bytes() for name in before} == before


def test_cli_status_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as absent:
        main(["status", "--project", str(tmp_path)])
    assert absent.value.code == 1
    assert "Not installed" in capsys.readouterr().out
    with patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD):
        main(["install", "--project", str(tmp_path)])
        main(["status", "--project", str(tmp_path)])
    assert "Installed and up to date" in capsys.readouterr().out


def test_symlinked_destination_is_rejected(tmp_path: Path) -> None:
    destination = _owned_dir(tmp_path)
    destination.parent.mkdir(parents=True)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    try:
        os.symlink(elsewhere, destination, target_is_directory=True)
    except OSError as exc:
        pytest.skip(f"Symlink creation unavailable: {exc}")
    with (
        patch("codex_bot.agent_skills.orchestrator.get_payload_files", return_value=PAYLOAD),
        pytest.raises(FSError, match="Symlink or reparse point"),
    ):
        perform_install(tmp_path)
    assert list(elsewhere.iterdir()) == []
