import cv2
import mediapipe as mp
import numpy as np

def analyze_posture_eye_contact():
    try:
        # Initialize MediaPipe solutions
        mp_pose = mp.solutions.pose
        mp_face_mesh = mp.solutions.face_mesh
        mp_holistic = mp.solutions.holistic

        pose = mp_pose.Pose()
        face_mesh = mp_face_mesh.FaceMesh()
        holistic = mp_holistic.Holistic()

        # OpenCV Video Capture
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            raise RuntimeError("❌ Error: Unable to access webcam.")

        ret, frame = cap.read()
        if not ret:
            raise RuntimeError("❌ Error: Failed to capture frame.")

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process Image for Posture & Eye Contact
        results_pose = pose.process(image)
        results_face = face_mesh.process(image)
        results_holistic = holistic.process(image)

        # Initialize Scores
        posture_score = 100  
        eye_contact_score = 100

        # ===========================
        # 🏋️ **Posture Analysis**
        # ===========================
        if results_pose.pose_landmarks:
            landmarks = results_pose.pose_landmarks.landmark

            left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
            left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
            right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]

            # **Shoulder Alignment**
            shoulder_diff = abs(left_shoulder.y - right_shoulder.y)
            if shoulder_diff > 0.05:
                posture_score -= 10  # Misaligned shoulders

            # **Spine Curvature**
            spine_curve = abs((left_shoulder.y + right_shoulder.y) / 2 - (left_hip.y + right_hip.y) / 2)
            if spine_curve > 0.10:
                posture_score -= 10  # Slouching detected

        else:
            posture_score -= 20  # No pose detected

        # ===========================
        # 👀 **Eye Contact Analysis**
        # ===========================
        if results_face.multi_face_landmarks:
            face_landmarks = results_face.multi_face_landmarks[0].landmark

            # **Calculate Eye Gaze Center**
            left_eye_x = (face_landmarks[33].x + face_landmarks[133].x) / 2
            right_eye_x = (face_landmarks[362].x + face_landmarks[263].x) / 2
            gaze_center = (left_eye_x + right_eye_x) / 2

            # **Check if Gaze is Centered**
            if abs(gaze_center - 0.5) > 0.1:
                eye_contact_score -= 30  # Not looking at the center

        else:
            eye_contact_score -= 30  # No face detected

        # ===========================
        # 🚀 **Ensure Scores Stay Within 0-100**
        # ===========================
        posture_score = max(0, min(100, posture_score))
        eye_contact_score = max(0, min(100, eye_contact_score))

        return posture_score, eye_contact_score  

    except Exception as e:
        print(f"❌ Error: {e}")
        return None, None  

    finally:
        cap.release()
