import cv2
import mediapipe as mp
import math

def is_index_finger_extended(landmarks):
    # Define landmark indices
    FINGER_TIPS = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
    FINGER_BASES = [5, 9, 13, 17]  # Corresponding bases
    
    # Calculate distances for all fingers
    distances = []
    for tip, base in zip(FINGER_TIPS, FINGER_BASES):
        dx = landmarks[tip].x - landmarks[base].x
        dy = landmarks[tip].y - landmarks[base].y
        dz = landmarks[tip].z - landmarks[base].z
        distance = math.sqrt(dx**2 + dy**2 + dz**2)
        distances.append(distance)

    # Calculate hand size using wrist (0) and middle finger base (9)
    wrist = landmarks[0]
    middle_base = landmarks[9]
    hand_size = math.sqrt((wrist.x - middle_base.x) ** 2 + (wrist.y - middle_base.y) ** 2)

    # Dynamically adjust the extension threshold based on hand size
    EXTENSION_THRESHOLD = hand_size * 0.75  # Adjust factor as needed

    # Check if the index finger is extended and others are not
    index_extended = distances[0] > EXTENSION_THRESHOLD
    others_not_extended = all(dist <= EXTENSION_THRESHOLD * 0.8 for dist in distances[1:])  # Slight tolerance

    if index_extended and others_not_extended:
        print("finger detected")
    else:
        print("no finger detected")
    
    return index_extended and others_not_extended


def get_finger_direction(landmarks):
    # Extract landmarks for index finger tip and base
    index_tip = landmarks[8]
    index_base = landmarks[5]
    
    # Calculate horizontal (dx) and vertical (dy) movements
    dx = index_tip.x - index_base.x
    dy = index_tip.y - index_base.y
    
    # Define a threshold for movement magnitude
    movement_threshold = 0.05  # Adjust this value as needed
    
    # Calculate the magnitude of movement
    magnitude = math.sqrt(dx**2 + dy**2)
    
    # Ignore small movements
    if magnitude < movement_threshold:
        return None
    
    # Calculate angle in degrees (-180 to 180)
    angle = math.degrees(math.atan2(dy, dx))
    
    # Determine direction based on angle ranges
    if -30 <= angle <= 30:  # Right: horizontal movement to the right
        return "right"
    elif 30 < angle <= 150:  # Down: large downward angle
        return "down"
    elif -150 <= angle < -30:  # Up: large upward angle
        return "up"
    elif -180 <= angle < -135 or 135 < angle <= 180:  # Left: horizontal movement to the left
        return "left"
    else:
        return "neutral"

# Initialisiere MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Starte Webcam
cap = cv2.VideoCapture(0)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break
    
    frame = cv2.flip(frame, 1)  # Spiegeln für eine natürliche Anzeige
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)
    
    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            if is_index_finger_extended(hand_landmarks.landmark):
                direction = get_finger_direction(hand_landmarks.landmark)
                if direction:
                    cv2.putText(frame, f"Zeigefinger: {direction}", (50, 50), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
    
    cv2.imshow("Hand Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

