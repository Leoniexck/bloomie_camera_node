import cv2
import mediapipe as mp
import math
import rospy
import threading
from std_msgs.msg import String

# Initialisiere ROS
rospy.init_node('hand_publisher', anonymous=True)
handPub = rospy.Publisher('/hand_direction', String, queue_size=10)
rate = rospy.Rate(20)  # 20 Hz

# Initialisiere MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Globale Variablen
hand_direction = None
hand_direction_lock = threading.Lock()
mode_selected = False  # Flag, das anzeigt, ob der Modus ausgewählt wurde
mode = "None"  # Der aktuelle Modus

# Handgestenfunktionen (bereits definiert in deinem Code)

def is_fist(landmarks):
    """Erkennt, ob die Hand eine Faust bildet."""
    thumb_tip = landmarks[4]
    index_tip = landmarks[8]
    middle_tip = landmarks[12]
    ring_tip = landmarks[16]
    pinky_tip = landmarks[20]

    thumb_index_dist = math.dist([thumb_tip.x, thumb_tip.y], [index_tip.x, index_tip.y])
    index_middle_dist = math.dist([index_tip.x, index_tip.y], [middle_tip.x, middle_tip.y])
    middle_ring_dist = math.dist([middle_tip.x, middle_tip.y], [ring_tip.x, ring_tip.y])
    ring_pinky_dist = math.dist([ring_tip.x, ring_tip.y], [pinky_tip.x, pinky_tip.y])

    return all(dist < 0.1 for dist in [thumb_index_dist, index_middle_dist, middle_ring_dist, ring_pinky_dist])

def fingers_up(hand_landmarks):
    """Ermittelt den Status der Finger (ob sie gestreckt sind)."""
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

def select_mode(hand_landmarks):
    """Ermittelt den Modus basierend auf der Handgeste."""
    fingers = fingers_up(hand_landmarks)
    global mode_selected, mode

    if fingers == [1, 0, 0, 0, 0]:      # Thumbs up
        mode = "Mode 1"
        mode_selected = True
    elif fingers == [1, 1, 0, 0, 0]:   # Thumbs + Index
        mode = "Mode 2"
        mode_selected = True
    elif fingers == [1, 1, 1, 0, 0]:   # Thumbs + Index + Middle
        mode = "Mode 3"
        mode_selected = True
    else:
        mode = "None"  # Kein Modus ausgewählt

def process_hand_gestures(frame):
    """Verarbeitet Handgesten, wenn der Modus ausgewählt wurde."""
    global hand_direction
    # Wandelt das Bild in RGB um und führt die Handverarbeitung durch
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            # Nur Handgesten verarbeiten, wenn der Modus ausgewählt wurde
            if mode_selected:
                if is_fist(hand_landmarks.landmark):
                    hand_direction = "Fist"
                elif is_index_finger_extended(hand_landmarks.landmark):
                    hand_direction = get_finger_direction(hand_landmarks.landmark)
                else:
                    rospy.logerr("No index finger")

            # Zeichnet die Handlandmarken
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Zeigt die erkannte Richtung an
            if hand_direction:
                cv2.putText(frame, f"Direction: {hand_direction}", (50, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return frame  # Gibt das verarbeitete Bild zurück

def publish_hand_direction():
    """Sendet die erkannte Handrichtung als ROS-Nachricht."""
    while not rospy.is_shutdown():
        if hand_direction is not None:
            with hand_direction_lock:
                msg = String()
                msg.data = hand_direction
                rospy.loginfo(f"Publishing: {msg.data}")
                handPub.publish(msg)
        rate.sleep()

if __name__ == "__main__":
    # Starten der Kamera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        rospy.logerr("Fehler: Kamera konnte nicht geöffnet werden!")
        exit(1)

    try:
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)  # Bild spiegeln

            # Zuerst den Modus wählen
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb_frame)

            if result.multi_hand_landmarks:
                for hand_landmarks in result.multi_hand_landmarks:
                    select_mode(hand_landmarks)
                    if mode_selected:
                        break  # Sobald ein Modus ausgewählt wurde, brechen wir ab

            # Wenn der Modus ausgewählt wurde, Handgesten verarbeiten
            if mode_selected:
                frame = process_hand_gestures(frame)

            # Zeige den Modus an
            cv2.putText(frame, f"Mode: {mode}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # Zeige das verarbeitete Bild an
            cv2.imshow("Hand Gesture Recognition", frame)

            # Breche ab, wenn 'q' gedrückt wird
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        rospy.spin()  # ROS läuft weiter, bis es gestoppt wird

    except KeyboardInterrupt:
        rospy.loginfo("Shutting down...")

    finally:
        cap.release()
        cv2.destroyAllWindows()


