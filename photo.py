import cv2
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageFilter
import os
import datetime
import numpy as np


class PhotoBooth:
    def __init__(self, root):
        self.root = root
        self.root.title("📸 Python Photo Booth")
        self.root.geometry("1200x800")
        self.root.configure(bg="#2c3e50")
        self.root.resizable(False, False)

        # Camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Variables
        self.current_filter = "None"
        self.is_running = True
        self.countdown_active = False
        self.captured_photos = []
        self.current_frame = None
        self.save_directory = os.path.join(os.path.expanduser("~"), "PhotoBooth")

        # Create save directory
        if not os.path.exists(self.save_directory):
            os.makedirs(self.save_directory)

        # Filters list
        self.filters = [
            "None", "Grayscale", "Sepia", "Blur", "Edge Detection",
            "Cartoon", "Invert", "Warm", "Cool", "Vintage",
            "Pencil Sketch", "HDR", "Emboss", "Sharpen", "Pixelate"
        ]

        self.setup_ui()
        self.update_frame()

    def setup_ui(self):
        """Set up the user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg="#2c3e50")
        title_frame.pack(pady=10)
        tk.Label(
            title_frame, text="📸 Python Photo Booth",
            font=("Helvetica", 24, "bold"), fg="white", bg="#2c3e50"
        ).pack()

        # Main container
        main_frame = tk.Frame(self.root, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Left panel - Camera feed
        left_panel = tk.Frame(main_frame, bg="#34495e", relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Camera label
        self.camera_label = tk.Label(left_panel, bg="black")
        self.camera_label.pack(padx=10, pady=10)

        # Countdown label
        self.countdown_label = tk.Label(
            left_panel, text="", font=("Helvetica", 72, "bold"),
            fg="#e74c3c", bg="black"
        )

        # Buttons frame
        buttons_frame = tk.Frame(left_panel, bg="#34495e")
        buttons_frame.pack(pady=10)

        # Capture button
        self.capture_btn = tk.Button(
            buttons_frame, text="📷 Capture", font=("Helvetica", 14, "bold"),
            bg="#27ae60", fg="white", padx=20, pady=10,
            command=self.capture_photo, activebackground="#2ecc71",
            relief=tk.FLAT, cursor="hand2"
        )
        self.capture_btn.pack(side=tk.LEFT, padx=5)

        # Timer capture button
        self.timer_btn = tk.Button(
            buttons_frame, text="⏱ Timer (3s)", font=("Helvetica", 14, "bold"),
            bg="#e67e22", fg="white", padx=20, pady=10,
            command=self.timer_capture, activebackground="#f39c12",
            relief=tk.FLAT, cursor="hand2"
        )
        self.timer_btn.pack(side=tk.LEFT, padx=5)

        # Burst mode button
        self.burst_btn = tk.Button(
            buttons_frame, text="🔥 Burst (4)", font=("Helvetica", 14, "bold"),
            bg="#8e44ad", fg="white", padx=20, pady=10,
            command=self.burst_capture, activebackground="#9b59b6",
            relief=tk.FLAT, cursor="hand2"
        )
        self.burst_btn.pack(side=tk.LEFT, padx=5)

        # Right panel - Controls & Gallery
        right_panel = tk.Frame(main_frame, bg="#34495e", relief=tk.RAISED, bd=2, width=300)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)

        # Filters section
        filter_label = tk.Label(
            right_panel, text="🎨 Filters", font=("Helvetica", 16, "bold"),
            fg="white", bg="#34495e"
        )
        filter_label.pack(pady=(15, 5))

        # Filter buttons frame with scrollbar
        filter_canvas = tk.Canvas(right_panel, bg="#34495e", highlightthickness=0, height=200)
        filter_scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=filter_canvas.yview)
        filter_frame = tk.Frame(filter_canvas, bg="#34495e")

        filter_frame.bind(
            "<Configure>",
            lambda e: filter_canvas.configure(scrollregion=filter_canvas.bbox("all"))
        )
        filter_canvas.create_window((0, 0), window=filter_frame, anchor="nw")
        filter_canvas.configure(yscrollcommand=filter_scrollbar.set)

        filter_canvas.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        filter_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Create filter buttons
        self.filter_buttons = {}
        colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6",
                  "#1abc9c", "#e67e22", "#34495e", "#16a085", "#c0392b",
                  "#2980b9", "#8e44ad", "#d35400", "#27ae60", "#f1c40f"]

        for i, filter_name in enumerate(self.filters):
            btn = tk.Button(
                filter_frame, text=filter_name, font=("Helvetica", 10),
                bg=colors[i % len(colors)], fg="white",
                width=18, pady=5, relief=tk.FLAT, cursor="hand2",
                command=lambda f=filter_name: self.set_filter(f)
            )
            btn.pack(pady=2, padx=5)
            self.filter_buttons[filter_name] = btn

        # Current filter display
        self.filter_display = tk.Label(
            right_panel, text="Current: None", font=("Helvetica", 12),
            fg="#3498db", bg="#34495e"
        )
        self.filter_display.pack(pady=10)

        # Gallery section
        gallery_label = tk.Label(
            right_panel, text="🖼 Last Capture", font=("Helvetica", 16, "bold"),
            fg="white", bg="#34495e"
        )
        gallery_label.pack(pady=(10, 5))

        # Thumbnail
        self.thumbnail_label = tk.Label(
            right_panel, bg="#2c3e50", width=200, height=150,
            text="No photos yet", fg="gray", font=("Helvetica", 10)
        )
        self.thumbnail_label.pack(pady=5, padx=10)

        # Photo counter
        self.counter_label = tk.Label(
            right_panel, text="Photos: 0", font=("Helvetica", 12),
            fg="white", bg="#34495e"
        )
        self.counter_label.pack(pady=5)

        # Save directory button
        tk.Button(
            right_panel, text="📁 Change Save Folder", font=("Helvetica", 10),
            bg="#95a5a6", fg="white", padx=10, pady=5,
            command=self.change_save_dir, relief=tk.FLAT, cursor="hand2"
        ).pack(pady=5)

        # Open folder button
        tk.Button(
            right_panel, text="📂 Open Photo Folder", font=("Helvetica", 10),
            bg="#7f8c8d", fg="white", padx=10, pady=5,
            command=self.open_save_dir, relief=tk.FLAT, cursor="hand2"
        ).pack(pady=5)

        # Status bar
        self.status_bar = tk.Label(
            self.root, text=f"Save location: {self.save_directory}",
            font=("Helvetica", 10), fg="white", bg="#1a252f",
            anchor="w", padx=10
        )
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def apply_filter(self, frame):
        """Apply the selected filter to the frame"""
        if self.current_filter == "None":
            return frame

        elif self.current_filter == "Grayscale":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

        elif self.current_filter == "Sepia":
            kernel = np.array([
                [0.272, 0.534, 0.131],
                [0.349, 0.686, 0.168],
                [0.393, 0.769, 0.189]
            ])
            return cv2.transform(frame, kernel).clip(0, 255).astype(np.uint8)

        elif self.current_filter == "Blur":
            return cv2.GaussianBlur(frame, (21, 21), 0)

        elif self.current_filter == "Edge Detection":
            edges = cv2.Canny(frame, 50, 150)
            return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

        elif self.current_filter == "Cartoon":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.medianBlur(gray, 5)
            edges = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                cv2.THRESH_BINARY, 9, 9
            )
            color = cv2.bilateralFilter(frame, 9, 300, 300)
            return cv2.bitwise_and(color, color, mask=edges)

        elif self.current_filter == "Invert":
            return cv2.bitwise_not(frame)

        elif self.current_filter == "Warm":
            warm = frame.copy().astype(np.float64)
            warm[:, :, 0] = np.clip(warm[:, :, 0] * 0.8, 0, 255)  # Reduce blue
            warm[:, :, 2] = np.clip(warm[:, :, 2] * 1.2, 0, 255)  # Increase red
            return warm.astype(np.uint8)

        elif self.current_filter == "Cool":
            cool = frame.copy().astype(np.float64)
            cool[:, :, 0] = np.clip(cool[:, :, 0] * 1.2, 0, 255)  # Increase blue
            cool[:, :, 2] = np.clip(cool[:, :, 2] * 0.8, 0, 255)  # Reduce red
            return cool.astype(np.uint8)

        elif self.current_filter == "Vintage":
            vintage = frame.copy().astype(np.float64)
            vintage[:, :, 0] = np.clip(vintage[:, :, 0] * 0.7, 0, 255)
            vintage[:, :, 1] = np.clip(vintage[:, :, 1] * 0.9, 0, 255)
            vintage[:, :, 2] = np.clip(vintage[:, :, 2] * 1.1, 0, 255)
            noise = np.random.normal(0, 15, vintage.shape)
            vintage = np.clip(vintage + noise, 0, 255).astype(np.uint8)
            return vintage

        elif self.current_filter == "Pencil Sketch":
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            inv = cv2.bitwise_not(gray)
            blur = cv2.GaussianBlur(inv, (21, 21), 0)
            sketch = cv2.divide(gray, 255 - blur, scale=256)
            return cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR)

        elif self.current_filter == "HDR":
            hdr = cv2.detailEnhance(frame, sigma_s=12, sigma_r=0.15)
            return hdr

        elif self.current_filter == "Emboss":
            kernel = np.array([[-2, -1, 0],
                               [-1,  1, 1],
                               [ 0,  1, 2]])
            return cv2.filter2D(frame, -1, kernel) + 128

        elif self.current_filter == "Sharpen":
            kernel = np.array([[ 0, -1,  0],
                               [-1,  5, -1],
                               [ 0, -1,  0]])
            return cv2.filter2D(frame, -1, kernel)

        elif self.current_filter == "Pixelate":
            h, w = frame.shape[:2]
            small = cv2.resize(frame, (w // 10, h // 10), interpolation=cv2.INTER_LINEAR)
            return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

        return frame

    def set_filter(self, filter_name):
        """Set the current filter"""
        self.current_filter = filter_name
        self.filter_display.config(text=f"Current: {filter_name}")
        self.status_bar.config(text=f"Filter changed to: {filter_name}")

    def update_frame(self):
        """Update the camera feed"""
        if self.is_running:
            ret, frame = self.cap.read()
            if ret:
                # Mirror the frame
                frame = cv2.flip(frame, 1)

                # Apply filter
                filtered_frame = self.apply_filter(frame)
                self.current_frame = filtered_frame.copy()

                # Add timestamp overlay
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cv2.putText(
                    filtered_frame, timestamp, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
                )

                # Convert to display
                rgb_frame = cv2.cvtColor(filtered_frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                self.camera_label.imgtk = imgtk
                self.camera_label.configure(image=imgtk)

            self.root.after(30, self.update_frame)

    def capture_photo(self):
        """Capture a photo"""
        if self.current_frame is not None:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"photo_{timestamp}.jpg"
            filepath = os.path.join(self.save_directory, filename)

            cv2.imwrite(filepath, self.current_frame)
            self.captured_photos.append(filepath)

            # Update thumbnail
            self.update_thumbnail(filepath)

            # Update counter
            self.counter_label.config(text=f"Photos: {len(self.captured_photos)}")

            # Flash effect
            self.flash_effect()

            self.status_bar.config(text=f"✅ Photo saved: {filename}")

    def timer_capture(self):
        """Capture with a 3-second countdown"""
        if not self.countdown_active:
            self.countdown_active = True
            self.countdown(3)

    def countdown(self, count):
        """Countdown timer"""
        if count > 0:
            self.countdown_label.config(text=str(count))
            self.countdown_label.place(relx=0.5, rely=0.5, anchor="center")
            self.root.after(1000, self.countdown, count - 1)
        else:
            self.countdown_label.place_forget()
            self.capture_photo()
            self.countdown_active = False

    def burst_capture(self):
        """Capture 4 photos in quick succession"""
        if not self.countdown_active:
            self.countdown_active = True
            self.burst_sequence(4, 0)

    def burst_sequence(self, total, current):
        """Take burst photos"""
        if current < total:
            self.capture_photo()
            self.status_bar.config(text=f"🔥 Burst: {current + 1}/{total}")
            self.root.after(500, self.burst_sequence, total, current + 1)
        else:
            self.countdown_active = False
            self.status_bar.config(text=f"✅ Burst complete! {total} photos taken.")

    def flash_effect(self):
        """Simulate a camera flash"""
        flash = tk.Toplevel(self.root)
        flash.attributes("-alpha", 0.7)
        flash.attributes("-fullscreen", True)
        flash.configure(bg="white")
        flash.overrideredirect(True)
        self.root.after(100, flash.destroy)

    def update_thumbnail(self, filepath):
        """Update the thumbnail preview"""
        try:
            img = Image.open(filepath)
            img.thumbnail((200, 150))
            imgtk = ImageTk.PhotoImage(img)
            self.thumbnail_label.config(image=imgtk, text="")
            self.thumbnail_label.image = imgtk
        except Exception as e:
            print(f"Thumbnail error: {e}")

    def change_save_dir(self):
        """Change save directory"""
        new_dir = filedialog.askdirectory(title="Select Save Directory")
        if new_dir:
            self.save_directory = new_dir
            self.status_bar.config(text=f"Save location: {self.save_directory}")

    def open_save_dir(self):
        """Open the save directory in file explorer"""
        if os.path.exists(self.save_directory):
            if os.name == 'nt':  # Windows
                os.startfile(self.save_directory)
            elif os.name == 'posix':  # macOS/Linux
                import subprocess
                subprocess.Popen(['xdg-open', self.save_directory])

    def on_closing(self):
        """Clean up on close"""
        self.is_running = False
        if self.cap.isOpened():
            self.cap.release()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = PhotoBooth(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)

    # Key bindings
    root.bind("<space>", lambda e: app.capture_photo())
    root.bind("<t>", lambda e: app.timer_capture())
    root.bind("<b>", lambda e: app.burst_capture())
    root.bind("<Escape>", lambda e: app.on_closing())

    root.mainloop()


if __name__ == "__main__":
    main()