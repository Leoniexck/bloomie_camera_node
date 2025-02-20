# # #!/usr/bin/env python3
# import cv2
# import mediapipe as mp
# import numpy as np
# import rospy
# from std_msgs.msg import String

# # Initialize ROS node
# rospy.init_node('hand_gesture_publisher', anonymous=True)
# pub = rospy.Publisher('hand_gesture_mode', String, queue_size=10)

# # Initialize MediaPipe
# mp_hands = mp.solutions.hands
# mp_drawing = mp.solutions.drawing_utils
# hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# def calculate_angle(a, b, c):
#     a = np.array([a.x, a.y])
#     b = np.array([b.x, b.y])
#     c = np.array([c.x, c.y])
#     ba = a - b
#     bc = c - b
#     cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
#     angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
#     return np.degrees(angle)

# def fingers_up(hand_landmarks):
#     lm = hand_landmarks.landmark
#     fingers = [0, 0, 0, 0, 0]
#     fingers[0] = 1 if calculate_angle(lm[mp_hands.HandLandmark.WRIST], 
#                                       lm[mp_hands.HandLandmark.THUMB_CMC], 
#                                       lm[mp_hands.HandLandmark.THUMB_TIP]) > 140 else 0
#     fingers[1] = 1 if calculate_angle(lm[mp_hands.HandLandmark.INDEX_FINGER_MCP], 
#                                       lm[mp_hands.HandLandmark.INDEX_FINGER_PIP], 
#                                       lm[mp_hands.HandLandmark.INDEX_FINGER_TIP]) > 160 else 0
#     fingers[2] = 1 if calculate_angle(lm[mp_hands.HandLandmark.MIDDLE_FINGER_MCP], 
#                                       lm[mp_hands.HandLandmark.MIDDLE_FINGER_PIP], 
#                                       lm[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]) > 160 else 0
#     fingers[3] = 1 if calculate_angle(lm[mp_hands.HandLandmark.RING_FINGER_MCP], 
#                                       lm[mp_hands.HandLandmark.RING_FINGER_PIP], 
#                                       lm[mp_hands.HandLandmark.RING_FINGER_TIP]) > 160 else 0
#     fingers[4] = 1 if calculate_angle(lm[mp_hands.HandLandmark.PINKY_MCP], 
#                                       lm[mp_hands.HandLandmark.PINKY_PIP], 
#                                       lm[mp_hands.HandLandmark.PINKY_TIP]) > 160 else 0
#     return fingers

# cap = cv2.VideoCapture(0)
# while cap.isOpened() and not rospy.is_shutdown():
#     ret, frame = cap.read()
#     if not ret:
#         break
#     frame = cv2.flip(frame, 1)
#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     results = hands.process(rgb_frame)
#     mode = "None"

#     if results.multi_hand_landmarks:
#         for hand_landmarks in results.multi_hand_landmarks:
#             mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
#             fingers = fingers_up(hand_landmarks)
#             if fingers == [1, 0, 0, 0, 0]:
#                 mode = "Mode 1"
#             elif fingers == [1, 1, 0, 0, 0]:
#                 mode = "Mode 2"
#             elif fingers == [1, 1, 1, 0, 0]:
#                 mode = "Mode 3"
            
#             rospy.loginfo(f"Publishing: {mode}")
#             pub.publish(mode)

#     cv2.putText(frame, mode, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
#     cv2.imshow("Hand Gesture Recognition", frame)

#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# cap.release()
# cv2.destroyAllWindows()


import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

def calculate_angle(a, b, c):
    a = np.array([a.x, a.y])
    b = np.array([b.x, b.y])
    c = np.array([c.x, c.y])
    ba = a - b
    bc = c - b
    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
    return np.degrees(angle)

def fingers_up(hand_landmarks):
    lm = hand_landmarks.landmark
    fingers = [0, 0, 0, 0, 0]
    fingers[0] = 1 if calculate_angle(lm[mp_hands.HandLandmark.WRIST], 
                                      lm[mp_hands.HandLandmark.THUMB_CMC], 
                                      lm[mp_hands.HandLandmark.THUMB_TIP]) > 140 else 0
    fingers[1] = 1 if calculate_angle(lm[mp_hands.HandLandmark.INDEX_FINGER_MCP], 
                                      lm[mp_hands.HandLandmark.INDEX_FINGER_PIP], 
                                      lm[mp_hands.HandLandmark.INDEX_FINGER_TIP]) > 160 else 0
    fingers[2] = 1 if calculate_angle(lm[mp_hands.HandLandmark.MIDDLE_FINGER_MCP], 
                                      lm[mp_hands.HandLandmark.MIDDLE_FINGER_PIP], 
                                      lm[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]) > 160 else 0
    fingers[3] = 1 if calculate_angle(lm[mp_hands.HandLandmark.RING_FINGER_MCP], 
                                      lm[mp_hands.HandLandmark.RING_FINGER_PIP], 
                                      lm[mp_hands.HandLandmark.RING_FINGER_TIP]) > 160 else 0
    fingers[4] = 1 if calculate_angle(lm[mp_hands.HandLandmark.PINKY_MCP], 
                                      lm[mp_hands.HandLandmark.PINKY_PIP], 
                                      lm[mp_hands.HandLandmark.PINKY_TIP]) > 160 else 0
    return fingers

def process_frame(frame):
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)
    mode = "None"

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers = fingers_up(hand_landmarks)
            
            # Detect modes based on finger positions
            if fingers == [1, 1, 0, 0, 0]:
                mode = "Mode Light"
            elif fingers == [1, 1, 1, 0, 0]:
                mode = "Mode Gesture"
            elif fingers == [0, 1, 1, 1, 1]:
                mode = "Mode Follow"

            # Display detected mode on the frame
            cv2.putText(frame, f"Detected Mode: {mode}", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), thickness=2)

    return frame, mode

