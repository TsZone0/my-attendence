from flask import Flask, render_template, Response, request, jsonify
import mysql.connector
from datetime import datetime
import cv2
import face_recognition
import numpy as np
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --- Database Connection ---
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Shivam@555",
        database="attendance_system"
    )

# --- Video Camera ---
camera = cv2.VideoCapture(0)

# Dummy known face (replace with real images later)
known_face_encodings = []
known_face_names = []

# Load a sample known image (optional)
# image = face_recognition.load_image_file("shivam.jpg")
# known_face_encodings.append(face_recognition.face_encodings(image)[0])
# known_face_names.append("Shivam")

def gen_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break
        else:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                name = "Unknown"

                if True in matches:
                    first_match_index = matches.index(True)
                    name = known_face_names[first_match_index]

                    # Save attendance in DB
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO attendance (student_id, student_name, timestamp, type) VALUES (%s, %s, %s, %s)",
                        ("101", name, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), "IN")
                    )
                    conn.commit()
                    cursor.close()
                    conn.close()

                # Draw box
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(frame, name, (left, top - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

            # Convert frame to bytes
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('face.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# API to fetch attendance
@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM attendance ORDER BY timestamp DESC")
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({"success": True, "data": records})

if __name__ == "__main__":
    app.run(debug=True)
