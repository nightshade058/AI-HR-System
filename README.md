# 🤖 AI Smart HR Monitoring System

An AI-powered desktop application that automates employee attendance and analyzes emotional trends using **Face Recognition** and **Emotion Detection**.

---

## 🚀 Features

### 🧠 AI Capabilities
- Real-time Face Detection using OpenCV
- Face Recognition using `face_recognition`
- Emotion Detection (Happy, Sad, Angry) using Deep Learning (FER2013 model)

### 🧾 HR Automation
- Automatic attendance logging
- Emotion tracking per employee
- Date & time recording

### 🗄️ Database
- SQLite database for structured storage
- Scalable and efficient data handling

### 📊 Dashboard
- Attendance summary
- Emotion distribution
- Visual charts using Matplotlib

### 🧾 PDF Reports
- Generates professional HR reports
- Includes:
  - Attendance summary
  - Emotion trends
  - Full employee logs

### 🎮 GUI
- User-friendly interface using Tkinter
- Buttons for:
  - Start system
  - View dashboard
  - Generate reports

---

## 📁 Project Structure
Face-Recognition-HR-System/
│
├── known_faces/ # Employee images
├── fer2013_mini_XCEPTION.hdf5 # Emotion model
├── face_detected.wav # Sound alert
├── face_detection.py # Main application
├── requirements.txt
├── README.md
└── hr_database.db # Auto-created database

🧠 Technologies Used

Python
OpenCV
face_recognition (dlib)
TensorFlow / Keras
SQLite
Tkinter
Matplotlib
ReportLab

💼 Use Cases
Employee attendance automation
Workplace mood analysis
HR analytics & reporting
Security & monitoring systems

## ▶️ Run Project

```bash
pip install -r requirements.txt
python main.py
```

## ⚠️ Note
- Place sound file in `/assets`
- Add faces in `/known_faces`

## 👨‍💻 Author
Dishari Singha