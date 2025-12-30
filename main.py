import sys
from PyQt5.QtWidgets import QApplication

from JsonSchemaEditor import JsonSchemaEditor

if __name__ == '__main__':
    try:
        app = QApplication(sys.argv)

        editor = JsonSchemaEditor()
        editor.show()
        sys.exit(app.exec_())
    except Exception as e:
        print(e)
