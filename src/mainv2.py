import cv2
import rospy
from std_msgs.msg import String
import time
from mode_detector import ModeDetector
from gesture_detector import GestureDetector

# Initialize ROS
rospy.init_node('gesture_control', anonymous=True)
modePub = rospy.Publisher('mode_selection', String, queue_size=10)
gesturePub = rospy.Publisher('gesture_selection', String, queue_size=10)

# Initialize Camera
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    rospy.logerr("Error: Could not open camera!")
    exit(1)

# Initialize the detectors
mode_detector = ModeDetector()
gesture_detector = GestureDetector()

# Time tracking for mode changes
last_mode = "None"
last_time = time.time()
mode_active = False

def main():
    global last_mode, last_time, mode_active
    
    while not rospy.is_shutdown():
        ret, frame = cap.read()
        if not ret:
            rospy.logerr("Failed to read from camera.")
            break
        
        # Process both mode and gesture detection
        processed_frame, mode = mode_detector.detect_mode(frame)
        frame, hand_direction = gesture_detector.detect_gesture(frame)
        
        # Mode and gesture publishing
        if mode != "None" and (mode != last_mode or mode_active) and (time.time() - last_time) >= 3:
            modePub.publish(mode)
            rospy.loginfo(f"Mode detected: {mode}")
            last_mode = mode
            mode_active = True
        
        if mode_active and hand_direction != "None":
            gesturePub.publish(hand_direction)
            rospy.loginfo(f"Gesture detected: {hand_direction}")
        
        # Display frame
        cv2.putText(processed_frame, f"Mode: {mode}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(processed_frame, f"Gesture: {hand_direction}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
        cv2.imshow("Hand Gesture Recognition", processed_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
