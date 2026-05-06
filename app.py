from flask import Flask, request, jsonify
from models import db, User, Patient, Analysis, SupportTicket
from werkzeug.security import generate_password_hash, check_password_hash
import os
import random
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///digital_shade.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db.init_app(app)

with app.app_context():
    db.create_all()

# --- Auth Endpoints ---

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"message": "User already exists"}), 400
    
    hashed_pw = generate_password_hash(data['password'])
    new_user = User(
        email=data['email'], 
        password=hashed_pw,
        name=data.get('name', ''),
        phone=data.get('phone', ''),
        experience=data.get('experience', '')
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User created successfully"}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    if user and check_password_hash(user.password, data['password']):
        return jsonify({
            "message": "Login successful",
            "user": {
                "email": user.email,
                "name": user.name,
                "phone": user.phone,
                "experience": user.experience,
                "patients": user.patients_count,
                "scans": user.scans_count
            }
        }), 200
    return jsonify({"message": "Invalid credentials"}), 401

@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    # In a real app, send OTP email
    return jsonify({"message": "OTP sent to your email"}), 200

@app.route('/verify-otp', methods=['POST'])
def verify_otp():
    return jsonify({"message": "OTP verified"}), 200

@app.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    if user:
        user.password = generate_password_hash(data['password'])
        db.session.commit()
        return jsonify({"message": "Password reset successful"}), 200
    return jsonify({"message": "User not found"}), 404

# --- Patient Endpoints ---

@app.route('/add-patient', methods=['POST'])
def add_patient():
    data = request.json
    new_patient = Patient(patient_id=data['patient_id'], name=data.get('name', ''))
    db.session.add(new_patient)
    db.session.commit()
    return jsonify({"message": "Patient added"}), 201

@app.route('/patients', methods=['GET'])
def get_patients():
    patients = Patient.query.all()
    return jsonify([{
        "patient_id": p.patient_id,
        "name": p.name,
        "created_at": p.created_at.strftime("%Y-%m-%d"),
        "status": p.status
    } for p in patients])

@app.route('/patient/<id>', methods=['GET'])
def get_patient(id):
    p = Patient.query.filter_by(patient_id=id).first()
    if p:
        return jsonify({"patient_id": p.patient_id, "name": p.name, "status": p.status})
    return jsonify({"message": "Not found"}), 404

# --- Analysis Endpoints ---

@app.route('/upload-image', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({"message": "No image part"}), 400
    file = request.files['image']
    filename = f"{datetime.now().timestamp()}_{file.filename}"
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    return jsonify({"image_path": filename}), 200

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    # Simulate AI Analysis
    shades = ["A1", "A2", "A3", "B1", "B2", "C1", "D2"]
    res = {
        "shade": random.choice(shades),
        "confidence": random.randint(85, 98),
        "regions": {
            "cervical": random.choice(shades),
            "middle": random.choice(shades),
            "incisal": random.choice(shades)
        },
        "alternatives": random.sample(shades, 2),
        "notes": "Good match for natural shade",
        "patient_id": data.get('patient_id', 'Unknown'),
        "date": datetime.now().strftime("%Y-%m-%d")
    }
    
    # Save to history
    new_analysis = Analysis(
        patient_id=res['patient_id'],
        shade=res['shade'],
        confidence=res['confidence'],
        cervical=res['regions']['cervical'],
        middle=res['regions']['middle'],
        incisal=res['regions']['incisal'],
        alternatives=",".join(res['alternatives']),
        notes=res['notes'],
        image_path=data.get('image_path', '')
    )
    db.session.add(new_analysis)
    db.session.commit()
    
    return jsonify(res)

@app.route('/history', methods=['GET'])
def get_history():
    history = Analysis.query.order_by(Analysis.date.desc()).all()
    return jsonify([{
        "patient_id": h.patient_id,
        "date": h.date.strftime("%Y-%m-%d"),
        "shade": h.shade,
        "confidence": h.confidence,
        "regions": {"cervical": h.cervical, "middle": h.middle, "incisal": h.incisal},
        "alternatives": h.alternatives.split(","),
        "notes": h.notes
    } for h in history])

# --- Support Endpoints ---

@app.route('/contact', methods=['POST'])
def contact():
    data = request.json
    new_ticket = SupportTicket(name=data['name'], email=data['email'], message=data['message'])
    db.session.add(new_ticket)
    db.session.commit()
    return jsonify({"message": "Support request sent"}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
