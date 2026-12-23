# Nao Vision

Built-in Nao object recognition requires a learning phase that isn't really suitable for live interactions.  This code uses YOLO v26 to apply object detection on the live* video feed from the robot.  A CV2 viewer displays the live feed with bounding boxes drawn to show the objects currently detected.  Right now only the viewer is provided, but the code can be extended for other tasks as the currently detected object list is continuously updated on the robot object itself.

Originally, the image view was kept on a separate thread, which seemed to work but provided some suspect warnings.  Claude was used to replace the thread with a separate sub-process under a viewer object.

*It's as live as it can be; unlike the microphones, a live stream isn't provided by the camera - you subscribe to the camera, provide the FPS and call getImageRemote to get the current frame.  It's fast enough that it serves the same purpose.

## Requirements
- As always, qi is only available for Python 3.7 - 3.11 on Linux.  A workaround for Windows is to use WSL.  This code was developed and tested on Ubuntu 26.04 with Python 3.11.
- YOLO v8 will also work for this code; simply change the model name in `robot.py`.
- Save your robot's password to an environment variable named `ROBOT_PASS`.

## Usage
Run `main.py` to start the program.  Press enter in the terminal to exit the program.  There are two commandline arguments:
- `-ip` - The IP address of your robot
- `-port` - The port for your robot.  Default is 9559 but this can very, particularly with newer robots.

## Related Projects
[Nao Voice Chat](https://github.com/Victor-Lockwood/Nao-Voice-Chat) has realtime voice detection and transcription built-in for a verbal chat with the robot using a local LLM.

## References
[This](https://www.geeksforgeeks.org/computer-vision/object-detection-with-yolo-and-opencv/) tutorial was used for using YOLO tracking.
