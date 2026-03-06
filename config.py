import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'rehab_system.db')

CAMERA_ID = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
FPS = 30

WINDOW_TITLE = "中风康复训练系统"
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900

EXPORT_DIR = os.path.join(BASE_DIR, 'exports')
os.makedirs(EXPORT_DIR, exist_ok=True)
