from ultralytics import YOLO
import mediapipe as mp
import cv2
import rospy
from std_msgs.msg import Float32MultiArray  # ROS message type for coordinates

# Initialize YOLOv8 model
model = YOLO('yolov8n.pt')

# Initialize Mediapipe for hand tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

# Initialize the camera
cap = cv2.VideoCapture(0)

# Simple calibration for distance estimation (these values depend on your camera and setup)
calibration_constant = 1000  # Tuned manually: adjust based on your camera
reference_box_height = 100  # Height of bounding box in pixels at 1 meter

# Initialize ROS Node
rospy.init_node('cam_publisher', anonymous=True)  # ROS Node named "cam_publisher"
pub = rospy.Publisher('/finger_coordinates', Float32MultiArray, queue_size=10)  # Create publisher
rate = rospy.Rate(10)  # 10 Hz, data will be published at this frequency

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # YOLO detection
    results = model(frame, conf=0.5)
    for result in results[0].boxes:
        box = result.xyxy[0].cpu().numpy().astype(int)
        class_id = int(result.cls.cpu().numpy())
        confidence = float(result.conf.cpu().numpy())

        # Check if YOLO detects a "person" (or add fine-tuned "hand" class)
        if class_id == 0:  # COCO class 0 = person
            x1, y1, x2, y2 = box
            cropped_hand = frame[y1:y2, x1:x2]
            box_height = y2 - y1  # Height of the bounding box in pixels

            # Estimate distance (distance inversely proportional to box height)
            if box_height > 0:  # Prevent division by zero
                distance = calibration_constant / box_height
            else:
                distance = 0

            # Mediapipe hand tracking on the cropped region
            cropped_rgb = cv2.cvtColor(cropped_hand, cv2.COLOR_BGR2RGB)
            results_hands = hands.process(cropped_rgb)

            if results_hands.multi_hand_landmarks:
                for hand_landmarks in results_hands.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(cropped_hand, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                    # Extract index finger tip coordinates
                    index_finger_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    
                    # Convert normalized coordinates to pixel coordinates
                    h, w, _ = cropped_hand.shape  # Get dimensions of the cropped hand
                    index_tip_x = int(index_finger_tip.x * w)
                    index_tip_y = int(index_finger_tip.y * h)
                    
                    # Draw a circle at the index finger tip
                    cv2.circle(cropped_hand, (index_tip_x, index_tip_y), 10, (0, 0, 255), -1)

                    # Create a Float32MultiArray message with the coordinates and distance
                    coords_msg = Float32MultiArray()
                    coords_msg.data = [index_tip_x, index_tip_y, distance]

                     # Publish the coordinates
                    rospy.loginfo(f"Publishing Finger Coords: {coords_msg.data}")
                    pub.publish(coords_msg)  # Publish the coordinates
                    
                    # Example: Print the position and distance
                    # print(f"Index Finger Tip: ({index_tip_x}, {index_tip_y}), Distance: {distance:.2f} cm")

            # Show cropped hand with Mediapipe annotations
            cv2.imshow('Cropped Hand', cropped_hand)

    # Show the main frame with YOLO detections
    cv2.imshow('YOLOv8 and Gesture Recognition', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()