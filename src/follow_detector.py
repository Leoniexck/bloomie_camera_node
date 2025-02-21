import cv2
import mediapipe as mp
import rospy
import time
from std_msgs.msg import Int32MultiArray

# Initialize Mediapipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

class FollowDetector:
    def __init__(self):
        """Initialize the Follow Detector with ROS and Mediapipe."""
        self.hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.7)
        self.pub = rospy.Publisher('/hand_direction', Int32MultiArray, queue_size=10)
        self.last_known_inside = None
        self.tolerance_radius = 50

    def is_inside_tolerance(self, midpoint, hand_pos):
        """Checks if the hand is inside the tolerance box"""
        x_mid, y_mid = midpoint
        x_hand, y_hand = hand_pos

        return (x_mid - self.tolerance_radius < x_hand < x_mid + self.tolerance_radius) and \
               (y_mid - self.tolerance_radius < y_hand < y_mid + self.tolerance_radius)

    def calculate_displacement(self, last_pos, current_pos):
        """Calculates direction vector [Δx, Δy] from last known position inside tolerance area"""
        if last_pos is None:
            return [0, 0]  # No movement detected

        x_last, y_last = last_pos
        x_curr, y_curr = current_pos

        return [x_curr - x_last, y_curr - y_last]

    def detect_follow(self, frame):
        """Detects hand position for tracking."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, _ = frame.shape
        cam_midpoint = (w // 2, h // 2)

        # Draw tolerance area
        cv2.circle(frame, cam_midpoint, 5, (255, 255, 255), -1)
        cv2.rectangle(frame,
                      (cam_midpoint[0] - self.tolerance_radius, cam_midpoint[1] - self.tolerance_radius),
                      (cam_midpoint[0] + self.tolerance_radius, cam_midpoint[1] + self.tolerance_radius),
                      (255, 255, 255), 1)

        results = self.hands.process(rgb_frame)

        movement_vector = [0, 0]
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Get middle finger MCP joint position
                middle_finger = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
                middle_finger_x = int(middle_finger.x * w)
                middle_finger_y = int(middle_finger.y * h)
                hand_position = (middle_finger_x, middle_finger_y)

                # Draw detected hand position
                cv2.circle(frame, hand_position, 10, (0, 0, 255), -1)

                # Check if inside tolerance area
                if self.is_inside_tolerance(cam_midpoint, hand_position):
                    self.last_known_inside = hand_position
                    movement_vector = [0, 0]
                else:
                    movement_vector = self.calculate_displacement(self.last_known_inside, hand_position)

                rospy.loginfo(f"Publishing Hand Movement: {movement_vector}")
                direction_msg = Int32MultiArray()
                direction_msg.data = movement_vector
                self.pub.publish(direction_msg)

        return frame, movement_vector
