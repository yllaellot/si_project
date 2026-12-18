from pathlib import Path

import pytest


def test_buttons(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QApplication, QPushButton

    from vault import gui

    app = QApplication.instance() or QApplication([])
    window = gui.build_window()
    window.show()
    app.processEvents()
    source = tmp_path / "input"
    source.write_bytes(b"vault")
    box = tmp_path / "input.vlt"
    result = tmp_path / "result"
    inputs = iter([source, box, box])
    outputs = iter([box, result])
    passwords = iter(["a", "a", "a", "b", "b", "b"])
    messages = []
    monkeypatch.setattr(
        gui.QFileDialog, "getOpenFileName", lambda *_: (str(next(inputs)), "")
    )
    monkeypatch.setattr(
        gui.QFileDialog, "getSaveFileName", lambda *_: (str(next(outputs)), "")
    )
    monkeypatch.setattr(
        gui.QInputDialog, "getText", lambda *_: (next(passwords), True)
    )
    for name in ("information", "warning"):
        monkeypatch.setattr(
            gui.QMessageBox, name, lambda *args: messages.append(args[1])
        )
    buttons = {b.text(): b for b in window.findChildren(QPushButton)}
    for title in ("Зашифровать файл", "Сменить пароль", "Расшифровать"):
        buttons[title].click()
    window.close()
    assert messages == ["Готово"] * 3
    assert result.read_bytes() == source.read_bytes()
