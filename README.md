# Bloomie Camera Node 🌱 📷

## Overview
The `bloomie_camera_node` repository provides computer vision-based hand gesture detection using Mediapipe and OpenCV. The detected gestures are published as ROS topics for controlling a MyCobot 280.

## 🚀 Features

- Hand Gesture Recognition: Detects predefined hand gestures (up, down, left, right).
- Hand Movement Tracking: Enables "Follow Mode" by detecting directional hand movements.
- Mode Switching: Recognizes specific hand configurations to toggle between different modes:
- Gesture Mode 🖐️ (Direct joint control)
- Follow Mode ✋ (Hand movement tracking)
- Light Mode 💡 (Toggle lights)
- Posture Mode 🤖 (Predefined postures)

## 📁 File Structure

- follow_detector.py → Tracks hand movement for Follow Mode.
- gesture_detector.py → Recognizes predefined hand gestures.
- mainv2.py → Core script integrating all detectors and handling mode switching.
- mode_detector.py → Detects hand configurations for mode selection.
## 💻 Setup

### Prerequisites
Ensure you have the following installed:
- Python 3.x
- ROS (Robot Operating System)
- Required Python libraries: `opencv-python`, `mediapipe`, `rospy`, `std_msgs`

## 👨🏽‍💻 Usage

### Running the Node

### 1. Connect camera to computer 
- Plug in your camera and determine its port (e.g., /dev/ttyUSB0)
- Update the mainv2.py script to reference the correct port

### 2. Start a ROS master node:
- roscore

### 3. Run the main script:
- rosrun bloomie_camera_node mainv2.py

### 4. Try gestures 
User gestures to switch between modes or control the robotic arm. To select a new mode, exit the previously selected mode with the gesture entered.

### 🖐️ Modes & Gesture Configurations

| **Gesture**                        | **Mode**        | **Function**                              |
|------------------------------------|---------------|------------------------------------------|
| **Thumb & Pinky Up**              | Follow Mode   | Tracks hand movement for navigation     |
| **Thumb, Index & Middle Up**      | Gesture Mode  | Controls robotic arm joints             |
| **Index, Middle, Ring & Pinky Up** | Posture Mode  | Toggles between predefined postures     |
| **Index & Pinky Up**              | Light Mode    | Toggles lights on/off or changes color  |

## Example Output
When running the node, you will see a camera feed with visual overlays indicating detected gestures and modes.

---

## 🚨 Troubleshooting

### Camera Not Detected
If you encounter an error stating that the camera could not be opened:
1. Ensure your camera is connected and functional.
2. Check if another application is using the camera.
3. Verify that your system has proper permissions to access the camera.

### Dependencies Not Found
If Python dependencies are missing, ensure you’ve installed them using:
pip install opencv-python mediapipe rospy std_msgs
