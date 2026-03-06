# 中风康复训练系统技术文档

## 一、项目概述

### 1.1 项目简介
基于 OpenCV 和 MediaPipe 的中风康复训练系统，通过摄像头实时捕捉患者动作，利用姿态识别技术评估训练质量，为患者提供智能化康复训练指导。

### 1.2 核心功能
- 实时姿态检测与动作识别
- 多种康复训练动作支持（侧平举、前平举、深蹲等）
- 动作标准度评分与语音反馈
- 训练记录管理与数据统计
- 医生-患者管理系统
- 训练计划制定与进度跟踪

### 1.3 技术栈
| 技术领域 | 技术选型 | 版本 |
|---------|---------|------|
| 编程语言 | Python | 3.10 |
| 姿态识别 | MediaPipe | 0.10.32 |
| 图像处理 | OpenCV | 4.8.1.78 |
| 数值计算 | NumPy | 1.24.4 |
| UI 框架 | PyQt5 | 5.15.10 |
| 数据可视化 | Matplotlib | 3.8.2 |
| 语音反馈 | pyttsx3 | 2.90 |
| 数据库 | SQLite | 内置 |

## 二、系统架构

### 2.1 项目结构
```
├── core/                    # 核心功能模块
│   ├── pose_detector.py    # 姿态检测器
│   ├── action_analyzer.py  # 动作分析器
│   ├── voice_feedback.py   # 语音反馈
│   └── models/             # 姿态检测模型
├── database/               # 数据库模块
│   ├── db_manager.py      # 数据库管理器
│   └── models.py          # 数据模型
├── ui/                    # 用户界面
│   ├── login_window.py    # 登录窗口
│   ├── main_window.py     # 主窗口
│   ├── training_window.py # 训练窗口
│   ├── history_window.py  # 历史记录窗口
│   ├── statistics_window.py # 统计窗口
│   └── admin_window.py    # 管理员窗口
├── utils/                 # 工具模块
│   ├── constants.py       # 常量定义
│   └── export_data.py     # 数据导出
├── config.py             # 配置文件
├── main.py              # 程序入口
└── requirements.txt     # 依赖清单
```

### 2.2 核心模块设计

#### 2.2.1 姿态检测模块 (PoseDetector)
使用 MediaPipe 0.10.32 的新 tasks API 实现：
- 实时视频流姿态检测
- 33 个人体关键点提取
- 关键角度计算（肘关节、膝关节、肩部等）
- 关键点可视化绘制

#### 2.2.2 动作分析模块 (ActionAnalyzer)
- 动作标准定义与匹配
- 实时动作质量评分
- 错误动作识别与提示
- 训练数据统计

#### 2.2.3 数据库模块 (DatabaseManager)
- 用户管理（患者/医生）
- 训练记录存储
- 训练计划管理
- 数据查询与统计

#### 2.2.4 用户界面模块
- 登录认证界面
- 患者训练界面（动作选择、实时训练、进度展示）
- 医生管理界面（患者管理、计划制定、记录查看）
- 数据统计与可视化

## 三、核心技术实现

### 3.1 姿态检测实现

#### 3.1.1 MediaPipe 新 API 适配
```python
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# 创建 PoseLandmarker
base_options = python.BaseOptions(model_asset_buffer=model_data)
options = vision.PoseLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
    min_pose_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
detector = vision.PoseLandmarker.create_from_options(options)
```

#### 3.1.2 关键点索引映射
```python
POSE_LANDMARKS = {
    'LEFT_SHOULDER': 11,
    'RIGHT_SHOULDER': 12,
    'LEFT_ELBOW': 13,
    'RIGHT_ELBOW': 14,
    'LEFT_WRIST': 15,
    'RIGHT_WRIST': 16,
    'LEFT_HIP': 23,
    'RIGHT_HIP': 24,
    'LEFT_KNEE': 25,
    'RIGHT_KNEE': 26,
    'LEFT_ANKLE': 27,
    'RIGHT_ANKLE': 28
}
```

### 3.2 动作评分算法

#### 3.2.1 角度计算
使用向量夹角公式计算关节角度：
```python
def calculate_angle(point1, point2, point3):
    a = np.array([point1['x'], point1['y']])
    b = np.array([point2['x'], point2['y']])
    c = np.array([point3['x'], point3['y']])
    
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    if angle > 180.0:
        angle = 360 - angle
    
    return angle
```

#### 3.2.2 动作标准定义
```python
ACTION_STANDARDS = {
    '侧平举': {
        'description': '双臂侧平举至肩高',
        'key_angles': {
            'left_shoulder_raise': {'min': 80, 'max': 100},
            'right_shoulder_raise': {'min': 80, 'max': 100}
        }
    },
    # 其他动作...
}
```

### 3.3 训练计划系统

#### 3.3.1 计划数据模型
```python
class TrainingPlan:
    - plan_id: 计划ID
    - patient_id: 患者ID
    - doctor_id: 医生ID
    - action_type: 动作类型
    - target_count: 目标次数
    - target_score: 目标得分
    - notes: 备注信息
    - created_at: 创建时间
```

#### 3.3.2 进度计算逻辑
- 筛选计划创建后的相关训练记录
- 统计完成次数
- 计算平均得分
- 判断完成状态

### 3.4 数据可视化

#### 3.4.1 中文字体配置
```python
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
```

#### 3.4.2 统计图表
- 得分趋势图（折线图）
- 动作训练次数统计（柱状图）
- 平均得分对比（柱状图）
- 每日训练频次（折线图）

## 四、数据库设计

### 4.1 用户表 (users)
| 字段 | 类型 | 说明 |
|-----|------|------|
| user_id | INTEGER | 主键，自增 |
| username | TEXT | 用户名，唯一 |
| password | TEXT | 密码 |
| role | TEXT | 角色（patient/doctor） |
| name | TEXT | 姓名 |
| age | INTEGER | 年龄 |
| gender | TEXT | 性别 |
| created_at | TIMESTAMP | 创建时间 |

### 4.2 训练记录表 (training_records)
| 字段 | 类型 | 说明 |
|-----|------|------|
| record_id | INTEGER | 主键，自增 |
| user_id | INTEGER | 用户ID，外键 |
| action_type | TEXT | 动作类型 |
| score | REAL | 得分 |
| duration | REAL | 时长（秒） |
| error_details | TEXT | 错误详情 |
| training_date | TIMESTAMP | 训练时间 |

### 4.3 训练计划表 (training_plans)
| 字段 | 类型 | 说明 |
|-----|------|------|
| plan_id | INTEGER | 主键，自增 |
| patient_id | INTEGER | 患者ID，外键 |
| doctor_id | INTEGER | 医生ID，外键 |
| action_type | TEXT | 动作类型 |
| target_count | INTEGER | 目标次数 |
| target_score | REAL | 目标得分 |
| notes | TEXT | 备注 |
| created_at | TIMESTAMP | 创建时间 |

## 五、关键功能流程

### 5.1 用户登录流程
1. 输入用户名和密码
2. 数据库验证身份
3. 根据角色跳转对应界面（患者/医生）

### 5.2 训练流程
1. 患者选择训练动作
2. 打开摄像头，初始化姿态检测器
3. 实时捕捉动作，计算关键角度
4. 与标准动作对比，计算得分
5. 语音反馈动作质量
6. 保存训练记录到数据库
7. 更新训练计划进度

### 5.3 计划制定流程
1. 医生选择患者
2. 设置动作类型、目标次数、目标得分
3. 添加训练建议备注
4. 保存计划到数据库
5. 患者登录后可查看计划

### 5.4 数据统计流程
1. 从数据库查询训练记录
2. 按时间范围筛选数据
3. 计算统计指标（平均分、完成次数等）
4. 生成可视化图表
5. 展示统计结果

## 六、配置说明

### 6.1 系统配置 (config.py)
```python
DATABASE_PATH = 'rehab_system.db'  # 数据库路径
WINDOW_WIDTH = 1000                # 窗口宽度
WINDOW_HEIGHT = 700                # 窗口高度
```

### 6.2 动作标准配置 (utils/constants.py)
定义各类康复动作的标准角度范围和评分规则。

## 七、部署说明

### 7.1 环境要求
- 操作系统：Windows 10/11
- Python：3.10
- 摄像头：支持 OpenCV 调用

### 7.2 安装步骤
```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 运行程序
python main.py
```

### 7.3 默认账号
- 医生账号：username: doctor, password: 123456
- 患者需要注册后登录

## 八、功能特性

### 8.1 患者端功能
- 选择训练动作开始训练
- 实时查看动作评分和反馈
- 查看训练计划和完成进度
- 查看历史训练记录
- 查看训练数据统计图表
- 退出登录切换账号

### 8.2 医生端功能
- 查看所有患者列表
- 为患者制定训练计划
- 查看患者训练计划完成情况
- 查看患者训练记录
- 退出登录切换账号

### 8.3 系统特性
- 界面友好，操作简单
- 实时反馈，训练效果直观
- 数据持久化，支持历史查询
- 中文界面，适合国内用户
- 模块化设计，易于扩展

## 九、技术亮点

### 9.1 MediaPipe 新 API 适配
成功迁移至 MediaPipe 0.10.32 的 tasks API，解决了旧版本下架问题，确保系统长期可用。

### 9.2 实时动作评分
基于关键点角度计算，实现毫秒级动作质量评估，为患者提供即时反馈。

### 9.3 训练计划系统
医生可为患者制定个性化训练计划，系统自动跟踪完成进度，提升康复效果。

### 9.4 数据可视化
使用 Matplotlib 生成多维度统计图表，帮助患者和医生直观了解康复进展。

### 9.5 界面动态刷新
训练结束后自动刷新主界面，实时更新训练计划进度，提升用户体验。

## 十、未来扩展方向

### 10.1 功能扩展
- 增加更多康复动作类型
- 支持自定义动作标准
- 添加训练视频回放功能
- 实现远程医疗指导

### 10.2 技术优化
- 优化姿态检测算法精度
- 支持多人同时训练
- 添加云端数据同步
- 移动端适配

### 10.3 数据分析
- 机器学习预测康复效果
- 智能推荐训练计划
- 异常动作预警
- 康复报告自动生成
