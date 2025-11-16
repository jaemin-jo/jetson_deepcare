"""
DeepStream Face and Person Detection Module
Uses OpenCV with cascade classifiers as fallback until DeepStream is configured
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import os


class FaceDetector:
    """얼굴 및 사람 감지를 위한 클래스"""
    
    def __init__(self, camera_id: int = 0):
        """
        초기화
        Args:
            camera_id: 카메라 장치 ID (기본값: 0)
        """
        self.camera_id = camera_id
        self.cap = None
        
        # Haar Cascade 분류기 로드 (OpenCV 내장)
        cascade_path = cv2.data.haarcascades
        self.face_cascade = cv2.CascadeClassifier(
            os.path.join(cascade_path, 'haarcascade_frontalface_default.xml')
        )
        self.eye_cascade = cv2.CascadeClassifier(
            os.path.join(cascade_path, 'haarcascade_eye.xml')
        )
        
        # TODO: DeepStream 통합 시 여기에 DeepStream 파이프라인 초기화 추가
        self.use_deepstream = False
        
    def initialize_camera(self) -> bool:
        """
        카메라 초기화
        Returns:
            bool: 초기화 성공 여부
        """
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            if not self.cap.isOpened():
                print(f"Error: Cannot open camera {self.camera_id}")
                return False
            
            # 카메라 설정
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            print(f"Camera {self.camera_id} initialized successfully")
            return True
            
        except Exception as e:
            print(f"Error initializing camera: {e}")
            return False
    
    def detect_faces(self, frame: np.ndarray) -> List[Dict]:
        """
        프레임에서 얼굴 감지
        Args:
            frame: 입력 이미지 프레임 (numpy array)
        Returns:
            List[Dict]: 감지된 얼굴 정보 리스트
                [{'bbox': (x, y, w, h), 'confidence': float, 'has_eyes': bool}, ...]
        """
        if frame is None:
            return []
        
        # 그레이스케일 변환
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 얼굴 감지
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        face_list = []
        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            
            # 얼굴 영역 내에서 눈 감지
            eyes = self.eye_cascade.detectMultiScale(roi_gray)
            has_eyes = len(eyes) >= 2
            
            face_info = {
                'bbox': (int(x), int(y), int(w), int(h)),
                'confidence': 0.85 if has_eyes else 0.6,  # 눈이 감지되면 신뢰도 높임
                'has_eyes': has_eyes,
                'center': (int(x + w/2), int(y + h/2))
            }
            face_list.append(face_info)
        
        return face_list
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        카메라에서 프레임 캡처
        Returns:
            Optional[np.ndarray]: 캡처된 프레임 또는 None
        """
        if self.cap is None or not self.cap.isOpened():
            print("Error: Camera not initialized")
            return None
        
        ret, frame = self.cap.read()
        if not ret:
            print("Error: Failed to capture frame")
            return None
        
        return frame
    
    def draw_detections(self, frame: np.ndarray, faces: List[Dict]) -> np.ndarray:
        """
        프레임에 감지 결과 그리기
        Args:
            frame: 원본 프레임
            faces: 감지된 얼굴 리스트
        Returns:
            np.ndarray: 감지 결과가 그려진 프레임
        """
        result_frame = frame.copy()
        
        for face in faces:
            x, y, w, h = face['bbox']
            confidence = face['confidence']
            
            # 얼굴 박스 그리기
            color = (0, 255, 0) if face['has_eyes'] else (0, 255, 255)
            cv2.rectangle(result_frame, (x, y), (x+w, y+h), color, 2)
            
            # 신뢰도 표시
            label = f"Face: {confidence:.2f}"
            cv2.putText(
                result_frame, label, (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2
            )
        
        # 감지된 얼굴 수 표시
        info_text = f"Detected: {len(faces)} face(s)"
        cv2.putText(
            result_frame, info_text, (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
        )
        
        return result_frame
    
    def release(self):
        """리소스 해제"""
        if self.cap is not None:
            self.cap.release()
            print("Camera released")


def test_camera():
    """카메라 테스트 함수"""
    detector = FaceDetector(camera_id=0)
    
    if not detector.initialize_camera():
        print("Failed to initialize camera")
        return
    
    print("Press 'q' to quit")
    
    try:
        while True:
            frame = detector.capture_frame()
            if frame is None:
                break
            
            # 얼굴 감지
            faces = detector.detect_faces(frame)
            
            # 결과 그리기
            result = detector.draw_detections(frame, faces)
            
            # 화면에 표시
            cv2.imshow('DeepCare AI - Face Detection', result)
            
            # 'q' 키로 종료
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        detector.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    test_camera()

