#!/usr/bin/env python3
import cv2
import rospy
from std_msgs.msg import String
import time
import threading  # Import threading for parallel execution

from modi import process_frame
from cam import process_hand_gesture

# ROS Initialization
rospy.init_node('gesture_control', anonymous=True)
modePub = rospy.Publisher('mode_selection', String, queue_size=10)
gesturePub = rospy.Publisher('gesture_selection', String, queue_size=10)

last_mode = "None"
last_time = time.time()
mode_active = False  # Flag to track if a mode is active
mode_thread = None  # Track mode thread

def action_for_mode1():
    rospy.loginfo("Mode Light detected: Performing action for Mode 1.")

def action_for_mode2(cap):
    global last_mode, mode_active
    rospy.loginfo("Mode Gesture detected: Hand Gesture Recognition Active.")

    time.sleep(2)  # Delay before starting gesture detection
    mode_active = True  # Set flag

    while mode_active and not rospy.is_shutdown():
        ret, frame = cap.read()
        if not ret:
            rospy.logerr("Failed to read from camera.")
            break

        # Process hand gestures
        processed_frame, hand_direction = process_hand_gesture(frame)
        cv2.imshow("Hand Gesture Recognition", processed_frame)

        if hand_direction:
            gesturePub.publish(hand_direction)
            rospy.loginfo(f"Published Hand Direction: {hand_direction}")

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    rospy.loginfo("Exiting Mode Gesture.")
    mode_active = False  # Reset flag

def action_for_mode3():
    rospy.loginfo("Mode Follow detected: Performing action for Mode 3.")

def handle_mode_change(mode, cap):
    """ Starts or stops the current mode action. """
    global last_mode, mode_active, mode_thread

    if mode == last_mode:  # Same gesture used to exit mode
        rospy.loginfo(f"Stopping {mode}.")
        mode_active = False
        if mode_thread and mode_thread.is_alive():
            mode_thread.join()  # Wait for mode thread to finish
        last_mode = "None"
        return

    if mode == "Mode Light":
        action_for_mode1()
    elif mode == "Mode Gesture":
        mode_thread = threading.Thread(target=action_for_mode2, args=(cap,))
        mode_thread.start()
    elif mode == "Mode Follow":
        action_for_mode3()

    last_mode = mode  # Update last mode

def mode_detection_loop(cap):
    """ This loop runs continuously to detect mode switching gestures. """
    global last_mode, last_time

    while not rospy.is_shutdown():
        ret, frame = cap.read()
        if not ret:
            rospy.logerr("Failed to read from camera.")
            break

        processed_frame, mode = process_frame(frame)
        current_time = time.time()

        if mode != "None" and (mode != last_mode or mode_active) and (current_time - last_time) >= 3:
            modePub.publish(mode)
            rospy.loginfo(f"Published Mode: {mode}")
            handle_mode_change(mode, cap)
            last_time = current_time

        cv2.imshow("Mode Detection", processed_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        rospy.logerr("Error: Could not open camera!")
        return  

    try:
        mode_detection_loop(cap)
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
