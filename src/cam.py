from ultralytics import YOLO
import cv2

# Load the YOLOv8 model (pre-trained on the COCO dataset)
model = YOLO('yolov8n.pt')  # 'yolov8n.pt' is the lightweight version; you can use 'yolov8m.pt' or 'yolov8x.pt' for better accuracy.

# Initialize the camera
cap = cv2.VideoCapture(0)  # Use 0 for default webcam, or replace with your camera index

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    
    # Run YOLOv8 inference
    results = model(frame, conf=0.5)  # Adjust 'conf' (confidence threshold) as needed
    
    # Draw the detections
    for result in results[0].boxes:
        # Get box coordinates and class
        box = result.xyxy[0].cpu().numpy().astype(int)
        class_id = int(result.cls.cpu().numpy())
        confidence = float(result.conf.cpu().numpy())
        
        # Check if the detected object is a 'person' (class ID 0 in COCO)
        if class_id == 0:  # COCO class 0 = person
            x1, y1, x2, y2 = box
            label = f"Person: {confidence:.2f}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    # Show the frame with detections
    cv2.imshow('YOLOv8 Human Detection', frame)

    # Break the loop with 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()