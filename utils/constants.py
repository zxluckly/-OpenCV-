ACTION_STANDARDS = {
    '抬手': {
        'description': '单臂上举至水平线以上',
        'angle_min': 80,
        'angle_max': 180,
        'duration_min': 2.0,
        'key_points': ['shoulder', 'elbow', 'wrist']
    },
    '屈膝': {
        'description': '单腿屈膝至大于45度',
        'angle_min': 45,
        'angle_max': 120,
        'duration_min': 2.0,
        'key_points': ['hip', 'knee', 'ankle']
    },
    '侧平举': {
        'description': '双臂侧平举至肩部水平',
        'angle_min': 75,
        'angle_max': 105,
        'duration_min': 3.0,
        'key_points': ['shoulder', 'elbow', 'wrist']
    },
    '下蹲': {
        'description': '膝盖弯曲下蹲',
        'angle_min': 60,
        'angle_max': 120,
        'duration_min': 2.5,
        'key_points': ['hip', 'knee', 'ankle']
    }
}

SCORE_WEIGHTS = {
    'angle_accuracy': 0.4,
    'range_of_motion': 0.3,
    'smoothness': 0.2,
    'duration': 0.1
}

USER_ROLES = {
    'patient': '患者',
    'doctor': '医生'
}
