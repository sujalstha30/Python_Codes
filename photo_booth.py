import time
import tkinter as tk
import cv2
from PIL import Image, ImageTk


class PhotoBooth:

    def __init__(self, window):
        self.window = window
        self.window.title("Photo Booth")

        self.cap = cv2.VideoCapture(0)
        self.counting_down = False
        self.countdown_start = 0

        self.label = tk.Label(window)
        self.label.pack()

        self.btn = tk.Button(
            window,
            text="Snap Photo",
            command=self.start_countdown,
            font=("Arial", 14),
        )
        self.btn.pack(pady=10)

        self.update_frame()

    def start_countdown(self):
        if not self.counting_down:
            self.counting_down = True
            self.countdown_start = time.time()
            self.btn.config(state=tk.DISABLED)

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            display_frame = frame.copy()

            if self.counting_down:
                elapsed = time.time() - self.countdown_start
                remaining = 3 - int(elapsed)

                if remaining > 0:
                    cv2.putText(
                        display_frame,
                        str(remaining),
                        (280, 250),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        5,
                        (0, 255, 0),
                        8,
                    )
                else:
                    filename = f"photo_{int(time.time())}.jpg"
                    cv2.imwrite(filename, frame)
                    self.counting_down = False
                    self.btn.config(state=tk.NORMAL)

            cv2_img = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            img = ImageTk.PhotoImage(Image.fromarray(cv2_img))
            self.label.imgtk = img
            self.label.configure(image=img)

        self.window.after(15, self.update_frame)

    def __del__(self):
        if self.cap.isOpened():
            self.cap.release()


root = tk.Tk()
app = PhotoBooth(root)
root.mainloop()