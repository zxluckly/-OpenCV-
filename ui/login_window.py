from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QGroupBox, QRadioButton)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database import DatabaseManager, User

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.current_user = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("登录 - 中风康复训练系统")
        self.setFixedSize(400, 350)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        title = QLabel("中风康复训练系统")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        username_layout = QHBoxLayout()
        username_label = QLabel("用户名:")
        username_label.setFixedWidth(80)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        layout.addLayout(username_layout)
        
        password_layout = QHBoxLayout()
        password_label = QLabel("密码:")
        password_label.setFixedWidth(80)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请输入密码")
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        layout.addLayout(password_layout)
        
        layout.addSpacing(10)
        
        btn_layout = QHBoxLayout()
        login_btn = QPushButton("登录")
        login_btn.setFixedHeight(35)
        login_btn.clicked.connect(self.login)
        register_btn = QPushButton("注册患者账号")
        register_btn.setFixedHeight(35)
        register_btn.clicked.connect(self.show_register)
        btn_layout.addWidget(login_btn)
        btn_layout.addWidget(register_btn)
        layout.addLayout(btn_layout)
        
        layout.addSpacing(10)
        
        hint = QLabel("提示: 默认医生账号 doctor/123456")
        hint.setStyleSheet("color: gray; font-size: 10px;")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)
        
        self.setLayout(layout)
        self.username_input.returnPressed.connect(self.login)
        self.password_input.returnPressed.connect(self.login)
    
    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "提示", "请输入用户名和密码")
            return
        
        user = self.db_manager.authenticate_user(username, password)
        if user:
            self.current_user = user
            self.accept()
        else:
            QMessageBox.warning(self, "登录失败", "用户名或密码错误")
    
    def show_register(self):
        register_dialog = RegisterDialog(self.db_manager, self)
        if register_dialog.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "成功", "注册成功，请登录")

class RegisterDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("注册患者账号")
        self.setFixedSize(400, 400)
        
        layout = QVBoxLayout()
        
        fields = [
            ("用户名:", "username"),
            ("密码:", "password"),
            ("姓名:", "name"),
            ("年龄:", "age")
        ]
        
        self.inputs = {}
        for label_text, field_name in fields:
            h_layout = QHBoxLayout()
            label = QLabel(label_text)
            label.setFixedWidth(80)
            input_field = QLineEdit()
            if field_name == "password":
                input_field.setEchoMode(QLineEdit.Password)
            h_layout.addWidget(label)
            h_layout.addWidget(input_field)
            layout.addLayout(h_layout)
            self.inputs[field_name] = input_field
        
        gender_group = QGroupBox("性别")
        gender_layout = QHBoxLayout()
        self.male_radio = QRadioButton("男")
        self.female_radio = QRadioButton("女")
        self.male_radio.setChecked(True)
        gender_layout.addWidget(self.male_radio)
        gender_layout.addWidget(self.female_radio)
        gender_group.setLayout(gender_layout)
        layout.addWidget(gender_group)
        
        layout.addSpacing(20)
        
        btn_layout = QHBoxLayout()
        register_btn = QPushButton("注册")
        register_btn.clicked.connect(self.register)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(register_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def register(self):
        username = self.inputs['username'].text().strip()
        password = self.inputs['password'].text().strip()
        name = self.inputs['name'].text().strip()
        age_text = self.inputs['age'].text().strip()
        
        if not all([username, password, name, age_text]):
            QMessageBox.warning(self, "提示", "请填写所有信息")
            return
        
        try:
            age = int(age_text)
            if age <= 0 or age > 120:
                raise ValueError
        except:
            QMessageBox.warning(self, "提示", "请输入有效年龄")
            return
        
        gender = "男" if self.male_radio.isChecked() else "女"
        
        user = User(
            username=username,
            password=password,
            role='patient',
            name=name,
            age=age,
            gender=gender
        )
        
        try:
            self.db_manager.create_user(user)
            self.accept()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "注册失败", "用户名已存在")
        except Exception as e:
            QMessageBox.warning(self, "注册失败", f"注册失败: {str(e)}")

import sqlite3
