import cv2
import mediapipe as mp
import rospy
import time
from std_msgs.msg import String
import threading

# Initialize Mediapipe Hand Tracking for detecting hands in the image
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.7)
mp_drawing = mp.solutions.drawing_utils  # To draw landmarks and connections on hand

# Initialize Camera using OpenCV
cap = cv2.VideoCapture(0)  # Access the first camera (0 means the default camera)

if not cap.isOpened():
    rospy.logerr("Fehler: Kamera konnte nicht geöffnet werden!")
    exit(1)  # Beende das Programm, falls die Kamera nicht geöffnet werden konnte

# Initialize ROS Node for publishing hand direction
rospy.init_node('hand_publisher', anonymous=True)
pub = rospy.Publisher('/hand_direction', String, queue_size=10)  # Publisher to send hand direction as String
rate = rospy.Rate(20)  # Set the rate to 20 Hz, controlling how fast messages are sent

# Global variable to store hand direction and a threading lock for synchronization
hand_direction = None
hand_direction_lock = threading.Lock()

# Function to calculate the direction of the hand movement based on two points
def calculateDirection(pointA, pointB):
    # Calculate the absolute distance between two points and determine the direction of movement
    directionX = abs(pointA.x - pointB.x)  # X axis distance
    directionY = abs(pointA.y - pointB.y)  # Y axis distance

    if directionX > directionY:  # More movement in X direction (left/right)
        return 'right' if pointA.x < pointB.x else 'left'  # Right if pointA is less than pointB, else Left
    elif directionY > directionX:  # More movement in Y direction (up/down)
        return 'up' if pointA.y < pointB.y else 'down'  # Up if pointA is less than pointB, else Down
    return 'none'  # If no significant movement, return 'none'

# Function to check if the hand is making a fist
def is_fist(hand_landmarks):
    # Get the landmarks for the fingertips of the hand
    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    ring_tip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
    pinky_tip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]

    # Calculate the distances between each pair of fingertips
    thumb_index_distance = ((thumb_tip.x - index_tip.x) ** 2 + (thumb_tip.y - index_tip.y) ** 2) ** 0.5
    index_middle_distance = ((index_tip.x - middle_tip.x) ** 2 + (index_tip.y - middle_tip.y) ** 2) ** 0.5
    middle_ring_distance = ((middle_tip.x - ring_tip.x) ** 2 + (middle_tip.y - ring_tip.y) ** 2) ** 0.5
    ring_pinky_distance = ((ring_tip.x - pinky_tip.x) ** 2 + (ring_tip.y - pinky_tip.y) ** 2) ** 0.5

    # Check if all the finger tips are very close to each other (i.e., fist gesture)
    if thumb_index_distance < 0.1 and index_middle_distance < 0.1 and middle_ring_distance < 0.1 and ring_pinky_distance < 0.1:
        return True  # Return True if a fist is detected
    return False  # Return False if it's not a fist

# Function to process each video frame and detect hand gestures
def process_frame():
    global hand_direction
    while cap.isOpened():
        ret, frame = cap.read()  # Read the frame from the camera
        if not ret:
            break  # If frame is not read correctly, exit the loop

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # Convert frame to RGB for Mediapipe processing
        results = hands.process(rgb_frame)  # Process the frame to detect hands

        # If any hands are detected, process them
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)  # Draw hand landmarks

                # Check if the hand is making a fist
                if is_fist(hand_landmarks):
                    hand_direction = 'Fist'  # If fist is detected, set direction to 'Fist'
                    cv2.putText(frame, "Fist", (100, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
                else:
                    # If not a fist, calculate the direction based on index finger tip and wrist
                    index_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
                    hand_direction = calculateDirection(index_finger_tip, wrist)  # Calculate direction

                # Display the direction (or fist) on the image
                if hand_direction:
                    direction_position = (100, 150)  # Position for text
                    if hand_direction == 'Fist':
                        cv2.putText(frame, "Fist", direction_position, cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
                    else:
                        # Visualize other directions (Up, Down, Left, Right)
                        if hand_direction == 'right':
                            cv2.putText(frame, "Right", direction_position, cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2, cv2.LINE_AA)
                        elif hand_direction == 'left':
                            cv2.putText(frame, "Left", direction_position, cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2, cv2.LINE_AA)
                        elif hand_direction == 'up':
                            cv2.putText(frame, "Up", direction_position, cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2, cv2.LINE_AA)
                        elif hand_direction == 'down':
                            cv2.putText(frame, "Down", direction_position, cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2, cv2.LINE_AA)

                    # Publish the hand direction (Fist or movement direction) to the ROS topic
                    direction_msg = String()  # Create a String message to publish the direction
                    direction_msg.data = hand_direction  # Set the direction in the message
                    rospy.loginfo(f"Publishing Hand Direction: {direction_msg.data}")  # Log the message
                    pub.publish(direction_msg)  # Publish the direction to the ROS topic

        else:
            hand_direction = None  # If no hand detected, reset the direction

        # Show the processed video frame
        cv2.imshow('Hand Tracking', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):  # Press 'q' to quit
            break

# Function to continuously publish the hand direction in ROS
def publish_hand_direction():
    while not rospy.is_shutdown():  # Loop until ROS is shut down
        if hand_direction is not None:
            with hand_direction_lock:  # Lock the hand_direction variable for safe access
                direction_msg = String()  # Create a String message to publish
                direction_msg.data = hand_direction  # Set the direction in the message
                rospy.loginfo(f"Publishing Hand Direction: {direction_msg.data}")  # Log the direction
                pub.publish(direction_msg)  # Publish the direction to the ROS topic
        rate.sleep()  # Sleep to maintain the 20 Hz publishing rate

# Main function to start the threads for frame processing and publishing hand direction
if __name__ == "__main__":
    # Start a thread for processing video frames and detecting hand gestures
    frame_thread = threading.Thread(target=process_frame)
    frame_thread.daemon = True  # Daemon thread will exit when the main program exits
    frame_thread.start()

    # Start a thread for publishing the hand direction
    publish_thread = threading.Thread(target=publish_hand_direction)
    publish_thread.daemon = True  # Daemon thread will exit when the main program exits
    publish_thread.start()

    rospy.spin()  # Keep the ROS event loop running
