from PyQt5.QtWidgets import (QApplication, QDialog, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QComboBox,
                             QSpinBox, QDoubleSpinBox, QTextEdit, QMessageBox, QHeaderView,
                             QScrollArea, QWidget)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database.models import TrainingPlan
from utils.constants import ACTION_STANDARDS

class AdminWindow(QDialog):
    def __init__(self, user, db_manager, parent=None):
        super().__init__(parent)
        self.user = user
        self.db_manager = db_manager
        self.patients = []
        self.selected_patient = None
        self.init_ui()
        self.load_patients()
    
    def init_ui(self):
        self.setWindowTitle("患者管理")
        self.setMinimumSize(900, 620)
        screen = QApplication.primaryScreen()
        if screen:
            available = screen.availableGeometry()
            self.resize(min(1200, int(available.width() * 0.9)), min(760, int(available.height() * 0.88)))
        else:
            self.resize(1200, 700)
        
        layout = QVBoxLayout()
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setSpacing(12)
        content_layout.setContentsMargins(4, 4, 4, 4)

        title = QLabel("患者管理面板")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(title)
        
        patient_label = QLabel("患者列表:")
        patient_label.setFont(QFont("Arial", 12, QFont.Bold))
        content_layout.addWidget(patient_label)
        
        self.patient_table = QTableWidget()
        self.patient_table.setColumnCount(5)
        self.patient_table.setHorizontalHeaderLabels(['ID', '姓名', '年龄', '性别', '注册日期'])
        self.patient_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.patient_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.patient_table.itemSelectionChanged.connect(self.on_patient_selected)
        
        header = self.patient_table.horizontalHeader()
        for i in range(5):
            header.setSectionResizeMode(i, QHeaderView.Stretch)
        self.patient_table.setMinimumHeight(240)
        content_layout.addWidget(self.patient_table)
        
        plan_label = QLabel("为患者制定训练计划:")
        plan_label.setFont(QFont("Arial", 12, QFont.Bold))
        content_layout.addWidget(plan_label)
        
        plan_layout = QHBoxLayout()
        
        plan_layout.addWidget(QLabel("动作类型:"))
        self.action_combo = QComboBox()
        self.action_combo.addItems(list(ACTION_STANDARDS.keys()))
        plan_layout.addWidget(self.action_combo)
        
        plan_layout.addWidget(QLabel("目标次数:"))
        self.target_count_spin = QSpinBox()
        self.target_count_spin.setRange(1, 100)
        self.target_count_spin.setValue(10)
        plan_layout.addWidget(self.target_count_spin)
        
        plan_layout.addWidget(QLabel("目标得分:"))
        self.target_score_spin = QDoubleSpinBox()
        self.target_score_spin.setRange(0, 100)
        self.target_score_spin.setValue(80)
        self.target_score_spin.setSuffix(" 分")
        plan_layout.addWidget(self.target_score_spin)
        
        content_layout.addLayout(plan_layout)
        
        notes_layout = QVBoxLayout()
        notes_layout.addWidget(QLabel("备注:"))
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("输入训练建议和注意事项...")
        self.notes_input.setMaximumHeight(80)
        notes_layout.addWidget(self.notes_input)
        content_layout.addLayout(notes_layout)

        content_widget.setLayout(content_layout)
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area, 1)
        
        btn_layout = QHBoxLayout()
        
        add_plan_btn = QPushButton("添加训练计划")
        add_plan_btn.clicked.connect(self.add_training_plan)
        btn_layout.addWidget(add_plan_btn)
        
        view_plans_btn = QPushButton("查看训练计划")
        view_plans_btn.clicked.connect(self.view_patient_plans)
        btn_layout.addWidget(view_plans_btn)
        
        view_records_btn = QPushButton("查看患者记录")
        view_records_btn.clicked.connect(self.view_patient_records)
        btn_layout.addWidget(view_records_btn)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def load_patients(self):
        self.patients = self.db_manager.get_all_patients()
        self.patient_table.setRowCount(len(self.patients))
        
        for row_idx, patient in enumerate(self.patients):
            self.patient_table.setItem(row_idx, 0, QTableWidgetItem(str(patient.user_id)))
            self.patient_table.setItem(row_idx, 1, QTableWidgetItem(patient.name))
            self.patient_table.setItem(row_idx, 2, QTableWidgetItem(str(patient.age)))
            self.patient_table.setItem(row_idx, 3, QTableWidgetItem(patient.gender))
            
            date_str = patient.created_at.strftime('%Y-%m-%d') if isinstance(patient.created_at, datetime) else str(patient.created_at)
            self.patient_table.setItem(row_idx, 4, QTableWidgetItem(date_str))
    
    def on_patient_selected(self):
        selected_rows = self.patient_table.selectedItems()
        if selected_rows:
            row = selected_rows[0].row()
            self.selected_patient = self.patients[row]
    
    def add_training_plan(self):
        if not self.selected_patient:
            QMessageBox.warning(self, "提示", "请先选择患者")
            return
        
        plan = TrainingPlan(
            patient_id=self.selected_patient.user_id,
            doctor_id=self.user.user_id,
            action_type=self.action_combo.currentText(),
            target_count=self.target_count_spin.value(),
            target_score=self.target_score_spin.value(),
            notes=self.notes_input.toPlainText()
        )
        
        try:
            self.db_manager.save_training_plan(plan)
            QMessageBox.information(
                self, 
                "成功", 
                f"已为患者 {self.selected_patient.name} 添加训练计划"
            )
            self.notes_input.clear()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"添加失败: {str(e)}")
    
    def view_patient_records(self):
        if not self.selected_patient:
            QMessageBox.warning(self, "提示", "请先选择患者")
            return
        
        from ui.history_window import HistoryWindow
        history_window = HistoryWindow(self.selected_patient, self.db_manager, self)
        history_window.exec_()
    
    def view_patient_plans(self):
        if not self.selected_patient:
            QMessageBox.warning(self, "提示", "请先选择患者")
            return
        
        plans = self.db_manager.get_patient_plans(self.selected_patient.user_id)
        
        if not plans:
            QMessageBox.information(self, "提示", f"患者 {self.selected_patient.name} 暂无训练计划")
            return
        
        # 创建计划查看对话框
        dialog = QDialog(self)
        dialog.setWindowTitle(f"{self.selected_patient.name} 的训练计划")
        dialog.setMinimumSize(700, 480)
        dialog.resize(900, 620)
        
        layout = QVBoxLayout()
        
        title = QLabel(f"{self.selected_patient.name} 的训练计划")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 创建计划表格
        from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
        
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(['动作类型', '目标次数', '目标得分', '完成次数', '平均得分', '状态'])
        table.setRowCount(len(plans))
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        header = table.horizontalHeader()
        for i in range(6):
            header.setSectionResizeMode(i, QHeaderView.Stretch)
        
        for row, plan in enumerate(plans):
            progress = self.calculate_plan_progress(plan)
            
            table.setItem(row, 0, QTableWidgetItem(plan.action_type))
            table.setItem(row, 1, QTableWidgetItem(str(plan.target_count)))
            table.setItem(row, 2, QTableWidgetItem(f"{plan.target_score:.1f}"))
            table.setItem(row, 3, QTableWidgetItem(str(progress['completed'])))
            table.setItem(row, 4, QTableWidgetItem(f"{progress['avg_score']:.1f}"))
            
            if progress['completed'] >= plan.target_count and progress['avg_score'] >= plan.target_score:
                status = "已完成"
            else:
                status = "进行中"
            table.setItem(row, 5, QTableWidgetItem(status))
        
        layout.addWidget(table)
        
        close_btn = QPushButton("关闭")
        close_btn.setMinimumHeight(40)
        close_btn.clicked.connect(dialog.close)
        layout.addWidget(close_btn)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def calculate_plan_progress(self, plan):
        """计算训练计划的完成进度"""
        records = self.db_manager.get_user_records(plan.patient_id)
        
        # 将 created_at 转换为 datetime 对象
        plan_date = plan.created_at
        if isinstance(plan_date, str):
            plan_date = datetime.strptime(plan_date, '%Y-%m-%d %H:%M:%S')
        
        # 筛选该计划创建后的相关训练记录
        relevant_records = []
        for r in records:
            record_date = r.training_date
            if isinstance(record_date, str):
                record_date = datetime.strptime(record_date, '%Y-%m-%d %H:%M:%S')
            
            if r.action_type == plan.action_type and record_date >= plan_date:
                relevant_records.append(r)
        
        completed = len(relevant_records)
        avg_score = sum(r.score for r in relevant_records) / completed if completed > 0 else 0
        
        return {
            'completed': completed,
            'avg_score': avg_score
        }

from datetime import datetime
