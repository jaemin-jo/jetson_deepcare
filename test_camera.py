#!/usr/bin/env python3
"""
Camera Test Script for DeepCare AI
Tests Logitech C270 webcam functionality on Jetson AGX Orin
"""

import cv2
import sys
import time


def list_cameras():
    """사용 가능한 카메라 장치 나열"""
    print("\n🔍 사용 가능한 카메라 검색 중...\n")
    
    available_cameras = []
    
    for i in range(10):  # 0-9까지 확인
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                h, w = frame.shape[:2]
                print(f"  ✓ 카메라 {i}: 해상도 {w}x{h}")
                available_cameras.append(i)
            cap.release()
    
    if not available_cameras:
        print("  ✗ 사용 가능한 카메라가 없습니다!")
    
    print()
    return available_cameras


def test_camera_basic(camera_id=0):
    """기본 카메라 테스트"""
    print(f"\n📹 카메라 {camera_id} 기본 테스트 시작...\n")
    
    cap = cv2.VideoCapture(camera_id)
    
    if not cap.isOpened():
        print(f"✗ 카메라 {camera_id}를 열 수 없습니다!")
        return False
    
    # 카메라 정보 출력
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    print(f"카메라 정보:")
    print(f"  해상도: {width}x{height}")
    print(f"  FPS: {fps}")
    print(f"  백엔드: {cap.getBackendName()}")
    
    # 몇 프레임 캡처 테스트
    print(f"\n프레임 캡처 테스트 (10프레임)...")
    
    success_count = 0
    start_time = time.time()
    
    for i in range(10):
        ret, frame = cap.read()
        if ret:
            success_count += 1
        time.sleep(0.1)
    
    elapsed = time.time() - start_time
    
    print(f"  ✓ {success_count}/10 프레임 성공")
    print(f"  ⏱️  소요 시간: {elapsed:.2f}초")
    
    cap.release()
    
    return success_count == 10


def test_camera_display(camera_id=0, duration=30):
    """카메라 영상 디스플레이 테스트"""
    print(f"\n📺 카메라 {camera_id} 영상 디스플레이 테스트")
    print(f"   {duration}초간 실행됩니다. 'q' 키로 종료할 수 있습니다.\n")
    
    cap = cv2.VideoCapture(camera_id)
    
    if not cap.isOpened():
        print(f"✗ 카메라 {camera_id}를 열 수 없습니다!")
        return False
    
    # 해상도 설정
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    start_time = time.time()
    frame_count = 0
    
    print("📹 카메라 영상 표시 중... (q를 눌러 종료)")
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("✗ 프레임을 읽을 수 없습니다!")
                break
            
            frame_count += 1
            
            # FPS 계산
            elapsed = time.time() - start_time
            current_fps = frame_count / elapsed if elapsed > 0 else 0
            
            # 정보 오버레이
            info_text = f"FPS: {current_fps:.1f} | Frame: {frame_count}"
            cv2.putText(
                frame, info_text, (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
            )
            
            time_text = f"Time: {elapsed:.1f}s / {duration}s"
            cv2.putText(
                frame, time_text, (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
            )
            
            # 화면 표시
            cv2.imshow(f'Camera {camera_id} Test', frame)
            
            # 종료 조건
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n✓ 사용자가 종료를 요청했습니다.")
                break
            
            if elapsed >= duration:
                print(f"\n✓ {duration}초 테스트 완료")
                break
    
    except KeyboardInterrupt:
        print("\n✓ Ctrl+C로 종료")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
    
    # 결과 출력
    print(f"\n테스트 결과:")
    print(f"  총 프레임: {frame_count}")
    print(f"  평균 FPS: {frame_count / elapsed:.2f}")
    print(f"  소요 시간: {elapsed:.2f}초")
    
    return True


def test_camera_snapshot(camera_id=0, output_dir="/home/jaemin/deepcare_ai/data/images"):
    """카메라 스냅샷 테스트"""
    print(f"\n📸 카메라 {camera_id} 스냅샷 테스트\n")
    
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    cap = cv2.VideoCapture(camera_id)
    
    if not cap.isOpened():
        print(f"✗ 카메라 {camera_id}를 열 수 없습니다!")
        return False
    
    # 몇 프레임 읽어서 안정화
    for _ in range(10):
        cap.read()
    
    # 스냅샷 촬영
    ret, frame = cap.read()
    
    if ret:
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"test_snapshot_{timestamp}.jpg"
        filepath = os.path.join(output_dir, filename)
        
        cv2.imwrite(filepath, frame)
        
        print(f"✓ 스냅샷 저장: {filepath}")
        print(f"  해상도: {frame.shape[1]}x{frame.shape[0]}")
        print(f"  파일 크기: {os.path.getsize(filepath)} bytes")
    else:
        print("✗ 스냅샷 촬영 실패!")
    
    cap.release()
    
    return ret


def main():
    """메인 테스트 함수"""
    print("=" * 60)
    print("🎥 DeepCare AI - Camera Test Script")
    print("   Logitech C270 Webcam Test for Jetson AGX Orin")
    print("=" * 60)
    
    # 1. 카메라 검색
    cameras = list_cameras()
    
    if not cameras:
        print("❌ 테스트를 진행할 수 없습니다. 카메라를 연결하세요.")
        return
    
    # 기본 카메라 ID
    camera_id = cameras[0]
    
    # 2. 기본 테스트
    if not test_camera_basic(camera_id):
        print("❌ 기본 테스트 실패")
        return
    
    # 3. 스냅샷 테스트
    if not test_camera_snapshot(camera_id):
        print("❌ 스냅샷 테스트 실패")
        return
    
    # 4. 디스플레이 테스트 (선택)
    print("\n" + "=" * 60)
    response = input("📺 영상 디스플레이 테스트를 진행하시겠습니까? (y/N): ")
    
    if response.lower() == 'y':
        test_camera_display(camera_id, duration=30)
    else:
        print("✓ 디스플레이 테스트 건너뛰기")
    
    print("\n" + "=" * 60)
    print("✅ 모든 카메라 테스트 완료!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

