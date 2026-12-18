from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from vault.files import process


def _password(window: QWidget, prompt: str) -> str:
    value, ok = QInputDialog.getText(
        window, "File Vault", prompt, QLineEdit.EchoMode.Password
    )
    if not ok:
        raise InterruptedError
    if not value:
        raise ValueError("Enter a nonempty password")
    return value


def run(window: QWidget, action: str) -> None:
    if action == "folder":
        path = QFileDialog.getExistingDirectory(window, "Select a folder")
    else:
        path, _ = QFileDialog.getOpenFileName(window, "Select a file")
    if not path:
        return
    source = Path(path)
    target = None
    if action != "passwd":
        if action == "decrypt":
            suggested = path.removesuffix(".vlt")
            if suggested == path:
                suggested += ".out"
        else:
            suggested = path + (".zip.vlt" if action == "folder" else ".vlt")
        output, _ = QFileDialog.getSaveFileName(
            window, "Save to a new file", suggested
        )
        if not output:
            return
        target = Path(output)

    try:
        if action == "folder":
            action = "encrypt"
        old = "" if action == "encrypt" else _password(window, "Password")
        new = ""
        if action != "decrypt":
            new = _password(window, "New password")
            if new != _password(window, "Confirm password"):
                raise ValueError("Passwords do not match")
        process(action, source, target, old or new, new)
    except InterruptedError:
        return
    except (OSError, ValueError, OverflowError) as error:
        QMessageBox.warning(window, "Operation failed", str(error))
        return
    message = f"Created {target}" if target else "Password changed"
    QMessageBox.information(window, "Done", message)


def build_window() -> QWidget:
    window = QWidget()
    window.setWindowTitle("File Vault")
    layout = QVBoxLayout(window)
    layout.setContentsMargins(24, 24, 24, 24)
    layout.setSpacing(12)
    layout.addWidget(QLabel("<h2>File Vault</h2>"))
    for action, title in (
        ("encrypt", "Encrypt file"),
        ("folder", "Encrypt folder"),
        ("decrypt", "Decrypt"),
        ("passwd", "Change password"),
    ):
        button = QPushButton(title)
        button.setMinimumHeight(38)
        button.clicked.connect(lambda checked=False, a=action: run(window, a))
        layout.addWidget(button)
    layout.addWidget(
        QLabel("Originals are kept. Folders decrypt to ZIP files.")
    )
    return window


def main() -> None:
    app = QApplication([])
    window = build_window()
    window.show()
    app.exec()
