import qi
import vision_definitions
import queue
import cv2
import threading
import viewer
from ultralytics import YOLO

import nao_image

class Robot:

    def __init__(self, ip, port, password, show_viewer=True):
        """
        Main robot-related setup, services and methods.
        :param ip: IP of the robot.
        :param port: Port of the robot.
        :param password: Password for the robot.
        """

        self.ip = ip
        self.port = port
        self.password = password

        # Start the robot application
        url = "tcp://" + self.ip + ":" + str(self.port)
        self.app = qi.Application(["NAO_VISION", "--qi-url=" + url, "--qi-listen-url=tcp://0.0.0.0:45124"])
        self.app.start()

        self.session = self.app.session

        # Init services
        self.motion_service = self.session.service("ALMotion")
        self.posture_service = self.session.service("ALRobotPosture")
        self.tts_service = self.session.service("ALTextToSpeech")
        self.memory_service = self.session.service("ALMemory")
        self.video_service = self.session.service("ALVideoDevice")
        self._register_video_client()

        # Get YOLO setup
        self.yolo = YOLO("yolo26n.pt")
        self.yolo_rec_objs = []

        # Setup live feed
        # TODO: Haven't actually tested this without the feed...
        self.show_viewer = show_viewer
        if self.show_viewer:
            self.viewer = viewer.VideoViewer()
        else:
            self.viewer = None

        self.feed_stop_event = threading.Event()
        self.processing_finished = threading.Event()

        self.live_feed = threading.Thread(
            target=self.live_feed,
            args=(self.viewer,)
        )

        self.live_feed.start()

    def _register_video_client(self):
        """
        Register the video client with the Nao video service and subscribe to the top
        camera.
        :return: None
        """

        # Top camera - bottom would be 1
        # Supposedly this camera supports 16VGA - 2560 x 1920px - from 1 to 15fps
        self.camera_id = 0
        self.colorspace = vision_definitions.kRGBColorSpace #
        self.resolution = vision_definitions.kVGA # 640x480
        # k4VGA is a higher resolution but the docs says that high of a resolution should be processed at 5fps
        # That section of the docs however references Nao V4, so it's probably out of date and the processing times are likely different for the V6
        self.fps = 30

        self.image_width = 640
        self.image_height = 480

        self.image_queue = queue.Queue()

        self.video_client_name = "video_client"
        self.video_client = self.video_service.subscribeCamera(self.video_client_name, self.camera_id, self.resolution, self.colorspace, self.fps)


    def get_image(self):
        """
        Get the current view from the Nao and return it as a NaoImage object.
        :return: The NaoImage object of the picture taken.
        """
        raw_image = self.video_service.getImageRemote(self.video_client)
        return nao_image.NaoImage(raw_image)

    # YOLO processing code started out from here:
    # https://www.geeksforgeeks.org/computer-vision/object-detection-with-yolo-and-opencv/
    def live_feed(self, video_viewer):
        """
        Process the frame received from the Nao through YOLO and pass bounding
        box information to the viewer if available.
        :param video_viewer: The VideoViewer object handling the live image process.
        :return: None
        """
        while not self.feed_stop_event.is_set():
            image = self.get_image()
            image_rgb = image.get_image_for_cv2()
            image_bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)

            results = self.yolo.track(image_bgr, verbose=False) # Tracks where objects are in the frame

            class_names = [] # Save these to this object in case we want to look at it elsewhere
            cv2_boxes = [] # Processed bounding box data to send to the viewer

            for result in results:
                names = result.names
                for box in result.boxes:
                    if box.conf[0] > 0.4:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cls = int(box.cls[0])
                        class_name = names[cls]
                        class_names.append(class_name)
                        conf = float(box.conf[0])

                        # I could skip this and extract all the info on the other side, but this is easier to read
                        cv2_box = {
                            "x1": x1,
                            "x2": x2,
                            "y1": y1,
                            "y2": y2,
                            "name": class_name,
                            "conf": conf,
                            "cls_num": cls
                        }
                        cv2_boxes.append(cv2_box)

            self.yolo_rec_objs = class_names

            if video_viewer:
                video_viewer.insert_frame(image_bgr, cv2_boxes)

        # For exit procedures so we know the loop finished
        # Without this, it can get caught in the getImageRemote on the Nao
        self.processing_finished.set()


    def talk(self, dialog):
        """
        Let the man speak.  Currently unused.
        :param dialog: What the robot should say.
        :return: None
        """
        self.tts_service.say(dialog)


    def exit(self):
        """
        Complete all exit procedures on the robot, including shutting down the live feed
        thread and the viewer sub process.
        :return: None
        """

        print("Exiting...")

        self.feed_stop_event.set()

        # Makes sure the image processing loop is done
        while not self.processing_finished.is_set(): continue

        if self.viewer is not None:
            self.viewer.exit()

        self.video_service.unsubscribe(self.video_client)
        self.session.close()
        self.app.stop()

        print("Exit procedures finished.")
