import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QCoreApplication
from ui.login_window import LoginWindow
from ui.main_window import MainWindow
from database import DatabaseManager

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    db_manager = DatabaseManager()
    
    while True:
        login_window = LoginWindow()
        if login_window.exec_() == LoginWindow.Accepted:
            current_user = login_window.current_user
            
            main_window = MainWindow(current_user, db_manager)
            main_window.show()
            app.exec_()
            
            # 检查是否是退出登录
            if not main_window.logout_flag:
                break
        else:
            break
    
    sys.exit(0)

if __name__ == '__main__':
    main()
