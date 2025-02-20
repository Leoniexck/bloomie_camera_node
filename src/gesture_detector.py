import cv2
import mediapipe as mp
import math

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

class GestureDetector:
    def __init__(self):
        pass

    def detect_gesture(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb_frame)
        hand_direction = "None"

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                hand_direction = self.get_finger_direction(hand_landmarks.landmark)
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        return frame, hand_direction

    def get_finger_direction(self, landmarks):
        index_tip = landmarks[8]
        index_base = landmarks[5]

        dx = index_tip.x - index_base.x
        dy = index_tip.y - index_base.y

        angle = math.degrees(math.atan2(dy, dx))

        if -45 <= angle <= 45:
            return "right"
        elif 45 < angle <= 135:
            return "down"
        elif -135 <= angle < -45:
            return "up"
        else:
            return "left"
