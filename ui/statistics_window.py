from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QComboBox, QMessageBox)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from datetime import datetime, timedelta
import matplotlib
import matplotlib.pyplot as plt
matplotlib.use('Qt5Agg')

# 配置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class StatisticsWindow(QDialog):
    def __init__(self, user, db_manager, parent=None):
        super().__init__(parent)
        self.user = user
        self.db_manager = db_manager
        self.init_ui()
        self.load_statistics()
    
    def init_ui(self):
        self.setWindowTitle("进度统计")
        self.setGeometry(100, 50, 1200, 800)
        
        layout = QVBoxLayout()
        
        title = QLabel(f"{self.user.name} 的康复进度")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        control_layout = QHBoxLayout()
        control_layout.addWidget(QLabel("时间范围:"))
        
        self.period_combo = QComboBox()
        self.period_combo.addItems(['最近7天', '最近30天', '全部'])
        self.period_combo.currentIndexChanged.connect(self.load_statistics)
        control_layout.addWidget(self.period_combo)
        
        control_layout.addStretch()
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.load_statistics)
        control_layout.addWidget(refresh_btn)
        
        layout.addLayout(control_layout)
        
        self.figure = Figure(figsize=(12, 8))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
    
    def load_statistics(self):
        period = self.period_combo.currentText()
        days = None
        if period == '最近7天':
            days = 7
        elif period == '最近30天':
            days = 30
        
        records = self.db_manager.get_user_records(self.user.user_id, days)
        
        if not records:
            QMessageBox.information(self, "提示", "暂无训练数据")
            return
        
        self.plot_statistics(records)
    
    def plot_statistics(self, records):
        self.figure.clear()
        
        dates = []
        scores = []
        action_counts = {}
        action_scores = {}
        
        for record in reversed(records):
            date = record.training_date if isinstance(record.training_date, datetime) else datetime.strptime(str(record.training_date), '%Y-%m-%d %H:%M:%S')
            dates.append(date)
            scores.append(record.score)
            
            action_type = record.action_type
            action_counts[action_type] = action_counts.get(action_type, 0) + 1
            if action_type not in action_scores:
                action_scores[action_type] = []
            action_scores[action_type].append(record.score)
        
        ax1 = self.figure.add_subplot(2, 2, 1)
        ax1.plot(dates, scores, marker='o', linestyle='-', linewidth=2, markersize=6)
        ax1.set_xlabel('日期')
        ax1.set_ylabel('得分')
        ax1.set_title('得分趋势图', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        ax2 = self.figure.add_subplot(2, 2, 2)
        actions = list(action_counts.keys())
        counts = list(action_counts.values())
        ax2.bar(actions, counts, color='#4CAF50')
        ax2.set_xlabel('动作类型')
        ax2.set_ylabel('训练次数')
        ax2.set_title('各动作训练次数统计', fontsize=12, fontweight='bold')
        
        ax3 = self.figure.add_subplot(2, 2, 3)
        action_avg_scores = {k: sum(v)/len(v) for k, v in action_scores.items()}
        actions = list(action_avg_scores.keys())
        avg_scores = list(action_avg_scores.values())
        ax3.bar(actions, avg_scores, color='#2196F3')
        ax3.set_xlabel('动作类型')
        ax3.set_ylabel('平均得分')
        ax3.set_title('各动作平均得分', fontsize=12, fontweight='bold')
        ax3.set_ylim(0, 100)
        
        ax4 = self.figure.add_subplot(2, 2, 4)
        daily_counts = {}
        for date in dates:
            day = date.strftime('%Y-%m-%d')
            daily_counts[day] = daily_counts.get(day, 0) + 1
        
        days = list(daily_counts.keys())
        counts = list(daily_counts.values())
        ax4.plot(days, counts, marker='s', linestyle='-', color='#FF9800', linewidth=2)
        ax4.set_xlabel('日期')
        ax4.set_ylabel('训练次数')
        ax4.set_title('每日训练频次', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        ax4.tick_params(axis='x', rotation=45)
        
        self.figure.tight_layout()
        self.canvas.draw()
