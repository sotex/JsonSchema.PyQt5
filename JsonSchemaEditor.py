import sys
from textwrap import indent

from JsonValueEditor import JsonValueEditor

from PyQt5.QtWidgets import QApplication, QMainWindow, QTreeWidgetItem, \
    QHBoxLayout, QVBoxLayout, QWidget, QGroupBox, QFileDialog, QMessageBox, \
        QTextEdit, QTabWidget, QToolButton, QToolBar, QSplitter, QScrollArea, QRadioButton
from PyQt5.QtCore import pyqtSignal

import json


class JsonSchemaEditor(QMainWindow):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("JsonSchema编辑器")
        self.setGeometry(100, 100, 800, 600)

        # 添加编辑器
        self.editor = JsonValueEditor()
        self.editor.set_to_root()
        self.editor.schemaChanged.connect(self.on_schema_changed)
        
        # 添加滚动区域
        self.editor_area = QScrollArea()
        self.editor_area.setWidgetResizable(True)
        self.editor_area.setWidget(self.editor)
        # 添加预览
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        # 添加分割器
        self.splitter = QSplitter()
        self.splitter.addWidget(self.editor_area)
        self.splitter.addWidget(self.preview)

        self.setCentralWidget(self.splitter)
        
        # 添加工具栏
        self.toolbar = QToolBar()
        self.toolbar.addAction("加载", self.on_load)
        self.toolbar.addAction("保存", self.on_save)
        self.addToolBar(self.toolbar)

    def on_schema_changed(self):
        schema = self.editor.get_json_schema()
        self.preview.setPlainText(json.dumps(schema, indent=2, ensure_ascii=False))

    def on_save(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "保存", "", "Json Files (*.json)")
        if file_path:
            schema = self.editor.get_json_schema()
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(schema, f, indent=4, ensure_ascii=False)

    def on_load(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "加载", "", "Json Files (*.json)")
        if not file_path:
            return
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                schema = json.load(f)
                self.editor.set_json_schema(schema)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载文件失败：{e}")

    def get_json_schema(self):
        schema = self.editor.get_json_schema()
        return schema

    def set_json_schema(self, schema):
        self.editor.set_json_schema(schema)


if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)
        editor = JsonSchemaEditor()
        editor.show()
        sys.exit(app.exec_())
    except Exception as e:
        print(e)
