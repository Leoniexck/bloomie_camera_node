import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

class ModeDetector:
    def __init__(self):
        pass

    def detect_mode(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb_frame)
        mode = "None"

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                # Define Mode detection logic based on hand positions/finger configuration
                mode = self.detect_hand_mode(hand_landmarks)

        return frame, mode
    
    def detect_hand_mode(self, hand_landmarks):
        fingers = self.fingers_up(hand_landmarks)
        
        if fingers == [1, 0, 0, 0, 1]:
            return "Mode Follow"
        elif fingers == [1, 1, 1, 0, 0]:
            return "Mode Gesture"
        elif fingers == [0, 1, 1, 1, 1]:
            return "Mode Posture"
        elif fingers == [0, 1, 0, 0, 1]:
            return "Mode Light"

        return "None"
    
    def fingers_up(self, hand_landmarks):
        lm = hand_landmarks.landmark
        fingers = [0, 0, 0, 0, 0]
        fingers[0] = 1 if self.calculate_angle(lm[mp_hands.HandLandmark.WRIST], 
                                                lm[mp_hands.HandLandmark.THUMB_CMC], 
                                                lm[mp_hands.HandLandmark.THUMB_TIP]) > 140 else 0
        fingers[1] = 1 if self.calculate_angle(lm[mp_hands.HandLandmark.INDEX_FINGER_MCP], 
                                                lm[mp_hands.HandLandmark.INDEX_FINGER_PIP], 
                                                lm[mp_hands.HandLandmark.INDEX_FINGER_TIP]) > 160 else 0
        fingers[2] = 1 if self.calculate_angle(lm[mp_hands.HandLandmark.MIDDLE_FINGER_MCP], 
                                                lm[mp_hands.HandLandmark.MIDDLE_FINGER_PIP], 
                                                lm[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]) > 160 else 0
        fingers[3] = 1 if self.calculate_angle(lm[mp_hands.HandLandmark.RING_FINGER_MCP], 
                                                lm[mp_hands.HandLandmark.RING_FINGER_PIP], 
                                                lm[mp_hands.HandLandmark.RING_FINGER_TIP]) > 160 else 0
        fingers[4] = 1 if self.calculate_angle(lm[mp_hands.HandLandmark.PINKY_MCP], 
                                                lm[mp_hands.HandLandmark.PINKY_PIP], 
                                                lm[mp_hands.HandLandmark.PINKY_TIP]) > 160 else 0
        return fingers

    def calculate_angle(self, a, b, c):
        a = [a.x, a.y]
        b = [b.x, b.y]
        c = [c.x, c.y]
        
        ba = [a[0] - b[0], a[1] - b[1]]
        bc = [c[0] - b[0], c[1] - b[1]]
        
        cosine_angle = (ba[0] * bc[0] + ba[1] * bc[1]) / (self.vector_magnitude(ba) * self.vector_magnitude(bc))
        angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
        return np.degrees(angle)
    
    def vector_magnitude(self, vector):
        return np.sqrt(vector[0]**2 + vector[1]**2)
