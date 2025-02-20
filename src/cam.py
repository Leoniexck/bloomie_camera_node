# import cv2
# import mediapipe as mp
# import math
# import rospy
# import threading
# from std_msgs.msg import String

# # Initialize ROS
# rospy.init_node('hand_publisher', anonymous=True)
# handPub = rospy.Publisher('/hand_direction', String, queue_size=10)
# rate = rospy.Rate(20)  # 20 Hz

# # Initialize MediaPipe Hands
# mp_hands = mp.solutions.hands
# mp_draw = mp.solutions.drawing_utils
# hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# # Start the camera
# cap = cv2.VideoCapture(0)
# if not cap.isOpened():
#     rospy.logerr("Error: Could not open camera!")
#     exit(1)

# # Global variable for hand direction
# hand_direction = "None"
# hand_direction_lock = threading.Lock()

# # def is_fist(landmarks):
# #     # Detects if the hand is making a fist
# #     thumb_tip = landmarks[4]
# #     index_tip = landmarks[8]
# #     middle_tip = landmarks[12]
# #     ring_tip = landmarks[16]
# #     pinky_tip = landmarks[20]

# #     thumb_index_dist = math.dist([thumb_tip.x, thumb_tip.y], [index_tip.x, index_tip.y])
# #     index_middle_dist = math.dist([index_tip.x, index_tip.y], [middle_tip.x, middle_tip.y])
# #     middle_ring_dist = math.dist([middle_tip.x, middle_tip.y], [ring_tip.x, ring_tip.y])
# #     ring_pinky_dist = math.dist([ring_tip.x, ring_tip.y], [pinky_tip.x, pinky_tip.y])

# #     return all(dist < 0.1 for dist in [thumb_index_dist, index_middle_dist, middle_ring_dist, ring_pinky_dist])

# def is_index_finger_extended(landmarks):
#     # Detects if the index finger is extended
#     FINGER_TIPS = [8, 12, 16, 20]
#     FINGER_BASES = [5, 9, 13, 17]
    
#     distances = [math.dist(
#         [landmarks[tip].x, landmarks[tip].y],
#         [landmarks[base].x, landmarks[base].y]
#     ) for tip, base in zip(FINGER_TIPS, FINGER_BASES)]

#     hand_size = math.dist([landmarks[0].x, landmarks[0].y], [landmarks[9].x, landmarks[9].y])
#     EXTENSION_THRESHOLD = hand_size * 0.75

#     index_extended = distances[0] > EXTENSION_THRESHOLD
#     others_not_extended = all(dist <= EXTENSION_THRESHOLD * 0.8 for dist in distances[1:])

#     return index_extended and others_not_extended

# def get_finger_direction(landmarks):
#     index_tip = landmarks[8]
#     index_base = landmarks[5]

#     dx = index_tip.x - index_base.x
#     dy = index_tip.y - index_base.y

#     angle = math.degrees(math.atan2(dy, dx))  # Calculate the angle (-180° to 180°)

#     # Split directions symmetrically
#     if -45 <= angle <= 45:
#         return "right"
#     elif 45 < angle <= 135:
#         return "down"
#     elif -135 <= angle < -45:
#         return "up"
#     else:  # -180 to -135 or 135 to 180
#         return "left"

# def process_frame():
#     # Processes camera frames and detects hand gestures
#     global hand_direction
#     while cap.isOpened():
#         success, frame = cap.read()
#         if not success:
#             break
        
#         frame = cv2.flip(frame, 1)
#         rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         result = hands.process(rgb_frame)

#         if result.multi_hand_landmarks:
#             for hand_landmarks in result.multi_hand_landmarks:
#                 if is_index_finger_extended(hand_landmarks.landmark):
#                     hand_direction = get_finger_direction(hand_landmarks.landmark)
#                 else:
#                     rospy.logerr("No index finger detected")

#                 mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

#                 if hand_direction:
#                     cv2.putText(frame, f"Direction: {hand_direction}", (50, 50), 
#                                 cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

#         else:
#             hand_direction = "None"

#         cv2.imshow("Hand Tracking", frame)
#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

# def publish_hand_direction():
#     # Sends the detected hand direction as a ROS message
#     while not rospy.is_shutdown():
#         with hand_direction_lock:
#             msg = String()
#             msg.data = hand_direction
#             rospy.loginfo(f"Publishing: {msg.data}")
#             handPub.publish(msg)
#         rate.sleep()

# if __name__ == "__main__":
#     frame_thread = threading.Thread(target=process_frame, daemon=True)
#     frame_thread.start()

#     publish_thread = threading.Thread(target=publish_hand_direction, daemon=True)
#     publish_thread.start()

#     rospy.spin()

#     cap.release()
#     cv2.destroyAllWindows()

import cv2
import mediapipe as mp
import math

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

def is_index_finger_extended(landmarks):
    # Detects if the index finger is extended
    FINGER_TIPS = [8, 12, 16, 20]
    FINGER_BASES = [5, 9, 13, 17]
    
    distances = [math.dist(
        [landmarks[tip].x, landmarks[tip].y],
        [landmarks[base].x, landmarks[base].y]
    ) for tip, base in zip(FINGER_TIPS, FINGER_BASES)]

    hand_size = math.dist([landmarks[0].x, landmarks[0].y], [landmarks[9].x, landmarks[9].y])
    EXTENSION_THRESHOLD = hand_size * 0.75

    index_extended = distances[0] > EXTENSION_THRESHOLD
    others_not_extended = all(dist <= EXTENSION_THRESHOLD * 0.8 for dist in distances[1:])

    return index_extended and others_not_extended

def get_finger_direction(landmarks):
    # Calculate the direction of the index finger
    index_tip = landmarks[8]
    index_base = landmarks[5]

    dx = index_tip.x - index_base.x
    dy = index_tip.y - index_base.y

    angle = math.degrees(math.atan2(dy, dx))  # Calculate the angle (-180° to 180°)

    # Split directions symmetrically
    if -45 <= angle <= 45:
        return "right"
    elif 45 < angle <= 135:
        return "down"
    elif -135 <= angle < -45:
        return "up"
    else:  # -180 to -135 or 135 to 180
        return "left"

def process_hand_gesture(frame):
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)
    
    hand_direction = "None"

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            if is_index_finger_extended(hand_landmarks.landmark):
                hand_direction = get_finger_direction(hand_landmarks.landmark)
            else:
                hand_direction = "None"

            # Draw landmarks on the frame
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            if hand_direction:
                cv2.putText(frame, f"Direction: {hand_direction}", (50, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return frame, hand_direction

