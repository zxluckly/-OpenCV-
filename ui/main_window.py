from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QMessageBox, QGroupBox, QScrollArea)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from config import WINDOW_WIDTH, WINDOW_HEIGHT
from ui.training_window import TrainingWindow
from ui.history_window import HistoryWindow
from ui.statistics_window import StatisticsWindow
from ui.admin_window import AdminWindow
from utils.constants import ACTION_STANDARDS

class MainWindow(QMainWindow):
    def __init__(self, user, db_manager):
        super().__init__()
        self.user = user
        self.db_manager = db_manager
        self.logout_flag = False
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"中风康复训练系统 - {self.user.name} ({self.user.role})")
        self.setMinimumSize(1000, 700)
        screen = QApplication.primaryScreen()
        if screen:
            available = screen.availableGeometry()
            width = min(WINDOW_WIDTH, int(available.width() * 0.92))
            height = min(WINDOW_HEIGHT, int(available.height() * 0.9))
            self.resize(width, height)
        else:
            self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QVBoxLayout()
        self.main_layout.setSpacing(20)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        
        welcome_label = QLabel(f"欢迎，{self.user.name}")
        welcome_label.setFont(QFont("Arial", 20, QFont.Bold))
        welcome_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(welcome_label)
        
        if self.user.role == 'patient':
            self.setup_patient_ui(self.main_layout)
        else:
            self.setup_doctor_ui(self.main_layout)
        
        self.central_widget.setLayout(self.main_layout)
    
    def setup_patient_ui(self, layout):
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.NoFrame)

        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setSpacing(15)
        content_layout.setContentsMargins(0, 0, 0, 0)

        # 显示训练计划
        plans = self.db_manager.get_patient_plans(self.user.user_id)
        if plans:
            plan_group = QGroupBox("我的训练计划")
            plan_group.setStyleSheet("""
                QGroupBox {
                    font-size: 14px;
                    font-weight: bold;
                    border: 2px solid #2196F3;
                    border-radius: 5px;
                    margin-top: 10px;
                    padding-top: 10px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px;
                }
            """)
            plan_layout = QVBoxLayout()
            
            for plan in plans[:3]:  # 只显示最近3个计划
                progress = self.calculate_plan_progress(plan)
                plan_widget = self.create_plan_widget(plan, progress)
                plan_layout.addWidget(plan_widget)
            
            plan_group.setLayout(plan_layout)
            content_layout.addWidget(plan_group)
        
        info_label = QLabel("请选择训练动作开始康复训练")
        info_label.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(info_label)
        
        action_layout = QVBoxLayout()
        action_layout.setSpacing(15)
        
        for action_type, details in ACTION_STANDARDS.items():
            btn = QPushButton(f"{action_type}\n{details['description']}")
            btn.setMinimumHeight(72)
            btn.setStyleSheet("""
                QPushButton {
                    font-size: 16px;
                    background-color: #4CAF50;
                    color: white;
                    border-radius: 10px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
            """)
            btn.clicked.connect(lambda checked, a=action_type: self.start_training(a))
            action_layout.addWidget(btn)
        
        content_layout.addLayout(action_layout)
        content_layout.addStretch()
        content_widget.setLayout(content_layout)
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area, 1)

        bottom_layout = QHBoxLayout()
        
        history_btn = QPushButton("训练记录")
        history_btn.setMinimumHeight(44)
        history_btn.clicked.connect(self.show_history)
        bottom_layout.addWidget(history_btn)
        
        stats_btn = QPushButton("进度统计")
        stats_btn.setMinimumHeight(44)
        stats_btn.clicked.connect(self.show_statistics)
        bottom_layout.addWidget(stats_btn)
        
        logout_btn = QPushButton("退出登录")
        logout_btn.setMinimumHeight(44)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        bottom_layout.addWidget(logout_btn)
        
        layout.addLayout(bottom_layout)
    
    def create_plan_widget(self, plan, progress):
        """创建训练计划显示组件"""
        widget = QWidget()
        widget.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        # 动作类型和目标
        title_label = QLabel(f"动作: {plan.action_type}")
        title_label.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(title_label)
        
        # 目标信息
        target_label = QLabel(f"目标: 完成{plan.target_count}次, 平均得分≥{plan.target_score}分")
        layout.addWidget(target_label)
        
        # 进度信息
        progress_label = QLabel(
            f"进度: {progress['completed']}/{plan.target_count}次 | "
            f"平均得分: {progress['avg_score']:.1f}分"
        )
        progress_label.setStyleSheet("color: #2196F3;")
        layout.addWidget(progress_label)
        
        # 完成状态
        if progress['completed'] >= plan.target_count and progress['avg_score'] >= plan.target_score:
            status_label = QLabel("✓ 已完成")
            status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        else:
            status_label = QLabel("进行中")
            status_label.setStyleSheet("color: #FF9800; font-weight: bold;")
        layout.addWidget(status_label)
        
        # 备注
        if plan.notes:
            notes_label = QLabel(f"备注: {plan.notes}")
            notes_label.setWordWrap(True)
            notes_label.setStyleSheet("color: #666; font-size: 11px;")
            layout.addWidget(notes_label)
        
        widget.setLayout(layout)
        return widget
    
    def calculate_plan_progress(self, plan):
        """计算训练计划的完成进度"""
        from datetime import datetime
        
        records = self.db_manager.get_user_records(self.user.user_id)
        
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
    
    def setup_doctor_ui(self, layout):
        info_label = QLabel("医生管理面板")
        info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(info_label)
        
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(20)
        
        patient_mgmt_btn = QPushButton("患者管理")
        patient_mgmt_btn.setFixedHeight(80)
        patient_mgmt_btn.setStyleSheet("""
            QPushButton {
                font-size: 16px;
                background-color: #2196F3;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        patient_mgmt_btn.clicked.connect(self.show_admin_panel)
        btn_layout.addWidget(patient_mgmt_btn)
        
        logout_btn = QPushButton("退出登录")
        logout_btn.setFixedHeight(60)
        logout_btn.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                background-color: #f44336;
                color: white;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        btn_layout.addWidget(logout_btn)
        
        layout.addLayout(btn_layout)
    
    def start_training(self, action_type):
        training_window = TrainingWindow(self.user, action_type, self.db_manager, self)
        training_window.exec_()
        # 训练结束后刷新界面
        if self.user.role == 'patient':
            self.refresh_ui()
    
    def show_history(self):
        history_window = HistoryWindow(self.user, self.db_manager, self)
        history_window.exec_()
    
    def show_statistics(self):
        stats_window = StatisticsWindow(self.user, self.db_manager, self)
        stats_window.exec_()
    
    def show_admin_panel(self):
        admin_window = AdminWindow(self.user, self.db_manager, self)
        admin_window.exec_()
    
    def logout(self):
        reply = QMessageBox.question(
            self,
            "确认退出",
            "确定要退出当前账号吗?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.logout_flag = True
            self.close()
    
    def refresh_ui(self):
        """刷新界面显示"""
        self._clear_layout(self.main_layout)
        
        # 重新添加欢迎标签
        welcome_label = QLabel(f"欢迎，{self.user.name}")
        welcome_label.setFont(QFont("Arial", 20, QFont.Bold))
        welcome_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(welcome_label)
        
        # 重新构建界面
        if self.user.role == 'patient':
            self.setup_patient_ui(self.main_layout)
        else:
            self.setup_doctor_ui(self.main_layout)

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self._clear_layout(child_layout)
