from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QLabel, QMessageBox, QHeaderView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from datetime import datetime
from utils import DataExporter

class HistoryWindow(QDialog):
    def __init__(self, user, db_manager, parent=None):
        super().__init__(parent)
        self.user = user
        self.db_manager = db_manager
        self.records = []
        self.init_ui()
        self.load_records()
    
    def init_ui(self):
        self.setWindowTitle("训练记录")
        self.setGeometry(100, 100, 1000, 600)
        
        layout = QVBoxLayout()
        
        title = QLabel(f"{self.user.name} 的训练记录")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(['序号', '日期时间', '动作类型', '得分', '时长(秒)', '错误详情'])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.Stretch)
        
        layout.addWidget(self.table)
        
        btn_layout = QHBoxLayout()
        
        export_excel_btn = QPushButton("导出Excel")
        export_excel_btn.clicked.connect(self.export_excel)
        btn_layout.addWidget(export_excel_btn)
        
        export_pdf_btn = QPushButton("导出PDF")
        export_pdf_btn.clicked.connect(self.export_pdf)
        btn_layout.addWidget(export_pdf_btn)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def load_records(self):
        self.records = self.db_manager.get_user_records(self.user.user_id)
        self.table.setRowCount(len(self.records))
        
        for row_idx, record in enumerate(self.records):
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row_idx + 1)))
            
            date_str = record.training_date.strftime('%Y-%m-%d %H:%M:%S') if isinstance(record.training_date, datetime) else str(record.training_date)
            self.table.setItem(row_idx, 1, QTableWidgetItem(date_str))
            
            self.table.setItem(row_idx, 2, QTableWidgetItem(record.action_type))
            
            score_item = QTableWidgetItem(f"{record.score:.1f}")
            score_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 3, score_item)
            
            duration_item = QTableWidgetItem(f"{record.duration:.1f}")
            duration_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 4, duration_item)
            
            self.table.setItem(row_idx, 5, QTableWidgetItem(record.error_details))
    
    def export_excel(self):
        if not self.records:
            QMessageBox.warning(self, "提示", "暂无训练记录")
            return
        
        try:
            filepath = DataExporter.export_to_excel(self.user.name, self.records)
            QMessageBox.information(self, "成功", f"Excel文件已导出至:\n{filepath}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def export_pdf(self):
        if not self.records:
            QMessageBox.warning(self, "提示", "暂无训练记录")
            return
        
        try:
            filepath = DataExporter.export_to_pdf(self.user.name, self.records, [])
            QMessageBox.information(self, "成功", f"PDF报告已导出至:\n{filepath}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
