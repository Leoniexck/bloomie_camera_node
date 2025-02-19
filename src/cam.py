import cv2
import mediapipe as mp
import rospy
import time
from std_msgs.msg import String

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils

cam = cv2.VideoCapture(0)

rospy.init_node('hand_publisher', anonymous=True)
pub = rospy.Publisher('/hand_direction', String, queue_size=10)
rate = rospy.Rate(10)

last_known_inside = None
tolerance_radius = 50

def is_inside_tolerance(midpoint, hand_pos, tolerance=tolerance_radius):
    #Checks if the hand is inside the tolerance box
    x_mid, y_mid = midpoint
    x_hand, y_hand = hand_pos

    return (x_mid - tolerance < x_hand < x_mid + tolerance) and \
           (y_mid - tolerance < y_hand < y_mid + tolerance)

def calculateDisplacement(last_pos, current_pos):
    #calculates dircetion vector [Δx, Δy] from last known position inside tolerance area
    if last_pos is None:
        return [0, 0] 

    x_last, y_last = last_pos
    x_curr, y_curr = current_pos

    return [x_curr - x_last, y_curr - y_last]

while cam.isOpened():
    ret, frame = cam.read()
    if not ret:
        break
    
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    h, w, _ = frame.shape
    cam_midpoint = (w // 2, h // 2)

    #draw midpoint and tolerance area around it (r=50)
    cv2.circle(frame, cam_midpoint, 5, (255, 255, 255), -1)

    cv2.rectangle(frame, 
                  (cam_midpoint[0] - tolerance_radius, cam_midpoint[1] - tolerance_radius), 
                  (cam_midpoint[0] + tolerance_radius, cam_midpoint[1] + tolerance_radius), 
                  (255, 255, 255), 1)

    
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Get middle finger MCP joint position
            middle_finger = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]

            # Convert normalized coordinates to pixel coordinates
            middle_finger_x = int(middle_finger.x * w)
            middle_finger_y = int(middle_finger.y * h)
            hand_position = (middle_finger_x, middle_finger_y)

            # Draw a circle on the middle finger joint (hand position)
            cv2.circle(frame, hand_position, 10, (0, 0, 255), -1)

            # Check if the hand is inside the tolerance zone
            if is_inside_tolerance(cam_midpoint, hand_position):
                last_known_inside = hand_position  # Update last known position
                movement_vector = [0, 0]  # No movement
            else:
                # Calculate movement vector [Δx, Δy]
                movement_vector = calculateDisplacement(last_known_inside, hand_position)

            print(f"Movement Vector: {movement_vector}")

            # Send the movement vector as a string to the ROS topic
            direction_msg = String()
            direction_msg.data = str(movement_vector)  # Convert list to string
            rospy.loginfo(f"Publishing Hand Movement: {direction_msg.data}")
            pub.publish(direction_msg)

    # Show the hand tracking output
    cv2.imshow('Hand Tracking', frame)

    time.sleep(0.1)  # Reduced delay for smoother tracking

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cam.release()
cv2.destroyAllWindows()
