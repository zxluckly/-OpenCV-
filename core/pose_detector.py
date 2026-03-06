import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np

class PoseDetector:
    def __init__(self):
        # 使用新的PoseLandmarker API
        base_options = python.BaseOptions(model_asset_buffer=self._get_default_model())
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            num_poses=1
        )
        self.detector = vision.PoseLandmarker.create_from_options(options)
        self.frame_timestamp_ms = 0
        
        # 保存关键点索引映射（与旧版本兼容）
        self.POSE_LANDMARKS = {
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
    
    def _get_default_model(self):
        """下载并返回默认的姿态检测模型"""
        import urllib.request
        import os
        
        model_path = 'pose_landmarker_lite.task'
        if not os.path.exists(model_path):
            url = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task'
            print(f"正在下载姿态检测模型...")
            urllib.request.urlretrieve(url, model_path)
            print("模型下载完成")
        
        with open(model_path, 'rb') as f:
            return f.read()
    
    def detect(self, frame):
        """检测姿态关键点"""
        # 转换为RGB并创建MediaPipe Image对象
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        
        # 检测姿态
        self.frame_timestamp_ms += 33  # 假设30fps
        results = self.detector.detect_for_video(mp_image, self.frame_timestamp_ms)
        
        return results
    
    def draw_landmarks(self, frame, results):
        """在图像上绘制关键点"""
        if not results.pose_landmarks:
            return frame
        
        # 获取图像尺寸
        h, w = frame.shape[:2]
        
        # 绘制关键点
        for pose_landmarks in results.pose_landmarks:
            # 绘制连接线
            connections = [
                (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),  # 上半身
                (11, 23), (12, 24), (23, 24),  # 躯干
                (23, 25), (25, 27), (24, 26), (26, 28)  # 下半身
            ]
            
            for connection in connections:
                start_idx, end_idx = connection
                if start_idx < len(pose_landmarks) and end_idx < len(pose_landmarks):
                    start = pose_landmarks[start_idx]
                    end = pose_landmarks[end_idx]
                    
                    start_point = (int(start.x * w), int(start.y * h))
                    end_point = (int(end.x * w), int(end.y * h))
                    
                    cv2.line(frame, start_point, end_point, (245, 66, 230), 2)
            
            # 绘制关键点
            for landmark in pose_landmarks:
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                cv2.circle(frame, (x, y), 3, (245, 117, 66), -1)
        
        return frame
    
    def get_landmarks(self, results):
        """获取关键点坐标"""
        if not results.pose_landmarks:
            return None
        
        # 只处理第一个检测到的姿态
        pose_landmarks = results.pose_landmarks[0]
        
        landmarks = {}
        for idx, landmark in enumerate(pose_landmarks):
            landmarks[idx] = {
                'x': landmark.x,
                'y': landmark.y,
                'z': landmark.z,
                'visibility': landmark.visibility
            }
        return landmarks
    
    def calculate_angle(self, point1, point2, point3):
        a = np.array([point1['x'], point1['y']])
        b = np.array([point2['x'], point2['y']])
        c = np.array([point3['x'], point3['y']])
        
        radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        
        if angle > 180.0:
            angle = 360 - angle
        
        return angle
    
    def get_key_angles(self, landmarks):
        """计算关键角度"""
        if not landmarks:
            return {}
        
        angles = {}
        
        try:
            # 左臂角度
            left_shoulder = landmarks[self.POSE_LANDMARKS['LEFT_SHOULDER']]
            left_elbow = landmarks[self.POSE_LANDMARKS['LEFT_ELBOW']]
            left_wrist = landmarks[self.POSE_LANDMARKS['LEFT_WRIST']]
            angles['left_arm'] = self.calculate_angle(left_shoulder, left_elbow, left_wrist)
            
            # 右臂角度
            right_shoulder = landmarks[self.POSE_LANDMARKS['RIGHT_SHOULDER']]
            right_elbow = landmarks[self.POSE_LANDMARKS['RIGHT_ELBOW']]
            right_wrist = landmarks[self.POSE_LANDMARKS['RIGHT_WRIST']]
            angles['right_arm'] = self.calculate_angle(right_shoulder, right_elbow, right_wrist)
            
            # 左腿角度
            left_hip = landmarks[self.POSE_LANDMARKS['LEFT_HIP']]
            left_knee = landmarks[self.POSE_LANDMARKS['LEFT_KNEE']]
            left_ankle = landmarks[self.POSE_LANDMARKS['LEFT_ANKLE']]
            angles['left_leg'] = self.calculate_angle(left_hip, left_knee, left_ankle)
            
            # 右腿角度
            right_hip = landmarks[self.POSE_LANDMARKS['RIGHT_HIP']]
            right_knee = landmarks[self.POSE_LANDMARKS['RIGHT_KNEE']]
            right_ankle = landmarks[self.POSE_LANDMARKS['RIGHT_ANKLE']]
            angles['right_leg'] = self.calculate_angle(right_hip, right_knee, right_ankle)
            
            # 肩部抬起角度
            angles['left_shoulder_raise'] = self.calculate_angle(
                left_hip, left_shoulder, left_elbow
            )
            angles['right_shoulder_raise'] = self.calculate_angle(
                right_hip, right_shoulder, right_elbow
            )
            
        except Exception as e:
            pass
        
        return angles
    
    def release(self):
        """释放资源"""
        self.detector.close()
