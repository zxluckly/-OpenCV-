import numpy as np
from collections import deque
from utils.constants import ACTION_STANDARDS, SCORE_WEIGHTS

class ActionAnalyzer:
    def __init__(self, action_type):
        self.action_type = action_type
        self.standard = ACTION_STANDARDS.get(action_type, {})
        self.angle_history = deque(maxlen=30)
        self.start_time = None
        self.action_duration = 0
        self.feedback_messages = []
    
    def analyze_frame(self, angles, timestamp):
        if not angles or not self.standard:
            return None
        
        self.feedback_messages = []
        
        if self.action_type == '抬手':
            return self._analyze_arm_raise(angles)
        elif self.action_type == '屈膝':
            return self._analyze_knee_bend(angles)
        elif self.action_type == '侧平举':
            return self._analyze_side_raise(angles)
        elif self.action_type == '下蹲':
            return self._analyze_squat(angles)
        
        return None
    
    def _analyze_arm_raise(self, angles):
        left_angle = angles.get('left_shoulder_raise', 0)
        right_angle = angles.get('right_shoulder_raise', 0)
        
        max_angle = max(left_angle, right_angle)
        self.angle_history.append(max_angle)
        
        angle_min = self.standard['angle_min']
        angle_max = self.standard['angle_max']
        
        if max_angle < angle_min:
            self.feedback_messages.append(f"手臂抬高角度不足，当前{max_angle:.0f}度，需达到{angle_min}度")
        elif max_angle > angle_max:
            self.feedback_messages.append("动作幅度过大，请适度控制")
        
        return {
            'current_angle': max_angle,
            'in_range': angle_min <= max_angle <= angle_max,
            'feedback': self.feedback_messages
        }
    
    def _analyze_knee_bend(self, angles):
        left_angle = angles.get('left_leg', 180)
        right_angle = angles.get('right_leg', 180)
        
        min_angle = min(left_angle, right_angle)
        self.angle_history.append(180 - min_angle)
        
        bend_angle = 180 - min_angle
        angle_min = self.standard['angle_min']
        
        if bend_angle < angle_min:
            self.feedback_messages.append(f"膝盖弯曲角度不足，当前{bend_angle:.0f}度，需达到{angle_min}度")
        
        return {
            'current_angle': bend_angle,
            'in_range': bend_angle >= angle_min,
            'feedback': self.feedback_messages
        }
    
    def _analyze_side_raise(self, angles):
        left_angle = angles.get('left_shoulder_raise', 0)
        right_angle = angles.get('right_shoulder_raise', 0)
        
        avg_angle = (left_angle + right_angle) / 2
        self.angle_history.append(avg_angle)
        
        angle_min = self.standard['angle_min']
        angle_max = self.standard['angle_max']
        
        if avg_angle < angle_min:
            self.feedback_messages.append(f"双臂未达到水平，当前{avg_angle:.0f}度")
        elif abs(left_angle - right_angle) > 15:
            self.feedback_messages.append("两侧手臂高度不一致，请保持平衡")
        
        return {
            'current_angle': avg_angle,
            'in_range': angle_min <= avg_angle <= angle_max,
            'feedback': self.feedback_messages
        }
    
    def _analyze_squat(self, angles):
        left_leg = angles.get('left_leg', 180)
        right_leg = angles.get('right_leg', 180)
        
        avg_angle = (left_leg + right_leg) / 2
        self.angle_history.append(180 - avg_angle)
        
        squat_angle = 180 - avg_angle
        angle_min = self.standard['angle_min']
        
        if squat_angle < angle_min:
            self.feedback_messages.append(f"下蹲深度不足，当前{squat_angle:.0f}度")
        
        return {
            'current_angle': squat_angle,
            'in_range': squat_angle >= angle_min,
            'feedback': self.feedback_messages
        }
    
    def calculate_score(self, duration):
        if len(self.angle_history) == 0:
            return 0
        
        angles = list(self.angle_history)
        angle_min = self.standard['angle_min']
        angle_max = self.standard['angle_max']
        
        angle_scores = []
        for angle in angles:
            if angle_min <= angle <= angle_max:
                angle_scores.append(100)
            else:
                diff = min(abs(angle - angle_min), abs(angle - angle_max))
                angle_scores.append(max(0, 100 - diff * 2))
        
        angle_accuracy = np.mean(angle_scores)
        
        range_of_motion = (max(angles) - min(angles)) / angle_max * 100
        range_of_motion = min(100, range_of_motion)
        
        if len(angles) > 1:
            diffs = np.diff(angles)
            smoothness = 100 - min(100, np.std(diffs) * 5)
        else:
            smoothness = 50
        
        duration_target = self.standard['duration_min']
        if duration >= duration_target:
            duration_score = 100
        else:
            duration_score = (duration / duration_target) * 100
        
        final_score = (
            angle_accuracy * SCORE_WEIGHTS['angle_accuracy'] +
            range_of_motion * SCORE_WEIGHTS['range_of_motion'] +
            smoothness * SCORE_WEIGHTS['smoothness'] +
            duration_score * SCORE_WEIGHTS['duration']
        )
        
        return min(100, max(0, final_score))
    
    def get_error_summary(self):
        if len(self.angle_history) == 0:
            return "未检测到有效动作"
        
        angles = list(self.angle_history)
        angle_min = self.standard['angle_min']
        angle_max = self.standard['angle_max']
        
        errors = []
        avg_angle = np.mean(angles)
        
        if avg_angle < angle_min:
            errors.append(f"动作幅度不足（平均{avg_angle:.0f}度，标准{angle_min}度以上）")
        
        if len(angles) > 1 and np.std(np.diff(angles)) > 10:
            errors.append("动作不够连贯流畅")
        
        return "; ".join(errors) if errors else "动作标准"
    
    def reset(self):
        self.angle_history.clear()
        self.feedback_messages = []
        self.start_time = None
        self.action_duration = 0
