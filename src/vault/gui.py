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
        window, "Файловый сейф", prompt, QLineEdit.EchoMode.Password
    )
    if not ok:
        raise InterruptedError
    if not value:
        raise ValueError("Введите непустой пароль")
    return value


def run(window: QWidget, action: str) -> None:
    if action == "folder":
        path = QFileDialog.getExistingDirectory(window, "Выберите папку")
    else:
        path, _ = QFileDialog.getOpenFileName(window, "Выберите файл")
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
            window, "Сохранить в новый файл", suggested
        )
        if not output:
            return
        target = Path(output)

    try:
        if action == "folder":
            action = "encrypt"
        old = "" if action == "encrypt" else _password(window, "Пароль")
        new = ""
        if action != "decrypt":
            new = _password(window, "Новый пароль")
            if new != _password(window, "Повторите пароль"):
                raise ValueError("Пароли не совпадают")
        process(action, source, target, old or new, new)
    except InterruptedError:
        return
    except (OSError, ValueError, OverflowError) as error:
        QMessageBox.warning(window, "Операция не выполнена", str(error))
        return
    message = f"Создан файл {target}" if target else "Пароль изменён"
    QMessageBox.information(window, "Готово", message)


def build_window() -> QWidget:
    window = QWidget()
    window.setWindowTitle("Файловый сейф")
    layout = QVBoxLayout(window)
    layout.setContentsMargins(24, 24, 24, 24)
    layout.setSpacing(12)
    layout.addWidget(QLabel("<h2>Файловый сейф</h2>"))
    for action, title in (
        ("encrypt", "Зашифровать файл"),
        ("folder", "Зашифровать папку"),
        ("decrypt", "Расшифровать"),
        ("passwd", "Сменить пароль"),
    ):
        button = QPushButton(title)
        button.setMinimumHeight(38)
        button.clicked.connect(lambda checked=False, a=action: run(window, a))
        layout.addWidget(button)
    layout.addWidget(QLabel("Исходники сохраняются. Папки вернутся как ZIP."))
    return window


def main() -> None:
    app = QApplication([])
    window = build_window()
    window.show()
    app.exec()
