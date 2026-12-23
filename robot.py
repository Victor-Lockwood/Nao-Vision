import qi
import vision_definitions
import queue
import cv2
import threading
import numpy as np

import nao_image

class Robot:

    def __init__(self, ip, port, password):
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

        # Setup live feed
        self.feed_stop_event = threading.Event()
        self.image_loop_cleared = threading.Event()
        self.live_feed = threading.Thread(
            target=self.live_feed,
            daemon=True
        )

        self.live_feed.start()

    def _register_video_client(self):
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
        raw_image = self.video_service.getImageRemote(self.video_client)
        return nao_image.NaoImage(raw_image)


    def live_feed(self):
        while not self.feed_stop_event.is_set():
            image = self.get_image()
            # image.get_image_pillow(save=False, show=True)
            image_rgb = image.get_image_for_cv2()

            image_bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
            cv2.imshow("Current Nao Feed", image_bgr)
            cv2.waitKey(1)

        cv2.destroyAllWindows()
        self.image_loop_cleared.set()


    def talk(self, dialog):
        self.tts_service.say(dialog)


    def exit(self):
        self.feed_stop_event.set()
        while not self.image_loop_cleared.is_set(): continue
        self.video_service.unsubscribe(self.video_client)
        self.session.close()
        self.app.stop()
