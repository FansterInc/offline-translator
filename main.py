# import argos translate lib (i so happy it finaly works!!!11)
try:
    import argostranslate
    import argostranslate.package
    import argostranslate.translate
except ImportError:
    raise RuntimeError("pls install argostranslate")

import sys
import os
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QLineEdit,
    QComboBox,
    QMessageBox
)

class AITranslator(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("GUI Translator")
        self.setGeometry(100, 100, 612, 912)

        # central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        self.language1_select = QComboBox()
        self.language1_select.addItems(['en', 'ru', 'ja'])
        self.language1_select.setFixedWidth(600)
        layout.addWidget(self.language1_select, alignment=Qt.AlignmentFlag.AlignCenter)

        self.to_label = QLabel('to')
        self.to_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.to_label)

        self.language2_select = QComboBox()
        self.language2_select.addItems(['ru', 'en', 'ja'])
        self.language2_select.setFixedWidth(600)
        layout.addWidget(self.language2_select, alignment=Qt.AlignmentFlag.AlignCenter)

        download_btn = QPushButton("download package")
        download_btn.setFixedSize(612, 25)
        layout.addWidget(download_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # space for label
        layout.addStretch()

        # output_label label (top)
        self.output_label = QLabel('if u see this u maybe need wait or it maybe bug')
        self.output_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.output_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.output_label)

        # space for bottom widgets
        layout.addStretch()

        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("enter text to translate")
        self.input_box.setFixedWidth(600)
        layout.addWidget(self.input_box, alignment=Qt.AlignmentFlag.AlignCenter)

        # translate button (bottom)
        translate_btn = QPushButton("Translate")
        translate_btn.setFixedSize(612, 25)
        layout.addWidget(translate_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        translate_btn.clicked.connect(self.on_translate)
        download_btn.clicked.connect(self.download_and_set_up_translation)

        self.download_and_set_up_translation()

    def download_and_set_up_translation(self):
        """Download and setup package"""
        try:
            from_lang, to_lang = self.language1_select.currentText(), self.language2_select.currentText()

            # update index & install package if needed
            argostranslate.package.update_package_index()
            available = argostranslate.package.get_available_packages()
            package = next(
                (p for p in available if p.from_code == from_lang and p.to_code == to_lang),
                None
            )
            if package is None:
                self.output_label.setText(f"package {from_lang} → {to_lang} idk how to find.")
                return

            # download and install package
            package_path = package.download()
            argostranslate.package.install_from_path(package_path)

            #reload installed languages after installing a new package
            argostranslate.translate.load_installed_languages()

            self.output_label.setText(f"package {from_lang} → {to_lang} installed successfully.")
        except Exception as e:
            self.output_label.setText(f"oh no an exception error: {e}")

    def on_translate(self):
        """handle translate_btn"""
        try:
            from_lang, to_lang = self.language1_select.currentText(), self.language2_select.currentText()
        except Exception:
            self.output_label.setText("no correct lang format.")
            return

        text = self.input_box.text().strip()
        if not text:
            self.output_label.setText("write something to translate.")
            return

        if from_lang == to_lang:
            self.output_label.setText("u stupid?")
            return

        try:
            # get available languages after reload (ensure model is loaded)
            installed_languages = argostranslate.translate.load_installed_languages()
            from_lang_obj = next((lang for lang in installed_languages if lang.code == from_lang), None)
            to_lang_obj = next((lang for lang in installed_languages if lang.code == to_lang), None)

            if not from_lang_obj or not to_lang_obj:
                self.output_label.setText("required translation models not found. download again.")
                return

            # Get translation object from 'from_lang' to 'to_lang'
            translation = from_lang_obj.get_translation(to_lang_obj)
            if not translation:
                self.output_label.setText(f"no translation found from {from_lang} to {to_lang}")
                return

            translated_text = translation.translate(text)
            self.output_label.setText(translated_text)

        except Exception as e:
            self.output_label.setText(f"translate error: {e}")


# main run
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AITranslator()

    icon_file = os.path.expanduser("app_icon.ico")
    if not os.path.exists(icon_file):
        # icon_file = window.resource_path("app_icon.ico")
        pass

    if os.path.exists(icon_file):
        app.setWindowIcon(QIcon(icon_file))

    window.show()
    sys.exit(app.exec())