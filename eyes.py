import board
import neopixel
import random
import time
from threading import Thread, Event

LEFT_EYE_INDEX = 0
RIGHT_EYE_INDEX = 1
NUM_PIXELS = 2


class Eyes:
    def __init__(self, pixel_pin=board.D18, brightness=0.3, auto_blink=True, blink_duration=0.1, min_interval=1.0, max_interval=4.0):
        self.pixels = neopixel.NeoPixel(pixel_pin, NUM_PIXELS, brightness=brightness, auto_write=True)
        self.blink_duration = blink_duration
        self.min_interval = min_interval
        self.max_interval = max_interval
        self._stop_event = Event()
        self._thread = None
        if auto_blink:
            self._thread = Thread(target=self.run, daemon=True)
            self._thread.start()

    def set_eyes(self, color):
        """Set both eyes to the same color."""
        self.pixels[LEFT_EYE_INDEX] = color
        self.pixels[RIGHT_EYE_INDEX] = color

    def set_left_eye(self, color):
        self.pixels[LEFT_EYE_INDEX] = color

    def set_right_eye(self, color):
        self.pixels[RIGHT_EYE_INDEX] = color

    def blink(self, color=(0, 0, 0)):
        """Blink both eyes off then restore previous color."""
        prev_left = self.pixels[LEFT_EYE_INDEX]
        prev_right = self.pixels[RIGHT_EYE_INDEX]
        self.set_eyes(color)
        time.sleep(self.blink_duration)
        self.pixels[LEFT_EYE_INDEX] = prev_left
        self.pixels[RIGHT_EYE_INDEX] = prev_right

    def run(self):
        try:
            while not self._stop_event.is_set():
                self.blink()
                next_blink = random.uniform(self.min_interval, self.max_interval)
                time.sleep(next_blink)
        except Exception as err:
            print(f"Error in eye thread: {err}")
            self._stop_event.set()

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join()
        self.set_eyes((0, 0, 0))

    # API for common colors
    def set_red(self):
        self.set_eyes((255, 0, 0))

    def set_green(self):
        self.set_eyes((0, 255, 0))

    def set_blue(self):
        self.set_eyes((0, 0, 255))

    def set_yellow(self):
        self.set_eyes((255, 255, 0))

    def set_white(self):
        self.set_eyes((255, 255, 255))

    def set_off(self):
        self.set_eyes((0, 0, 0))


if __name__ == "__main__":
    e = Eyes(auto_blink=False)
    try:
        e.set_red()
        time.sleep(1)
        e.set_green()
        time.sleep(1)
        e.set_blue()
        time.sleep(1)
        e.blink()
        time.sleep(1)
    finally:
        e.stop()

