import multiprocessing
import signal
import cv2
from queue import Empty, Full

# Base code of this was Claude generated

class VideoViewer:
    def __init__(self, title="Nao View"):
        self._frames = multiprocessing.Queue(maxsize=1)
        self._result_boxes = multiprocessing.Queue()
        self._stop_event = multiprocessing.Event()
        self._viewer_process = multiprocessing.Process(
            target=viewer_loop, args=(self._frames, self._stop_event, title), daemon=True
        )

        self._viewer_process.start()

    def insert_frame(self, frame):
        try:
            self._frames.put_nowait(frame)
        except Full:
            pass



    def exit(self):
        self._stop_event.set()
        self._frames.cancel_join_thread()
        self._viewer_process.join(2)
        if self._viewer_process.is_alive():
            self._viewer_process.terminate()


def viewer_loop(frames, stop_event, title="Nao View"):
    signal.signal(signal.SIGINT, signal.SIG_IGN) #ignore SIGINT

    while not stop_event.is_set():
        try:
            frame = frames.get()
            cv2.imshow(title, frame)
        except Empty:
            pass
        cv2.waitKey(1)

    cv2.destroyAllWindows()