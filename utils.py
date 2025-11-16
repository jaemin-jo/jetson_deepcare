"""
Utility functions for DeepCare AI
Common helper functions used across modules
"""

import os
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging


# 로깅 설정
def setup_logger(name: str, log_file: str = None, level=logging.INFO):
    """
    로거 설정
    Args:
        name: 로거 이름
        log_file: 로그 파일 경로 (None이면 콘솔만)
        level: 로깅 레벨
    Returns:
        logging.Logger: 설정된 로거
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 포매터
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 콘솔 핸들러
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 파일 핸들러 (선택사항)
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


# 시간 관련
def get_timestamp(format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    현재 타임스탬프 반환
    Args:
        format: 시간 포맷 문자열
    Returns:
        str: 포맷된 타임스탬프
    """
    return datetime.now().strftime(format)


def get_timestamp_filename(prefix: str = "", suffix: str = "") -> str:
    """
    타임스탬프 기반 파일명 생성
    Args:
        prefix: 접두사
        suffix: 접미사 (확장자 포함)
    Returns:
        str: 파일명
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}{timestamp}{suffix}"


class Timer:
    """간단한 타이머 클래스"""
    
    def __init__(self):
        self.start_time = None
        self.elapsed = 0
    
    def start(self):
        """타이머 시작"""
        self.start_time = time.time()
    
    def stop(self) -> float:
        """타이머 정지 및 경과 시간 반환"""
        if self.start_time:
            self.elapsed = time.time() - self.start_time
            self.start_time = None
            return self.elapsed
        return 0
    
    def get_elapsed(self) -> float:
        """현재 경과 시간 반환 (정지하지 않음)"""
        if self.start_time:
            return time.time() - self.start_time
        return self.elapsed


# 파일 I/O
def save_json(data: Any, filepath: str, indent: int = 2):
    """
    JSON 파일 저장
    Args:
        data: 저장할 데이터
        filepath: 파일 경로
        indent: 들여쓰기
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)


def load_json(filepath: str) -> Any:
    """
    JSON 파일 로드
    Args:
        filepath: 파일 경로
    Returns:
        로드된 데이터
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def ensure_dir(directory: str):
    """
    디렉토리가 없으면 생성
    Args:
        directory: 디렉토리 경로
    """
    os.makedirs(directory, exist_ok=True)


# 설정 관리
class Config:
    """설정 관리 클래스"""
    
    def __init__(self, config_file: str = None):
        self.config_file = config_file
        self.data = {}
        
        if config_file and os.path.exists(config_file):
            self.load()
    
    def load(self):
        """설정 파일 로드"""
        if self.config_file:
            self.data = load_json(self.config_file)
    
    def save(self):
        """설정 파일 저장"""
        if self.config_file:
            save_json(self.data, self.config_file)
    
    def get(self, key: str, default=None):
        """설정값 가져오기"""
        return self.data.get(key, default)
    
    def set(self, key: str, value):
        """설정값 설정"""
        self.data[key] = value
    
    def update(self, updates: Dict):
        """여러 설정값 업데이트"""
        self.data.update(updates)


# 성능 모니터링
class PerformanceMonitor:
    """성능 모니터링 클래스"""
    
    def __init__(self, window_size: int = 30):
        """
        초기화
        Args:
            window_size: 평균 계산을 위한 윈도우 크기
        """
        self.window_size = window_size
        self.frame_times = []
        self.last_frame_time = time.time()
    
    def update(self):
        """프레임 업데이트"""
        current_time = time.time()
        frame_time = current_time - self.last_frame_time
        self.last_frame_time = current_time
        
        self.frame_times.append(frame_time)
        if len(self.frame_times) > self.window_size:
            self.frame_times.pop(0)
    
    def get_fps(self) -> float:
        """현재 FPS 반환"""
        if not self.frame_times:
            return 0.0
        
        avg_frame_time = sum(self.frame_times) / len(self.frame_times)
        return 1.0 / avg_frame_time if avg_frame_time > 0 else 0.0
    
    def get_avg_frame_time(self) -> float:
        """평균 프레임 시간 반환 (ms)"""
        if not self.frame_times:
            return 0.0
        
        return (sum(self.frame_times) / len(self.frame_times)) * 1000


# 데이터 검증
def validate_camera_id(camera_id: int) -> bool:
    """
    카메라 ID 유효성 검사
    Args:
        camera_id: 카메라 장치 ID
    Returns:
        bool: 유효 여부
    """
    import cv2
    cap = cv2.VideoCapture(camera_id)
    is_valid = cap.isOpened()
    cap.release()
    return is_valid


def get_available_cameras(max_check: int = 10) -> List[int]:
    """
    사용 가능한 카메라 ID 목록 반환
    Args:
        max_check: 확인할 최대 장치 번호
    Returns:
        List[int]: 사용 가능한 카메라 ID 리스트
    """
    import cv2
    available = []
    
    for i in range(max_check):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                available.append(i)
        cap.release()
    
    return available


# 문자열 처리
def truncate_string(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    문자열 자르기
    Args:
        text: 입력 문자열
        max_length: 최대 길이
        suffix: 접미사
    Returns:
        str: 잘린 문자열
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_duration(seconds: float) -> str:
    """
    초를 시:분:초 형식으로 변환
    Args:
        seconds: 초
    Returns:
        str: 포맷된 문자열
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"


# 시스템 정보
def get_system_info() -> Dict:
    """
    시스템 정보 반환
    Returns:
        Dict: 시스템 정보
    """
    import platform
    import psutil
    
    info = {
        'platform': platform.platform(),
        'python_version': platform.python_version(),
        'cpu_count': psutil.cpu_count(),
        'memory_total': psutil.virtual_memory().total,
        'memory_available': psutil.virtual_memory().available,
    }
    
    # Jetson 정보 (가능한 경우)
    try:
        with open('/etc/nv_tegra_release', 'r') as f:
            info['jetson_version'] = f.read().strip()
    except:
        pass
    
    return info


if __name__ == "__main__":
    # 유틸리티 테스트
    print("=== DeepCare AI Utils Test ===\n")
    
    # 타이머 테스트
    print("1. Timer test:")
    timer = Timer()
    timer.start()
    time.sleep(1)
    elapsed = timer.stop()
    print(f"   Elapsed: {elapsed:.2f}s\n")
    
    # 타임스탬프 테스트
    print("2. Timestamp test:")
    print(f"   Current: {get_timestamp()}")
    print(f"   Filename: {get_timestamp_filename('test_', '.jpg')}\n")
    
    # 성능 모니터 테스트
    print("3. Performance monitor test:")
    monitor = PerformanceMonitor()
    for _ in range(10):
        time.sleep(0.033)  # ~30 FPS
        monitor.update()
    print(f"   FPS: {monitor.get_fps():.2f}")
    print(f"   Avg frame time: {monitor.get_avg_frame_time():.2f}ms\n")
    
    # 카메라 검색
    print("4. Available cameras:")
    cameras = get_available_cameras()
    print(f"   Found: {cameras}\n")
    
    # 시스템 정보
    print("5. System info:")
    info = get_system_info()
    for key, value in info.items():
        print(f"   {key}: {value}")
    
    print("\n✓ Utils test completed")

