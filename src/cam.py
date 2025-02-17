import cv2
import mediapipe as mp
import rospy
import time
from std_msgs.msg import String  # Use String message type instead of Float32MultiArray

# Initialize Mediapipe Hand Tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=True, max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

# Initialize Camera
cap = cv2.VideoCapture(0)

# Initialize ROS Node
rospy.init_node('hand_publisher', anonymous=True)
pub = rospy.Publisher('/hand_direction', String, queue_size=10)  # Use String instead of Float32MultiArray
rate = rospy.Rate(10)  # 10 Hz (ROS Rate)

def calculateDirection(pointA, pointB):
    direction = []  # Initialize an empty list
    
    # Determine vertical direction (up/down)
    if pointA.y < pointB.y:
        direction.append('up')
    elif pointA.y > pointB.y:
        direction.append('down')
    else:
        direction.append('neutral')  # If there's no vertical movement

    # Determine horizontal direction (left/right)
    if pointA.x < pointB.x:
        direction.append('right')
    elif pointA.x > pointB.x:
        direction.append('left')
    else:
        direction.append('neutral')  # If there's no horizontal movement

    return direction  # Returns an array like ['up', 'left']


while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Convert frame to RGB (MediaPipe requirement)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process frame with MediaPipe
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Extract index finger tip and wrist coordinates
            index_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]

            # Determine Hand Direction
            hand_direction = calculateDirection(index_finger_tip, wrist)

            # Convert normalized coordinates to pixel coordinates
            h, w, _ = frame.shape
            index_x_finger_tip = int(index_finger_tip.x * w)
            index_y_finger_tip = int(index_finger_tip.y * h)
            index_x_wrist = int(wrist.x * w)
            index_y_wrist = int(wrist.y * h)

            # Draw a circle on the index finger tip and wrist 
            cv2.circle(frame, (index_x_finger_tip, index_y_finger_tip), 10, (0, 0, 255), -1)
            cv2.circle(frame, (index_x_wrist, index_y_wrist), 10, (255, 0, 0), -1)
            
            # Publish Hand Direction to ROS (String message)
            direction_msg = String()
            direction_msg.data = hand_direction  # String message
            rospy.loginfo(f"Publishing Hand Direction: {direction_msg.data}")
            pub.publish(direction_msg)

    # Show the hand tracking output
    cv2.imshow('Hand Tracking', frame)

    time.sleep(0.5) 

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
