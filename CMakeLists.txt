cmake_minimum_required(VERSION 3.0.2)
project(bloomie_camera_node)

## Compile as C++11, supported in ROS Kinetic and newer
# add_compile_options(-std=c++11)

## Find catkin macros and libraries
## Add your dependencies here (e.g., rospy, std_msgs, sensor_msgs)
find_package(catkin REQUIRED COMPONENTS
  rospy
)

###################################
## catkin specific configuration ##
###################################
catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES bloomie_camera_node
#  CATKIN_DEPENDS rospy std_msgs sensor_msgs
#  DEPENDS system_lib
)

###########
## Build ##
###########

## Specify additional locations of header files
## Your package locations should be listed before other locations
include_directories(
# include
# ${catkin_INCLUDE_DIRS}
)

#############
## Install ##
#############

## Mark executable scripts (Python etc.) for installation
## This ensures your Python scripts are installed in the correct place
catkin_install_python(PROGRAMS
  src/bloomie_utils/cam.py
  src/bloomie_utils/modi.py
  src/main.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
cmake_minimum_required(VERSION 3.0.2)
project(bloomie_camera_node)

## Compile as C++11, supported in ROS Kinetic and newer
# add_compile_options(-std=c++11)

## Find catkin macros and libraries
## Add your dependencies here (e.g., rospy, std_msgs, sensor_msgs)
find_package(catkin REQUIRED COMPONENTS
  rospy
)

###################################
## catkin specific configuration ##
###################################
catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES bloomie_camera_node
#  CATKIN_DEPENDS rospy std_msgs sensor_msgs
#  DEPENDS system_lib
)

###########
## Build ##
###########

## Specify additional locations of header files
## Your package locations should be listed before other locations
include_directories(
# include
# ${catkin_INCLUDE_DIRS}
)

#############
## Install ##
#############

## Mark executable scripts (Python etc.) for installation
## This ensures your Python scripts are installed in the correct place
catkin_install_python(PROGRAMS
  src/bloomie_utils/cam.py
  src/bloomie_utils/modi.py
  src/main.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
cmake_minimum_required(VERSION 3.0.2)
project(bloomie_camera_node)

## Compile as C++11, supported in ROS Kinetic and newer
# add_compile_options(-std=c++11)

## Find catkin macros and libraries
## Add your dependencies here (e.g., rospy, std_msgs, sensor_msgs)
find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  sensor_msgs
)

###################################
## catkin specific configuration ##
###################################
catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES bloomie_camera_node
#  CATKIN_DEPENDS rospy std_msgs sensor_msgs
#  DEPENDS system_lib
)

###########
## Build ##
###########

## Specify additional locations of header files
## Your package locations should be listed before other locations
include_directories(
# include
# ${catkin_INCLUDE_DIRS}
)

#############
## Install ##
#############

## Mark executable scripts (Python etc.) for installation
## This ensures your Python scripts are installed in the correct place
catkin_install_python(PROGRAMS
  src/bloomie_utils/cam.py
  src/bloomie_utils/modi.py
  src/main.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

