import cv2
import mediapipe as mp
import math
import numpy as np

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

class GestureDetector:
    def __init__(self):
        self.last_gesture = None
        self.gesture_stable_count = 0
        self.stability_threshold = 3  # Number of consistent frames required

    def detect_gesture(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb_frame)
        hand_direction = "None"

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                hand_direction = self.get_finger_direction(hand_landmarks.landmark)
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        # Stabilize gesture detection
        if hand_direction == self.last_gesture:
            self.gesture_stable_count += 1
        else:
            self.gesture_stable_count = 0

        self.last_gesture = hand_direction

        if self.gesture_stable_count >= self.stability_threshold:
            return frame, hand_direction  # Confirmed gesture
        else:
            return frame, "None"  # No stable gesture yet

    def get_finger_direction(self, landmarks):
        # Get key points
        wrist = landmarks[0]
        index_tip = landmarks[8]
        index_base = landmarks[5]

        # Calculate vectors
        dx = index_tip.x - index_base.x
        dy = index_tip.y - index_base.y
        dz = index_tip.z - index_base.z

        # Calculate angle in 3D space
        angle_xy = math.degrees(math.atan2(dy, dx))
        angle_z = math.degrees(math.atan2(dz, math.sqrt(dx**2 + dy**2)))

        # Refined thresholds for gestures
        if -20 <= angle_xy <= 20 and abs(angle_z) < 30:
            return "right"
        elif 70 <= angle_xy <= 110 and dz > 0:  # Forward movement
            return "down"
        elif -110 <= angle_xy <= -70 and dz < 0:  # Backward movement
            return "up"
        elif angle_xy >= 160 or angle_xy <= -160:
            return "left"
        
        # Front or Back detection using z-axis
        if dz < -0.1:  # Finger pointing toward the camera
            return "front"
        elif dz > 0.1:  # Finger pointing away from the camera
            return "back"

        return "None"
