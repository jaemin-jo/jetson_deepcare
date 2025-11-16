"""
LLaVA / NanoVLM Image Understanding Module
Uses multimodal models to describe scenes and analyze situations
"""

import os
import subprocess
import base64
from typing import Optional, Dict
from PIL import Image
import numpy as np
import cv2


class SceneAnalyzer:
    """LLaVA/NanoVLM을 사용한 장면 분석 클래스"""
    
    def __init__(self, use_llava: bool = True):
        """
        초기화
        Args:
            use_llava: True면 LLaVA 사용, False면 간단한 규칙 기반 분석
        """
        self.use_llava = use_llava
        self.last_description = ""
        
        # 환경 변수에서 모델 경로 가져오기
        self.llava_model_path = os.getenv('LLAVA_MODEL_PATH', '')
        self.llava_mmproj_path = os.getenv('LLAVA_MMPROJ_PATH', '')
        
    def analyze_scene(self, image: np.ndarray, faces: list) -> Dict:
        """
        장면 분석
        Args:
            image: 분석할 이미지 (numpy array)
            faces: 감지된 얼굴 정보 리스트
        Returns:
            Dict: 분석 결과
                {
                    'description': str,  # 장면 설명
                    'person_count': int,  # 사람 수
                    'risk_level': str,  # 위험도 ('normal', 'caution', 'danger')
                    'suggestions': List[str]  # 제안사항
                }
        """
        person_count = len(faces)
        
        if self.use_llava and self._is_llava_available():
            description = self._analyze_with_llava(image)
        else:
            description = self._analyze_simple(image, faces)
        
        # 위험도 평가
        risk_level = self._assess_risk(person_count, description)
        
        # 제안사항 생성
        suggestions = self._generate_suggestions(person_count, risk_level)
        
        result = {
            'description': description,
            'person_count': person_count,
            'risk_level': risk_level,
            'suggestions': suggestions,
            'timestamp': self._get_timestamp()
        }
        
        self.last_description = description
        return result
    
    def _is_llava_available(self) -> bool:
        """LLaVA 모델 사용 가능 여부 확인"""
        return (
            os.path.exists(self.llava_model_path) and 
            os.path.exists(self.llava_mmproj_path)
        )
    
    def _analyze_with_llava(self, image: np.ndarray) -> str:
        """
        LLaVA를 사용한 장면 분석
        Args:
            image: 입력 이미지
        Returns:
            str: 장면 설명
        """
        # 임시 이미지 저장
        temp_image_path = '/tmp/deepcare_temp_frame.jpg'
        cv2.imwrite(temp_image_path, image)
        
        try:
            # jetson-containers를 통한 LLaVA 실행
            prompt = "Describe what you see in this image. Focus on: 1) How many people are present, 2) What they are doing, 3) Any signs of distress or unusual behavior."
            
            # TODO: 실제 LLaVA 실행 명령어 (jetson-containers 사용)
            # 현재는 placeholder 반환
            return "장면 분석: LLaVA 모델을 통한 상세 분석이 필요합니다."
            
        except Exception as e:
            print(f"Error running LLaVA: {e}")
            return "LLaVA 분석 실패"
    
    def _analyze_simple(self, image: np.ndarray, faces: list) -> str:
        """
        간단한 규칙 기반 장면 분석
        Args:
            image: 입력 이미지
            faces: 감지된 얼굴 리스트
        Returns:
            str: 장면 설명
        """
        person_count = len(faces)
        
        if person_count == 0:
            return "현재 카메라 범위 내에 사람이 감지되지 않습니다."
        elif person_count == 1:
            face = faces[0]
            x, y = face['center']
            h, w = image.shape[:2]
            
            # 위치 판단
            if y < h * 0.3:
                position = "상단"
            elif y > h * 0.7:
                position = "하단"
            else:
                position = "중앙"
            
            return f"1명의 사람이 화면 {position}에 있습니다."
        else:
            return f"{person_count}명의 사람이 감지되었습니다."
    
    def _assess_risk(self, person_count: int, description: str) -> str:
        """
        위험도 평가
        Args:
            person_count: 감지된 사람 수
            description: 장면 설명
        Returns:
            str: 위험도 ('normal', 'caution', 'danger')
        """
        # 간단한 규칙 기반 평가
        danger_keywords = ['넘어짐', 'fall', '위험', 'danger', 'emergency']
        caution_keywords = ['혼자', 'alone', '움직임 없음', 'no movement']
        
        description_lower = description.lower()
        
        for keyword in danger_keywords:
            if keyword in description_lower:
                return 'danger'
        
        for keyword in caution_keywords:
            if keyword in description_lower:
                return 'caution'
        
        if person_count == 0:
            return 'caution'
        
        return 'normal'
    
    def _generate_suggestions(self, person_count: int, risk_level: str) -> list:
        """
        제안사항 생성
        Args:
            person_count: 사람 수
            risk_level: 위험도
        Returns:
            List[str]: 제안사항 리스트
        """
        suggestions = []
        
        if risk_level == 'danger':
            suggestions.append("⚠️ 긴급 상황이 감지되었습니다. 즉시 확인이 필요합니다.")
            suggestions.append("보호자에게 알림을 전송하세요.")
        elif risk_level == 'caution':
            suggestions.append("⚡ 주의가 필요한 상황입니다.")
            if person_count == 0:
                suggestions.append("어르신이 카메라 범위를 벗어났습니다.")
        else:
            suggestions.append("✅ 정상 상태입니다.")
        
        return suggestions
    
    def _get_timestamp(self) -> str:
        """현재 타임스탬프 반환"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def save_snapshot(self, image: np.ndarray, filename: str = None) -> str:
        """
        스냅샷 저장
        Args:
            image: 저장할 이미지
            filename: 파일명 (None이면 자동 생성)
        Returns:
            str: 저장된 파일 경로
        """
        if filename is None:
            from datetime import datetime
            filename = f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        
        save_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'images')
        os.makedirs(save_dir, exist_ok=True)
        
        filepath = os.path.join(save_dir, filename)
        cv2.imwrite(filepath, image)
        
        print(f"Snapshot saved: {filepath}")
        return filepath


def test_analyzer():
    """장면 분석기 테스트"""
    # 테스트 이미지 생성
    test_image = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(
        test_image, "Test Scene", (200, 240),
        cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3
    )
    
    # 분석기 초기화
    analyzer = SceneAnalyzer(use_llava=False)
    
    # 테스트 얼굴 데이터
    test_faces = [
        {'bbox': (200, 150, 100, 100), 'center': (250, 200), 'confidence': 0.9}
    ]
    
    # 장면 분석
    result = analyzer.analyze_scene(test_image, test_faces)
    
    print("=== Scene Analysis Result ===")
    print(f"Description: {result['description']}")
    print(f"Person Count: {result['person_count']}")
    print(f"Risk Level: {result['risk_level']}")
    print(f"Suggestions: {result['suggestions']}")
    print(f"Timestamp: {result['timestamp']}")
    
    # 스냅샷 저장
    analyzer.save_snapshot(test_image, 'test_snapshot.jpg')


if __name__ == "__main__":
    test_analyzer()

