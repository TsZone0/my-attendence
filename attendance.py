import cv2
import face_recognition
import os
import numpy as np
import mysql.connector
from datetime import datetime

# Database
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Shivam@555",
    database="attendance_db"
)
cursor = db.cursor(dictionary=True)

UPLOAD_FOLDER = "static/uploads"

# Load known faces safely
cursor.execute("SELECT id, roll_number, photo FROM users")
users = cursor.fetchall()

known_encodings = []
roll_numbers = []

for u in users:
    if u['photo']:  # ensure photo exists
        img_path = os.path.join(UPLOAD_FOLDER, u['photo'])
        if os.path.exists(img_path):
            img = face_recognition.load_image_file(img_path)
            enc = face_recognition.face_encodings(img)
            if len(enc) > 0:
                known_encodings.append(enc[0])
                roll_numbers.append(u['roll_number'])

last_marked = {}  # track last attendance mark time per student

def generate_frames():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot access camera")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0,0), fx=0.25, fy=0.25)
        rgb_small_frame = small_frame[:, :, ::-1]

        faces = face_recognition.face_locations(rgb_small_frame)
        encodings = face_recognition.face_encodings(rgb_small_frame, faces)

        detected_roll = None
        for face_encoding in encodings:
            if len(known_encodings) == 0:
                continue
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                detected_roll = roll_numbers[best_match_index]

                # Attendance marking logic
                now = datetime.now()
                if detected_roll not in last_marked or (now - last_marked[detected_roll]).seconds > 60:
                    cursor.execute("SELECT * FROM users WHERE roll_number=%s", (detected_roll,))
                    user = cursor.fetchone()
                    if user:
                        date_today = now.date()
                        cursor.execute("SELECT * FROM attendance WHERE user_id=%s AND date=%s",
                                       (user['id'], date_today))
                        record = cursor.fetchone()
                        if not record:
                            cursor.execute("INSERT INTO attendance(user_id, date, time_in) VALUES (%s,%s,%s)",
                                           (user['id'], date_today, now.strftime("%H:%M:%S")))
                            db.commit()
                    last_marked[detected_roll] = now

        # Yield roll number of detected student
        yield detected_roll
