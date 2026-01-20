import sys
from importlib.metadata import requires
from typing import Dict, Any
from wsgiref.validate import validator

from PyQt5.QtWidgets import QApplication, QWidget, QComboBox, QLabel, QLineEdit, QTextEdit, \
      QCheckBox, QHBoxLayout, QGridLayout, QToolButton, QVBoxLayout
from PyQt5.QtGui import QRegExpValidator, QDoubleValidator, QPainter, QColor, QPen
from PyQt5.QtCore import QRegExp, pyqtSignal
from PyQt5.QtCore import Qt

import json

from CollapsibleGroupBox import CollapsibleGroupBox


class JsonValueEditor(QWidget):
    # 内容改变信号
    schemaChanged = pyqtSignal()

    # 当前控件的缩进级别
    level = 0
    # 颜色表，用于区别不同的值编辑器
    color_table = [
        # 深蓝灰边框 + 淡天蓝背景
        (QColor("#283746"), QColor("#F0F5F9")),
        # 深紫红边框 + 淡粉背景
        (QColor("#46283C"), QColor("#FCF0F5")),
        # 深松绿边框 + 薄荷绿背景
        (QColor("#1E4632"), QColor("#F0FCF5")),
        # 深棕褐边框 + 淡乳白背景
        (QColor("#503C1E"), QColor("#FDF6EC")),
        # 深海军蓝边框 + 淡薰衣草背景
        (QColor("#323250"), QColor("#EDF0FC")),
        # 深栗色边框 + 淡杏色背景
        (QColor("#5A3228"), QColor("#FEF2EC")),
        # 深青蓝边框 + 淡水蓝背景
        (QColor("#285046"), QColor("#E8F9F6")),
        # 深紫罗兰边框 + 淡紫背景
        (QColor("#3C285A"), QColor("#F5F0FC")),
        # 深橄榄绿边框 + 淡黄绿背景
        (QColor("#464628"), QColor("#FAFBEB")),
        # 深宝蓝边框 + 淡天蓝背景
        (QColor("#1E325A"), QColor("#EBF1FE")),
        # 深酒红边框 + 淡玫瑰背景
        (QColor("#55232D"), QColor("#FDEFF1")),
        # 深翡翠绿边框 + 淡苹果绿背景
        (QColor("#2D5537"), QColor("#ECFAF0")),
        # 深靛蓝边框 + 淡丁香紫背景
        (QColor("#372D55"), QColor("#F2F0FC")),
        # 深赭石边框 + 淡象牙背景
        (QColor("#5F4123"), QColor("#FEF7E6")),
        # 深孔雀绿边框 + 淡薄荷背景
        (QColor("#235F4B"), QColor("#E6FCF4")),
        # 深皇家紫边框 + 淡紫水晶背景
        (QColor("#41235F"), QColor("#F7F0FD")),
        # 深铜色边框 + 淡香槟背景
        (QColor("#644628"), QColor("#FFF6EA")),
        # 深绿松石边框 + 淡海蓝背景
        (QColor("#286450"), QColor("#EAFAF8")),
        # 深紫晶边框 + 淡兰花粉背景
        (QColor("#4B2864"), QColor("#FAF0FE")),
        # 深祖母绿边框 + 淡黄绿背景
        (QColor("#32643C"), QColor("#F2FEF0")),
    ]

    # 格式校验器
    format_validators: Dict[str, QRegExpValidator] = {
        "": None,
        "date": QRegExpValidator(QRegExp("^[0-9]{4}-[0-9]{2}-[0-9]{2}$")),
        "date-time": QRegExpValidator(QRegExp("^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$")),
        "time": QRegExpValidator(QRegExp("^[0-9]{2}:[0-9]{2}:[0-9]{2}$")),
        "email": QRegExpValidator(QRegExp("^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$")),
        "hostname": QRegExpValidator(QRegExp("^[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$")),
        "ipv4": QRegExpValidator(QRegExp("^[0-9]{1,3}\\.[0-9]{1,3}\\.[0-9]{1,3}\\.[0-9]{1,3}$")),
        "ipv6": QRegExpValidator(QRegExp("^[0-9a-fA-F]{1,4}(:[0-9a-fA-F]{1,4}){7}$")),
        "uri": QRegExpValidator(QRegExp("^[a-zA-Z0-9-]+://[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$")),
        "uri-reference": QRegExpValidator(QRegExp("^[a-zA-Z0-9-]+://[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$")),
        "uuid": QRegExpValidator(QRegExp("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"))
    }
    # 格式示例值
    format_example_values: Dict[str, str] = {
        "": "输入字符串...",
        "date": "2022-01-01",
        "date-time": "2022-01-01T12:00:00",
        "time": "12:00:00",
        "email": "example@example.com",
        "hostname": "example.com",
        "ipv4": "192.168.1.1",
        "ipv6": "2001:0db8:85a3:0000:0000:8a2e:0370:7334",
        "uri": "https://www.example.com",
        "uri-reference": "/path/to/resource",
        "uuid": "123e4567-e89b-12d3-a456-426614174000"
    }

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.field_type_cbox = QComboBox(self)
        self.field_name_edit = QLineEdit(self)
        self.field_title_edit = QLineEdit(self)
        self.field_description_edit = QTextEdit(self)
        self.field_format_edit = QComboBox(self)
        self.field_example_value_edit = QLineEdit(self)
        self.field_default_value_edit = QComboBox(self)
        self.field_min_value_edit = QLineEdit(self)
        self.field_max_value_edit = QLineEdit(self)
        self.filed_required_checkbox = QCheckBox(self)

        self.validator_var_name = QRegExpValidator(QRegExp("^[a-zA-Z][a-zA-Z0-9_]+$"))
        self.validator_integer = QRegExpValidator(QRegExp("^[0-9]+$"))
        self.validator_number = QDoubleValidator()
        self.field_name_edit.setValidator(self.validator_var_name)
        self.field_default_value_edit.setEditable(True)

        self.field_description_edit.setLineWrapMode(QTextEdit.WidgetWidth)
        self.field_description_edit.setPlaceholderText("输入描述...")
        self.field_description_edit.setMinimumHeight(20)
        self.field_min_value_edit.setPlaceholderText("输入最小值...")
        self.field_max_value_edit.setPlaceholderText("输入最大值...")


        basic_layout = QHBoxLayout()
        self.field_type_cbox_label = QLabel(self)
        self.field_name_edit_label = QLabel(self)
        self.field_title_edit_label = QLabel(self)
        self.field_type_cbox_label.setText("类型：")
        self.field_name_edit_label.setText("字段名：")
        self.field_title_edit_label.setText("标题：")
        self.filed_required_checkbox.setText("必需")
        self.field_type_cbox.addItems(["object", "array", "string", "integer", "number", "boolean"])
        self.field_format_edit.addItems(self.format_validators.keys())

        basic_layout.addWidget(self.field_type_cbox_label)
        basic_layout.addWidget(self.field_type_cbox)
        basic_layout.addWidget(self.field_name_edit_label)
        basic_layout.addWidget(self.field_name_edit)
        basic_layout.addWidget(self.field_title_edit_label)
        basic_layout.addWidget(self.field_title_edit)
        basic_layout.addWidget(self.filed_required_checkbox)


        self.field_type_cbox.currentTextChanged.connect(self.on_field_type_cbox_current_text_changed)
        self.field_format_edit.currentTextChanged.connect(self.on_field_format_cbox_current_text_changed)
        
        self.field_type_cbox.editTextChanged.connect(self.schemaChanged.emit)
        self.field_format_edit.editTextChanged.connect(self.schemaChanged.emit)

        self.field_name_edit.editingFinished.connect(self.schemaChanged.emit)
        self.field_title_edit.editingFinished.connect(self.schemaChanged.emit)
        self.field_example_value_edit.editingFinished.connect(self.schemaChanged.emit)
        self.field_min_value_edit.editingFinished.connect(self.schemaChanged.emit)
        self.field_max_value_edit.editingFinished.connect(self.schemaChanged.emit)
        self.field_description_edit.textChanged.connect(self.schemaChanged.emit)
        self.filed_required_checkbox.stateChanged.connect(self.schemaChanged.emit)

        self.detail_widget = QWidget(self)
        self.detail_visible_button = QToolButton(self)
        self.detail_visible_button.setText("︽")
        basic_layout.addWidget(self.detail_visible_button)

        self.field_description_edit_label = QLabel(self.detail_widget)
        self.field_format_edit_label = QLabel(self.detail_widget)
        self.field_example_value_edit_label = QLabel(self.detail_widget)
        self.field_default_value_edit_label = QLabel(self.detail_widget)
        self.field_max_value_edit_label = QLabel(self.detail_widget)
        self.field_min_value_edit_label = QLabel(self.detail_widget)
        self.field_description_edit_label.setText("描述")
        self.field_format_edit_label.setText("格式")
        self.field_example_value_edit_label.setText("示例值")
        self.field_default_value_edit_label.setText("默认值")
        self.field_max_value_edit_label.setText("最大值")
        self.field_min_value_edit_label.setText("最小值")

        self.detail_widget_layout = QGridLayout(self.detail_widget)
        self.detail_widget_layout.setAlignment(Qt.AlignLeft|Qt.AlignTop)
        self.detail_widget_layout.addWidget(self.field_description_edit_label, 0, 0)
        self.detail_widget_layout.addWidget(self.field_description_edit, 0, 1)
        self.detail_widget_layout.addWidget(self.field_format_edit_label, 0, 2)
        self.detail_widget_layout.addWidget(self.field_format_edit, 0, 3)
        self.detail_widget_layout.addWidget(self.field_default_value_edit_label, 1, 0)
        self.detail_widget_layout.addWidget(self.field_default_value_edit, 1, 1)
        self.detail_widget_layout.addWidget(self.field_example_value_edit_label, 1, 2)
        self.detail_widget_layout.addWidget(self.field_example_value_edit, 1, 3)
        self.detail_widget_layout.addWidget(self.field_min_value_edit_label, 2, 0)
        self.detail_widget_layout.addWidget(self.field_min_value_edit, 2, 1)
        self.detail_widget_layout.addWidget(self.field_max_value_edit_label, 2, 2)
        self.detail_widget_layout.addWidget(self.field_max_value_edit, 2, 3)

        self.detail_visible_button.clicked.connect(self.on_detail_visible_button_clicked)

        self.array_field_item_widget = CollapsibleGroupBox("数组项结构", self)
        self.array_field_item_editor = None
        self.array_field_item_widget.hide()

        self.child_widget = QWidget(self)
        self.child_widget_layout = QVBoxLayout(self.child_widget)
        self.child_widget.hide()

        self.child_add_button = QToolButton(self)
        self.remove_self_button = QToolButton(self)
        self.child_add_button.setText("+")
        self.remove_self_button.setText("-")
        # basic_layout.addStretch(1)
        basic_layout.addWidget(self.child_add_button)
        basic_layout.addWidget(self.remove_self_button)

        self.child_add_button.clicked.connect(self.on_child_add_button_clicked)
        self.child_add_button.clicked.connect(self.schemaChanged.emit)
        self.remove_self_button.clicked.connect(self.deleteLater)
        self.remove_self_button.clicked.connect(self.schemaChanged.emit)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.addLayout(basic_layout)
        self.main_layout.addWidget(self.detail_widget)
        self.main_layout.addWidget(self.array_field_item_widget)
        self.main_layout.addWidget(self.child_widget)
        self.main_layout.addStretch(1)

        self.detail_widget.hide()

        self.on_field_type_cbox_current_text_changed()

    def set_to_root(self):
        self.remove_self_button.hide()
        self.field_type_cbox.setEnabled(False)
        self.field_name_edit.hide()
        self.field_name_edit_label.hide()

    def paintEvent(self, event):
        # 根据级别，获取边框和背景颜色
        color_index = self.level % len(self.color_table)
        border_color, bg_color = self.color_table[color_index]

        # 设置边框和背景颜色
        painter = QPainter(self)
        pen = QPen(QColor(border_color), 2)
        painter.setPen(pen)
        painter.drawRoundedRect(self.rect(), 5, 5)
        painter.setBrush(bg_color)
        painter.drawRoundedRect(self.rect(), 5, 5)
        super().paintEvent(event)


    def on_field_type_cbox_current_text_changed(self):
        field_type = self.field_type_cbox.currentText()

        visible_format = field_type == "string"
        visible_min_max = field_type in ["integer", "number"]
        visible_default = field_type not in ["object", "array"]
        visible_example = field_type not in ["object", "array", "boolean"]
        visible_child_add = (field_type == "object")

        self.field_format_edit.setVisible(visible_format)
        self.field_format_edit_label.setVisible(visible_format)

        self.field_min_value_edit.setVisible(visible_min_max)
        self.field_min_value_edit_label.setVisible(visible_min_max)
        self.field_max_value_edit.setVisible(visible_min_max)
        self.field_max_value_edit_label.setVisible(visible_min_max)

        self.field_default_value_edit.setVisible(visible_default)
        self.field_default_value_edit_label.setVisible(visible_default)
        self.field_example_value_edit.setVisible(visible_example)
        self.field_example_value_edit_label.setVisible(visible_example)

        self.child_add_button.setVisible(visible_child_add)

        if field_type == "array":
            self.child_widget.hide()
            self.array_field_item_widget.show()
            if self.array_field_item_editor is None:
                self.array_field_item_editor = JsonValueEditor(self.array_field_item_widget)
                self.array_field_item_editor.level = self.level + 1
                self.array_field_item_editor.schemaChanged.connect(self.schemaChanged.emit)
                self.array_field_item_editor.remove_self_button.hide()
                self.array_field_item_widget.addWidget(self.array_field_item_editor)
            return

        self.array_field_item_widget.hide()

        self.child_widget.hide()
        if field_type == "object":
            for child in self.child_widget.children():
                if isinstance(child, JsonValueEditor):
                    self.child_widget.show()
            return

        edit_validator = self.validator_number
        if field_type == "integer":
            edit_validator = self.validator_integer
        elif field_type == "string":
            format_str = self.field_format_edit.currentText();
            edit_validator = self.format_validators.get(format_str)

        if field_type in ["integer", "number", "string"]:
            self.field_min_value_edit.setValidator(edit_validator)
            self.field_max_value_edit.setValidator(edit_validator)
            self.field_default_value_edit.setValidator(edit_validator)
            self.field_example_value_edit.setValidator(edit_validator)
        if field_type == "boolean":
            self.field_default_value_edit.setEditable(False)
            self.field_default_value_edit.addItems(["", "true", "false"])
        else:
            self.field_default_value_edit.setEditable(True)
            self.field_default_value_edit.clear()

    def on_field_format_cbox_current_text_changed(self):
        format_str = self.field_format_edit.currentText();
        edit_validator = self.format_validators.get(format_str)
        self.field_default_value_edit.setValidator(edit_validator)
        self.field_example_value_edit.setValidator(edit_validator)
        edit_placeholder = self.format_example_values.get(format_str)
        self.field_default_value_edit.lineEdit().setPlaceholderText(edit_placeholder)
        self.field_example_value_edit.setPlaceholderText(edit_placeholder)

    def on_detail_visible_button_clicked(self):
        text = self.detail_visible_button.text()
        if text == "︾":
            self.detail_widget.hide()
            self.detail_visible_button.setText("︽")
        if text == "︽":
            self.detail_widget.show()
            self.detail_visible_button.setText("︾")

    def on_child_add_button_clicked(self):
        child = JsonValueEditor(self.child_widget)
        child.level = self.level + 1
        child.field_type_cbox.setCurrentText("string")
        self.child_widget.layout().addWidget(child)
        child.schemaChanged.connect(self.schemaChanged.emit)
        self.child_widget.show()

    def get_json_schema(self) -> Dict[str, Any]:
        field_type = self.field_type_cbox.currentText()
        description = self.field_description_edit.toPlainText()

        schema: Dict[str, Any] = {
            "type": field_type,
            "description": description,
        }

        title = self.field_title_edit.text()
        if len(title) > 0:
            schema["title"] = title

        if field_type == "object":
            properties = {}
            required = []
            for prop_editor in self.child_widget.children():
                if isinstance(prop_editor, JsonValueEditor):
                    prop_name = prop_editor.field_name_edit.text()
                    if len(prop_name) == 0:
                        continue
                    properties[prop_name] = prop_editor.get_json_schema()
                    if prop_editor.filed_required_checkbox.isChecked():
                        required.append(prop_name)
            schema["properties"] = properties
            schema["required"] = required
        elif field_type == "array":
            items_schema = self.array_field_item_editor.get_json_schema()
            schema["items"] = items_schema
        else:
            default_value_str = self.field_default_value_edit.lineEdit().text() if self.field_default_value_edit.isEditable() \
                else self.field_default_value_edit.currentText()
            example_value_str = self.field_example_value_edit.text() if self.field_example_value_edit.isEnabled() else ""
            min_value_str = self.field_min_value_edit.text() if self.field_min_value_edit.isEnabled() else ""
            max_value_str = self.field_max_value_edit.text() if self.field_max_value_edit.isEnabled() else ""
            format_value_str = self.field_format_edit.currentText()

            if len(default_value_str) > 0:
                default_value = default_value_str if field_type in ["string", "boolean"] else (
                    int(default_value_str) if field_type == "integer" else float(default_value_str))
                if field_type == "boolean":
                    default_value = True if default_value_str == "true" else False
                schema["default"] = default_value
            if len(example_value_str) > 0 and field_type != "boolean":
                example_value = example_value_str if field_type == "string" else (
                    int(example_value_str) if field_type == "integer" else float(example_value_str))
                schema["example"] = example_value

            if field_type == "integer" or field_type == "number":
                if len(min_value_str) > 0:
                    min_value = int(min_value_str) if field_type == "integer" else float(min_value_str)
                    schema["minimum"] = min_value
                if len(max_value_str) > 0:
                    max_value = int(max_value_str) if field_type == "integer" else float(max_value_str)
                    schema["maximum"] = max_value
            if len(format_value_str) > 0:
                schema["format"] = format_value_str

        return schema

    def get_json_schema_str(self, ensure_ascii=True, check_circular=True,
                            allow_nan=True, cls=None, indent=None, separators=None, sort_keys=False) -> str:
        return json.dumps(self.get_json_schema(), ensure_ascii=ensure_ascii, check_circular=check_circular,
                          allow_nan=allow_nan, cls=cls, indent=indent, separators=separators, sort_keys=sort_keys)

    def set_json_schema(self, schema: Dict[str, Any]) -> None:
        """从JSON Schema设置编辑器状态
        
        Args:
            schema: 包含JSON Schema定义的字典
        """
        if not isinstance(schema, dict):
            return
        
        # 设置基本属性
        field_type = schema.get("type", "string")
        # print("field_type = ", field_type)
        if isinstance(field_type, list):
            field_type = field_type[0]
        self.field_type_cbox.setCurrentText(field_type)
        
        self.field_description_edit.setPlainText(schema.get("description", ""))
        
        # 根据类型设置特定属性
        if field_type == "object":
            # 清除现有子项
            for child in self.child_widget.children():
                if isinstance(child, JsonValueEditor):
                    child.deleteLater()
            
            # 设置属性
            properties = schema.get("properties", {})
            required = schema.get("required", [])
            definitions = schema.get("definitions", {})
            
            for prop_name, prop_schema in properties.items():
                # print("prop_name = ", prop_name)
                child = JsonValueEditor(self.child_widget)
                child.level = self.level + 1
                child.field_name_edit.setText(prop_name)
                child.filed_required_checkbox.setChecked(prop_name in required)
                if "$ref" in prop_schema:
                    ref = prop_schema["$ref"]
                    if ref.startswith("#/definitions/"):
                        ref_name = ref[len("#/definitions/"):]
                        if ref_name in definitions:
                            prop_schema = definitions[ref_name]
                child.set_json_schema(prop_schema)
                child.schemaChanged.connect(self.schemaChanged)
                self.child_widget.layout().addWidget(child)
            
            if properties:
                self.child_widget.show()
                
        elif field_type == "array":
            # 设置数组项结构
            items_schema = schema.get("items", {})
            if self.array_field_item_editor is None:
                self.array_field_item_editor = JsonValueEditor(self.array_field_item_widget)
                self.array_field_item_editor.remove_self_button.hide()
                self.array_field_item_widget.addWidget(self.array_field_item_editor)
            
            self.array_field_item_editor.set_json_schema(items_schema)
            
        else:
            # 设置基本类型的属性
            if "default" in schema:
                default_value = schema["default"]
                if field_type == "boolean":
                    self.field_default_value_edit.setCurrentText("true" if default_value else "false")
                else:
                    self.field_default_value_edit.setEditable(True)
                    self.field_default_value_edit.lineEdit().setText(str(default_value))
            
            if "example" in schema and field_type != "boolean":
                self.field_example_value_edit.setText(str(schema["example"]))
            
            if field_type in ["integer", "number"]:
                if "minimum" in schema:
                    self.field_min_value_edit.setText(str(schema["minimum"]))
                if "maximum" in schema:
                    self.field_max_value_edit.setText(str(schema["maximum"]))
            if "format" in schema:
                self.field_format_edit.setText(schema["format"])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    editor = JsonValueEditor()
    editor.set_to_root()
    editor.show()
    sys.exit(app.exec_())
