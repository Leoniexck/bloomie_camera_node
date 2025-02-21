#!/usr/bin/env python3
import cv2
import rospy
from std_msgs.msg import String
from std_msgs.msg import Bool
import time
from mode_detector import ModeDetector
from gesture_detector import GestureDetector

# Initialize ROS
rospy.init_node('gesture_control', anonymous=True)
modePub = rospy.Publisher('mode_selection', String, queue_size=10)
gesturePub = rospy.Publisher('gesture_selection', String, queue_size=10)
lightPub = rospy.Publisher('light_selection', Bool, queue_size=10)
posturePub = rospy.Publisher('posture_selection', Bool, queue_size=10)

# Initialize Camera
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    rospy.logerr("Error: Could not open camera!")
    exit(1)

# Initialize the detectors
mode_detector = ModeDetector()
gesture_detector = GestureDetector()

# State variables
current_mode = "None"
last_mode = "None"
gesture = "None"
last_mode_time = time.time()
mode_active = False
lightOn = False
posture = False

def main():
    global current_mode, last_mode, last_mode_time, mode_active, gesture, lightOn, posture

    while not rospy.is_shutdown():
        ret, frame = cap.read()
        if not ret:
            rospy.logerr("Failed to read from camera.")
            break

        # Always run ModeDetector
        processed_frame, detected_mode = mode_detector.detect_mode(frame)

        # Mode switching logic: Toggle mode on/off with the same gesture
        if detected_mode != "None" and (time.time() - last_mode_time) >= 3:
            if detected_mode == current_mode:
                # Deactivate current mode
                rospy.loginfo(f"Mode '{current_mode}' deactivated.")
                modePub.publish("None")
                current_mode = "None"
                mode_active = False
            elif current_mode == "None":
                # Activate new mode
                rospy.loginfo(f"Mode activated: {detected_mode}")
                modePub.publish(detected_mode)
                current_mode = detected_mode
                mode_active = True

            last_mode_time = time.time()

        # Run GestureDetector only if a specific mode is active
        if mode_active and current_mode == "Mode Gesture":
            processed_frame, gesture = gesture_detector.detect_gesture(frame)
            gesturePub.publish(gesture)
            rospy.loginfo(f"Gesture detected: {gesture}")

        # Run GestureDetector only if a specific mode is active
        if mode_active and current_mode == "Mode Light":
            lightOn = not lightOn
            lightPub.publish(lightOn)
            rospy.loginfo(f"LightToggled: {lightOn}")
            current_mode = "None"
        
        # Run GestureDetector only if a specific mode is active
        if mode_active and current_mode == "Mode Posture":
            posture = not posture
            posturePub.publish(posture)
            rospy.loginfo(f"PosturedToggled: {posture}")
            current_mode = "None"
    

        # Display the current mode and gesture on screen
        cv2.putText(processed_frame, f"Mode: {current_mode}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(processed_frame, f"Hand Direction: {gesture}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Hand Gesture Recognition", processed_frame)

        # Exit on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
