import cv2
import time
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTextEdit, QMessageBox)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap, QFont
from core import PoseDetector, ActionAnalyzer, VoiceFeedback
from database.models import TrainingRecord
from config import CAMERA_ID, CAMERA_WIDTH, CAMERA_HEIGHT

class TrainingWindow(QDialog):
    def __init__(self, user, action_type, db_manager, parent=None):
        super().__init__(parent)
        self.user = user
        self.action_type = action_type
        self.db_manager = db_manager
        
        self.pose_detector = PoseDetector()
        self.action_analyzer = ActionAnalyzer(action_type)
        self.voice_feedback = VoiceFeedback()
        
        self.camera = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        
        self.is_training = False
        self.start_time = None
        self.last_feedback_time = 0
        
        self.init_ui()
        self.init_camera()
    
    def init_ui(self):
        self.setWindowTitle(f"训练 - {self.action_type}")
        self.setGeometry(50, 50, 1200, 800)
        
        layout = QHBoxLayout()
        
        left_layout = QVBoxLayout()
        
        self.video_label = QLabel()
        self.video_label.setFixedSize(960, 720)
        self.video_label.setStyleSheet("border: 2px solid #333; background-color: black;")
        self.video_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(self.video_label)
        
        control_layout = QHBoxLayout()
        self.start_btn = QPushButton("开始训练")
        self.start_btn.setFixedHeight(50)
        self.start_btn.clicked.connect(self.toggle_training)
        self.end_btn = QPushButton("结束训练")
        self.end_btn.setFixedHeight(50)
        self.end_btn.clicked.connect(self.end_training)
        self.end_btn.setEnabled(False)
        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.end_btn)
        left_layout.addLayout(control_layout)
        
        layout.addLayout(left_layout)
        
        right_layout = QVBoxLayout()
        
        info_label = QLabel(f"动作: {self.action_type}")
        info_label.setFont(QFont("Arial", 14, QFont.Bold))
        right_layout.addWidget(info_label)
        
        self.score_label = QLabel("当前得分: --")
        self.score_label.setFont(QFont("Arial", 16))
        self.score_label.setStyleSheet("color: #2196F3; padding: 10px;")
        right_layout.addWidget(self.score_label)
        
        self.duration_label = QLabel("训练时长: 0.0秒")
        self.duration_label.setFont(QFont("Arial", 12))
        right_layout.addWidget(self.duration_label)
        
        feedback_title = QLabel("实时反馈:")
        feedback_title.setFont(QFont("Arial", 12, QFont.Bold))
        right_layout.addWidget(feedback_title)
        
        self.feedback_text = QTextEdit()
        self.feedback_text.setReadOnly(True)
        self.feedback_text.setFixedHeight(400)
        right_layout.addWidget(self.feedback_text)
        
        right_layout.addStretch()
        
        layout.addLayout(right_layout)
        
        self.setLayout(layout)
    
    def init_camera(self):
        self.camera = cv2.VideoCapture(CAMERA_ID)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        
        if not self.camera.isOpened():
            QMessageBox.critical(self, "错误", "无法打开摄像头")
            return
        
        self.timer.start(33)
    
    def update_frame(self):
        ret, frame = self.camera.read()
        if not ret:
            return
        
        frame = cv2.flip(frame, 1)
        
        results = self.pose_detector.detect(frame)
        frame = self.pose_detector.draw_landmarks(frame, results)
        
        if self.is_training:
            landmarks = self.pose_detector.get_landmarks(results)
            angles = self.pose_detector.get_key_angles(landmarks)
            
            current_time = time.time()
            analysis = self.action_analyzer.analyze_frame(angles, current_time)
            
            if analysis:
                if analysis['feedback'] and (current_time - self.last_feedback_time > 3):
                    feedback_text = analysis['feedback'][0]
                    self.add_feedback(feedback_text)
                    self.voice_feedback.speak(feedback_text)
                    self.last_feedback_time = current_time
                
                cv2.putText(frame, f"Angle: {analysis['current_angle']:.1f}", 
                           (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            duration = current_time - self.start_time
            self.duration_label.setText(f"训练时长: {duration:.1f}秒")
            
            temp_score = self.action_analyzer.calculate_score(duration)
            self.score_label.setText(f"当前得分: {temp_score:.1f}")
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        scaled_pixmap = QPixmap.fromImage(qt_image).scaled(
            self.video_label.width(), 
            self.video_label.height(), 
            Qt.KeepAspectRatio
        )
        self.video_label.setPixmap(scaled_pixmap)
    
    def toggle_training(self):
        if not self.is_training:
            self.is_training = True
            self.start_time = time.time()
            self.action_analyzer.reset()
            self.start_btn.setText("暂停训练")
            self.end_btn.setEnabled(True)
            self.feedback_text.clear()
            self.add_feedback("训练开始...")
            self.voice_feedback.speak("训练开始")
        else:
            self.is_training = False
            self.start_btn.setText("继续训练")
            self.add_feedback("训练已暂停")
    
    def end_training(self):
        if not self.is_training and self.start_time is None:
            return
        
        self.is_training = False
        
        duration = time.time() - self.start_time if self.start_time else 0
        score = self.action_analyzer.calculate_score(duration)
        error_details = self.action_analyzer.get_error_summary()
        
        record = TrainingRecord(
            user_id=self.user.user_id,
            action_type=self.action_type,
            score=score,
            duration=duration,
            error_details=error_details
        )
        
        self.db_manager.save_training_record(record)
        
        QMessageBox.information(
            self, 
            "训练完成", 
            f"训练已保存\n\n得分: {score:.1f}\n时长: {duration:.1f}秒\n评价: {error_details}"
        )
        
        self.close()
    
    def add_feedback(self, message):
        timestamp = time.strftime("%H:%M:%S")
        self.feedback_text.append(f"[{timestamp}] {message}")
        self.feedback_text.verticalScrollBar().setValue(
            self.feedback_text.verticalScrollBar().maximum()
        )
    
    def closeEvent(self, event):
        self.timer.stop()
        if self.camera:
            self.camera.release()
        self.pose_detector.release()
        self.voice_feedback.stop()
        event.accept()
