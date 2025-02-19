import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Calculate the angle between three points
def calculate_angle(a, b, c):
    a = np.array([a.x, a.y])  # Point A (MCP)
    b = np.array([b.x, b.y])  # Point B (PIP)
    c = np.array([c.x, c.y])  # Point C (TIP)
cam
    ba = a - b
    bc = c - b

    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))  # Compute arccosine
    return np.degrees(angle)  # Convert angle to degrees

# Determine finger status
def fingers_up(hand_landmarks):
    lm = hand_landmarks.landmark
    fingers = [0, 0, 0, 0, 0]  # Thumb to pinky

    # Thumb: Check if it's pointing upwards
    thumb_angle = calculate_angle(lm[mp_hands.HandLandmark.WRIST], 
                                  lm[mp_hands.HandLandmark.THUMB_CMC], 
                                  lm[mp_hands.HandLandmark.THUMB_TIP])
    fingers[0] = 1 if thumb_angle > 140 else 0  # Thumb must be extended enough

    # Index finger
    index_angle = calculate_angle(lm[mp_hands.HandLandmark.INDEX_FINGER_MCP], 
                                  lm[mp_hands.HandLandmark.INDEX_FINGER_PIP], 
                                  lm[mp_hands.HandLandmark.INDEX_FINGER_TIP])
    fingers[1] = 1 if index_angle > 160 else 0

    # Middle finger
    middle_angle = calculate_angle(lm[mp_hands.HandLandmark.MIDDLE_FINGER_MCP], 
                                   lm[mp_hands.HandLandmark.MIDDLE_FINGER_PIP], 
                                   lm[mp_hands.HandLandmark.MIDDLE_FINGER_TIP])
    fingers[2] = 1 if middle_angle > 160 else 0

    # Ring finger
    ring_angle = calculate_angle(lm[mp_hands.HandLandmark.RING_FINGER_MCP], 
                                 lm[mp_hands.HandLandmark.RING_FINGER_PIP], 
                                 lm[mp_hands.HandLandmark.RING_FINGER_TIP])
    fingers[3] = 1 if ring_angle > 160 else 0  # Consider ring finger for better accuracy

    # Pinky finger
    pinky_angle = calculate_angle(lm[mp_hands.HandLandmark.PINKY_MCP], 
                                  lm[mp_hands.HandLandmark.PINKY_PIP], 
                                  lm[mp_hands.HandLandmark.PINKY_TIP])
    fingers[4] = 1 if pinky_angle > 160 else 0

    return fingers

# Start webcam
cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)  # Flip for natural control
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            fingers = fingers_up(hand_landmarks)

            # Only allow specific gestures
            if fingers == [1, 0, 0, 0, 0]:      # Thumbs up
                mode = "Mode 1"
            elif fingers == [1, 1, 0, 0, 0]:   # Thumb + index finger
                mode = "Mode 2✌️"
            elif fingers == [1, 1, 1, 0, 0]:   # Thumb + index + middle finger, with ring & pinky closed
                mode = "Mode 3"
            else:
                mode = "None"  # If any other gesture is shown

            # Display the recognized gesture
            cv2.putText(frame, mode, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

    cv2.imshow("Hand Gesture Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
