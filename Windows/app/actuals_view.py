"""Диалог сравнения текущего сценария с фактическими данными."""
try:
    from PySide6 import QtCore as C, QtGui as G, QtWidgets as W
except ImportError:
    from PySide2 import QtCore as C, QtGui as G, QtWidgets as W
from actuals import HEADERS, MONTHS, load_actuals, compare, encode_csv

Qt = C.Qt


def save_bytes(path, data):
    dst = C.QSaveFile(str(path))
    if not dst.open(C.QIODevice.WriteOnly):
        raise OSError(dst.errorString())
    if dst.write(data) != len(data):
        dst.cancelWriting()
        raise OSError('Не удалось записать файл целиком.')
    if not dst.commit():
        raise OSError(dst.errorString())


class Report(C.QAbstractTableModel):
    def __init__(self, money, parent=None):
        super().__init__(parent)
        self.rows = []
        self.money = money

    def replace(self, rows):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

    def rowCount(self, parent=C.QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=C.QModelIndex()):
        return 0 if parent.isValid() else len(HEADERS)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return HEADERS[section]

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        col = index.column()
        val = self.rows[index.row()][col]
        if role == Qt.DisplayRole:
            return self.money(val) if col else MONTHS[val-1]
        if role == Qt.TextAlignmentRole and col:
            return Qt.AlignRight | Qt.AlignVCenter
        if role == Qt.ForegroundRole and col == 3 and val:
            return G.QColor('#b33f2a' if val < 0 else '#007961')


class Variances(C.QSortFilterProxyModel):
    shortfalls = False

    def lessThan(self, left, right):
        rows = self.sourceModel().rows
        return rows[left.row()][left.column()] < rows[right.row()][right.column()]

    def filterAcceptsRow(self, row, parent):
        return not self.shortfalls or self.sourceModel().rows[row][3] < 0

    def set_shortfalls(self, enabled):
        self.shortfalls = enabled
        self.invalidateFilter()


class Review(W.QDialog):
    def __init__(self, window, money):
        super().__init__(window)
        self.money = money
        self.plan = window.r['rows']
        self.setWindowTitle('AgroVista • План и факт')
        self.resize(min(980,window.width()), min(660,window.height()))
        layout = W.QVBoxLayout(self)
        layout.setSpacing(12)
        title = W.QLabel('План и факт  /  '+window.scenario)
        title.setObjectName('title')
        layout.addWidget(title)
        project = W.QLabel()
        project.setTextFormat(Qt.PlainText)
        project.setText(window.p['name']+' • Сравнение операционного результата по месяцам, ₽')
        project.setWordWrap(True)
        layout.addWidget(project)
        note = W.QLabel('Загрузите CSV за один год. Отклонение равно факту минус прогноз. В итог входят только видимые строки. Данные не меняют проект.')
        note.setWordWrap(True)
        note.setObjectName('muted')
        layout.addWidget(note)
        tools = W.QGridLayout()
        layout.addLayout(tools)
        for i,(name,action) in enumerate([('Загрузить CSV',self.choose),('Шаблон',lambda:self.save(True)),('Сохранить отчёт',lambda:self.save(False))]):
            b=W.QPushButton(name)
            b.setAutoDefault(False)
            if i==0:b.setObjectName('primary')
            if i==2:self.export=b
            b.clicked.connect(lambda checked=False,fn=action:fn())
            tools.addWidget(b,i if window.width()<600 else 0,0 if window.width()<600 else i)
        self.only=W.QCheckBox('Только ниже прогноза')
        layout.addWidget(self.only)
        self.source=Report(money,self)
        self.proxy=Variances(self)
        self.proxy.setSourceModel(self.source)
        self.view=W.QTableView()
        self.view.setModel(self.proxy)
        self.view.setAlternatingRowColors(True)
        self.view.setSelectionBehavior(W.QAbstractItemView.SelectRows)
        self.view.verticalHeader().hide()
        self.view.setSortingEnabled(True)
        self.view.sortByColumn(0,Qt.AscendingOrder)
        self.view.horizontalHeader().setMinimumSectionSize(92)
        self.view.resizeColumnsToContents()
        layout.addWidget(self.view,1)
        self.total=W.QLabel()
        self.total.setWordWrap(True)
        self.total.setObjectName('subtitle')
        layout.addWidget(self.total)
        self.only.toggled.connect(self.proxy.set_shortfalls)
        self.only.toggled.connect(self.refresh)
        self.refresh()

    def visible_rows(self):
        return [self.source.rows[self.proxy.mapToSource(self.proxy.index(i,0)).row()] for i in range(self.proxy.rowCount())]

    def refresh(self,*args):
        data=self.visible_rows()
        self.export.setEnabled(bool(data))
        if not self.source.rows:
            self.total.setText('Начните с файла examples/Actuals.csv или скачайте шаблон.')
        elif not data:
            self.total.setText('Среди загруженных месяцев нет отставания от прогноза.')
        else:
            self.total.setText('Месяцев в отчёте — '+str(len(data))+'\n'+'   ·   '.join(k+'  '+self.money(sum(r[i] for r in data)) for i,k in enumerate(['План','Факт','Отклонение'],1)))

    def load(self,path):
        self.source.replace(compare(load_actuals(path),self.plan))
        self.view.resizeColumnsToContents()
        self.refresh()

    def choose(self):
        path,_=W.QFileDialog.getOpenFileName(self,'Факт за год','','CSV (*.csv)')
        if path:
            try:self.load(path)
            except (OSError,ValueError) as ex:W.QMessageBox.warning(self,'Не удалось загрузить CSV',str(ex))

    def save(self,template):
        path,_=W.QFileDialog.getSaveFileName(self,'Сохранить','Actuals-template.csv' if template else 'AgroVista-report.csv','CSV (*.csv)')
        if not path:return
        try:
            rows=[(i,) for i in range(1,13)] if template else self.visible_rows()
            data=encode_csv(rows,template)
            save_bytes(path if path.lower().endswith('.csv') else path+'.csv',data)
        except OSError as ex:W.QMessageBox.warning(self,'Не удалось сохранить CSV',str(ex))
