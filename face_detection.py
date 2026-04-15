import cv2
import numpy as np
import os
import datetime
import face_recognition
from deepface import DeepFace
from tkinter import Tk, Button, Label, Frame, Canvas, filedialog, simpledialog
import pygame
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import sys
import logging
from threading import Lock, Thread
import contextlib
from PIL import Image, ImageTk
import time

# =========================
# PATH SETUP
# =========================
base_dir = os.path.dirname(os.path.abspath(__file__))

faces_dir = os.path.join(base_dir, "known_faces")
assets_dir = os.path.join(base_dir, "assets")
db_path = os.path.join(base_dir, "hr_database.db")
sound_path = os.path.join(assets_dir, "face_detected.wav")

os.makedirs(faces_dir, exist_ok=True)
os.makedirs(assets_dir, exist_ok=True)

# =========================
# LOGGING
# =========================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

db_lock = Lock()
sound_lock = Lock()

# =========================
# DATABASE
# =========================
def get_db():
    return sqlite3.connect(db_path)

@contextlib.contextmanager
def db_cursor():
    with db_lock:
        conn = get_db()
        cur = conn.cursor()
        yield cur
        conn.commit()
        conn.close()

with db_cursor() as cur:
    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        name TEXT,
        emotion TEXT,
        date TEXT,
        time TEXT
    )
    """)

# =========================
# SOUND
# =========================
def init_sound():
    try:
        pygame.mixer.init()
        if os.path.exists(sound_path):
            return pygame.mixer.Sound(sound_path)
    except:
        pass
    return None

# =========================
# CAMERA
# =========================
def open_camera():
    for i in range(3):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            return cap
    return None

# =========================
# LOAD FACES
# =========================
def load_faces():
    encodings, names = [], []

    for person in os.listdir(faces_dir):
        path = os.path.join(faces_dir, person)
        if not os.path.isdir(path):
            continue

        for img_name in os.listdir(path):
            img_path = os.path.join(path, img_name)
            img = cv2.imread(img_path)
            if img is None:
                continue

            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            enc = face_recognition.face_encodings(rgb)
            if enc:
                encodings.append(enc[0])
                names.append(person)

    return encodings, names

# =========================
# ATTENDANCE
# =========================
def log_attendance(name, emotion):
    now = datetime.datetime.now()
    with db_cursor() as cur:
        cur.execute(
            "INSERT INTO attendance VALUES (?, ?, ?, ?)",
            (name, emotion, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"))
        )

# =========================
# EMOTION COLOR
# =========================
def get_color(emotion):
    colors = {
        "happy": (0,255,0),
        "sad": (255,0,0),
        "angry": (0,0,255),
        "neutral": (200,200,200)
    }
    return colors.get(emotion.lower(), (0,255,0))

# =========================
# CAMERA SYSTEM
# =========================
def start_camera(canvas):
    cap = open_camera()
    if cap is None:
        logger.error("Camera not found")
        return

    known_enc, known_names = load_faces()
    sound = init_sound()
    logged = set()

    frame_count = 0
    last_emotion_time = 0

    def update():
        nonlocal frame_count, last_emotion_time

        ret, frame = cap.read()
        if not ret:
            canvas.after(10, update)
            return

        frame = cv2.flip(frame, 1)

        # 🔥 Resize for speed
        small = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        frame_count += 1

        # Skip frames
        if frame_count % 5 != 0:
            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            imgtk = ImageTk.PhotoImage(img)
            canvas.imgtk = imgtk
            canvas.create_image(0,0,anchor="nw",image=imgtk)
            canvas.after(10, update)
            return

        locs = face_recognition.face_locations(rgb_small, model="hog")
        encs = face_recognition.face_encodings(rgb_small, locs)

        for (top, right, bottom, left), enc in zip(locs, encs):
            top *= 4; right *= 4; bottom *= 4; left *= 4

            name = "Unknown"
            matches = face_recognition.compare_faces(known_enc, enc)

            if True in matches:
                name = known_names[matches.index(True)]

            emotion = "..."

            # Run emotion less frequently
            if time.time() - last_emotion_time > 2:
                try:
                    face_crop = frame[top:bottom, left:right]
                    face_small = cv2.resize(face_crop, (224,224))

                    result = DeepFace.analyze(face_small, actions=['emotion'], enforce_detection=False)

                    if isinstance(result, list):
                        emotion = result[0].get('dominant_emotion','Neutral')
                    elif isinstance(result, dict):
                        emotion = result.get('dominant_emotion','Neutral')

                    last_emotion_time = time.time()
                except:
                    emotion = "Neutral"

            color = get_color(emotion)

            # Draw box
            cv2.rectangle(frame, (left,top),(right,bottom), color, 3)

            label = f"{name} | {emotion}"
            (tw,th),_ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX,0.6,2)

            cv2.rectangle(frame,(left,top-th-10),(left+tw+10,top),color,-1)
            cv2.putText(frame,label,(left+5,top-5),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,0),2)

            key = f"{name}_{datetime.date.today()}"
            if name != "Unknown" and key not in logged:
                log_attendance(name, emotion)
                logged.add(key)

                if sound:
                    with sound_lock:
                        sound.play()

        # Show in Tkinter
        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        imgtk = ImageTk.PhotoImage(img)

        canvas.imgtk = imgtk
        canvas.create_image(0,0,anchor="nw",image=imgtk)

        canvas.after(10, update)

    update()

# =========================
# ADD FACE
# =========================
def add_face_ui():
    name = simpledialog.askstring("Name","Enter name")
    path = filedialog.askopenfilename()

    if name and path:
        folder = os.path.join(faces_dir,name)
        os.makedirs(folder, exist_ok=True)
        img = cv2.imread(path)
        cv2.imwrite(os.path.join(folder,f"{name}.jpg"), img)

# =========================
# DASHBOARD
# =========================
def dashboard():
    df = pd.read_sql_query("SELECT * FROM attendance", get_db())
    print(df)
    df['emotion'].value_counts().plot(kind='bar')
    plt.show()

# =========================
# GUI
# =========================
def gui():
    root = Tk()
    root.title("AI HR SYSTEM")
    root.geometry("900x600")
    root.configure(bg="black")

    Label(root, text="AI HR SYSTEM", fg="pink", bg="black",
          font=("Arial",20,"bold")).pack(pady=10)

    canvas = Canvas(root, width=640, height=480, bg="black")
    canvas.pack()

    frame = Frame(root, bg="black")
    frame.pack(pady=10)

    Button(frame, text="Start Camera",
           command=lambda: Thread(target=start_camera,args=(canvas,),daemon=True).start(),
           bg="pink").grid(row=0,column=0,padx=10)

    Button(frame, text="Dashboard", command=dashboard, bg="pink").grid(row=0,column=1,padx=10)
    Button(frame, text="Add Face", command=add_face_ui, bg="green").grid(row=0,column=2,padx=10)
    Button(frame, text="Exit", command=root.quit, bg="red", fg="white").grid(row=0,column=3,padx=10)

    root.mainloop()

# =========================
# RUN
# =========================
if __name__ == "__main__":
    gui()