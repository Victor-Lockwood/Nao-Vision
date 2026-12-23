import multiprocessing
import signal
import cv2
from queue import Empty, Full
import random

# Base code of this was Claude generated; originally I was handling
# the viewer as just a separate thread with CV2 showing the images, but this
# caused warnings and could cause problems on some systems, so Claude
# built this to have it as a separate process instead.
# Result box processing was my addition.

class VideoViewer:
    def __init__(self, title="Nao View"):
        self._frames = multiprocessing.Queue(maxsize=1)
        self._result_boxes = multiprocessing.Queue(maxsize=1)
        self._stop_event = multiprocessing.Event()
        self._viewer_process = multiprocessing.Process(
            target=viewer_loop, args=(self._frames, self._result_boxes, self._stop_event, title), daemon=True
        )

        self._viewer_process.start()

    def insert_frame(self, frame, result_boxes):
        try:
            self._frames.put_nowait(frame)
        except Full:
            pass

        try:
            self._result_boxes.put_nowait(result_boxes)
        except Full:
            pass


    def exit(self):
        self._stop_event.set()
        self._frames.cancel_join_thread()
        self._viewer_process.join(2)
        if self._viewer_process.is_alive():
            self._viewer_process.terminate()


def viewer_loop(frames, result_boxes, stop_event, title="Nao View"):
    signal.signal(signal.SIGINT, signal.SIG_IGN) #ignore SIGINT

    while not stop_event.is_set():
        try:
            frame = frames.get()
            boxes = result_boxes.get()

            for box in boxes:
                color = get_color(box["cls_num"])
                cv2.rectangle(frame, (box["x1"], box["y1"]), (box["x2"], box["y2"]), color, 2)
                cv2.putText(frame, f"{box['name']} {box['conf']:.2f}", (box["x1"], max(box["y1"] - 10, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            cv2.imshow(title, frame)
        except Empty:
            pass
        cv2.waitKey(1) # You need to call this or nothing will show up

    cv2.destroyAllWindows()

# From here: https://www.geeksforgeeks.org/computer-vision/object-detection-with-yolo-and-opencv/
def get_color(cls_num):
    random.seed(cls_num)
    return tuple(random.randint(0, 255) for _ in range(3))