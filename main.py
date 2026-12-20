import sys
import sqlite3
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QTableWidgetItem
from main_ui import Ui_MainWindow
from addEditCoffeeForm_ui import Ui_Form

DB_PATH = 'data/coffee.sqlite'


class AddEditCoffeeForm(QWidget, Ui_Form):
    def __init__(self, parent=None, coffee_id=None):
        super().__init__()
        self.setupUi(self)
        self.parent = parent
        self.coffee_id = coffee_id
        self.saveButton.clicked.connect(self.save_data)

        if self.coffee_id is not None:
            self.load_coffee_data()

    def load_coffee_data(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        row = cur.execute(
            'SELECT name, roast, type, taste, price, volume FROM coffee WHERE id = ?',
            (self.coffee_id,)
        ).fetchone()
        conn.close()

        if row:
            self.nameEdit.setText(str(row[0]))
            self.roastEdit.setText(str(row[1]))
            self.typeEdit.setText(str(row[2]))
            self.tasteEdit.setText(str(row[3]))
            self.priceEdit.setText(str(row[4]))
            self.volumeEdit.setText(str(row[5]))

    def save_data(self):
        name = self.nameEdit.text()
        roast = self.roastEdit.text()
        coffee_type = self.typeEdit.text()
        taste = self.tasteEdit.text()
        price = int(self.priceEdit.text() or 0)
        volume = int(self.volumeEdit.text() or 0)

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        if self.coffee_id is None:
            cur.execute('''
                INSERT INTO coffee (name, roast, type, taste, price, volume)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, roast, coffee_type, taste, price, volume))
        else:
            cur.execute('''
                UPDATE coffee
                SET name = ?, roast = ?, type = ?, taste = ?, price = ?, volume = ?
                WHERE id = ?
            ''', (name, roast, coffee_type, taste, price, volume, self.coffee_id))

        conn.commit()
        conn.close()
        if self.parent:
            self.parent.load_data()
        self.close()


class CoffeeApp(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.load_data()
        self.addButton.clicked.connect(self.add_coffee)
        self.editButton.clicked.connect(self.edit_coffee)

    def load_data(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        data = cur.execute('SELECT * FROM coffee').fetchall()
        conn.close()

        headers = [
            'ID', 'Название сорта', 'Степень обжарки',
            'Молотый/в зернах', 'Описание вкуса', 'Цена', 'Объем упаковки'
        ]
        self.tableWidget.setColumnCount(len(headers))
        self.tableWidget.setHorizontalHeaderLabels(headers)
        self.tableWidget.setRowCount(len(data))

        for row_idx, row in enumerate(data):
            for col_idx, val in enumerate(row):
                self.tableWidget.setItem(row_idx, col_idx, QTableWidgetItem(str(val)))

        self.tableWidget.resizeColumnsToContents()

    def add_coffee(self):
        self.form = AddEditCoffeeForm(self)
        self.form.show()

    def edit_coffee(self):
        row = self.tableWidget.currentRow()
        if row >= 0:
            coffee_id = int(self.tableWidget.item(row, 0).text())
            self.form = AddEditCoffeeForm(self, coffee_id)
            self.form.show()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CoffeeApp()
    ex.show()
    sys.exit(app.exec())
