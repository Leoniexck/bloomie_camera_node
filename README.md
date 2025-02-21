# Bloomie Camera Node

## Overview
The `bloomie_camera_node` repository provides computer vision-based hand gesture detection using Mediapipe and OpenCV. The detected gestures are published as ROS topics for controlling a MyCobot 280.

## Features
- **Hand Gesture Detection**: Recognizes specific hand gestures (up, down, left, right).
- **Hand Movement Tracking**: Detects hand movement directions for follow mode.
- **Mode Detection**: Switches between different modes (Gesture, Follow, Light, Posture) based on specific hand configurations.

## Files
- `follow_detector.py`: Detects hand movement directions for follow mode.
- `gesture_detector.py`: Recognizes specific hand gestures.
- `mainv2.py`: Main script that integrates all detectors and manages modes (Gesture, Follow, Light, Posture).
- `mode_detector.py`: Detects modes based on specific hand configurations.

## Setup

### Prerequisites
Ensure you have the following installed:
- Python 3.x
- ROS (Robot Operating System)
- Required Python libraries: `opencv-python`, `mediapipe`, `rospy`, `std_msgs`

### Installation
1. Clone this repository:
- git clone <https://gitlab.lrz.de/pem-hri25/bloomie_camera_node.git>
- cd bloomie_camera_node

2. Install the required Python dependencies:
- pip install opencv-python mediapipe rospy std_msgs

3. Connect a camera to your system.

## Usage

### Running the Node
1. Start a ROS master node:
- roscore

2. Run the main script:
- rosrun bloomie_camera_node mainv2.py


3. Use gestures to switch between modes or control the robotic arm. To select a new mode, exit the previously selected mode with the gesture entered.

### Modes & Gestures

| Gesture Configuration            | Mode           | Description                           |
|----------------------------------|----------------|---------------------------------------|
| Thumb & Pinky Up                 | Mode Follow    | Tracks hand movement directions.      |
| Thumb, Index, Middle             | Mode Gesture   | Recognizes gestures to control joints.|
| Index, Middle, Ring & Pinky Up   | Mode Posture   | Toggles between predefined postures.  |
| Index & Pinky Up                 | Mode Light     | Toggles light on/off or changes color.|

## Example Output
When running the node, you will see a camera feed with visual overlays indicating detected gestures and modes.

---

## Troubleshooting

### Camera Not Detected
If you encounter an error stating that the camera could not be opened:
1. Ensure your camera is connected and functional.
2. Check if another application is using the camera.
3. Verify that your system has proper permissions to access the camera.

### Dependencies Not Found
If Python dependencies are missing, ensure you’ve installed them using:
pip install opencv-python mediapipe rospy std_msgs
