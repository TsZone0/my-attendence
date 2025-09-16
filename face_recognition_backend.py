from flask import Flask, render_template, request, jsonify
import base64
import os

# Create a Flask web application instance.
app = Flask(__name__)

# --- Function to load student data from a file ---
def load_students_from_file():
    """
    Loads student data from a text file named students.txt.
    The file should have one entry per line, formatted as:
    roll_number,student_name
    """
    students = {}
    file_path = 'students.txt'
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                # Remove leading/trailing whitespace and split by comma
                parts = line.strip().split(',', 1)
                if len(parts) == 2:
                    roll_number = parts[0].strip()
                    student_name = parts[1].strip()
                    students[roll_number] = student_name
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found. Please create it.")
    except Exception as e:
        print(f"Error loading students file: {e}")
    return students

# Load the student data when the application starts
MOCK_STUDENTS = load_students_from_file()
print("Students loaded from file:", MOCK_STUDENTS)


@app.route('/')
def attendance_panel():
    """
    Renders the 'face.html' template.
    """
    return render_template('face.html')

@app.route('/detect_face', methods=['POST'])
def detect_face():
    """
    This endpoint receives a base64 encoded image and simulates face detection.
    It is hardcoded to recognize 'student_shivam'.
    """
    try:
        data = request.json
        if not data or 'image_data' not in data:
            return jsonify({'error': 'No image data received'}), 400

        # --- SIMULATED FACE RECOGNITION LOGIC ---
        # This part simulates the face matching process.
        # It's hardcoded to return a successful match for 'student_shivam'.
        recognized_student_id = 'student_shivam'
        
        if recognized_student_id in MOCK_STUDENTS:
            student_name = MOCK_STUDENTS[recognized_student_id]
            # Success response with the detected information
            return jsonify({
                'success': True,
                'student_id': recognized_student_id,
                'student_name': student_name
            }), 200
        else:
            # Failure response if no face is recognized
            return jsonify({'success': False, 'message': 'Face not recognized.'}), 404
            
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'An internal server error occurred.'}), 500

# This block ensures the app runs only when the script is executed directly.
if __name__ == '__main__':
    app.run(debug=True)
