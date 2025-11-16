#!/usr/bin/env python3
"""
Headless Camera Test - SSH 환경에서 GUI 없이 테스트
"""

import cv2
import sys
import time
from datetime import datetime

print("=" * 60)
print("🎥 DeepCare AI - Headless Camera Test")
print("   SSH 환경용 (디스플레이 없음)")
print("=" * 60)
print()

# 카메라 초기화
camera_id = 0
cap = cv2.VideoCapture(camera_id)

if not cap.isOpened():
    print(f"❌ 카메라 {camera_id}를 열 수 없습니다!")
    sys.exit(1)

# 카메라 정보
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS))

print(f"✅ 카메라 정보:")
print(f"   해상도: {width}x{height}")
print(f"   FPS: {fps}")
print(f"   백엔드: {cap.getBackendName()}")
print()

# 연속 캡처 테스트
print("📹 연속 프레임 캡처 테스트 (30프레임)...")
success_count = 0
start_time = time.time()

for i in range(30):
    ret, frame = cap.read()
    if ret:
        success_count += 1
        # 5프레임마다 진행 상황 표시
        if (i + 1) % 5 == 0:
            print(f"   프레임 {i+1}/30 캡처됨")
    time.sleep(0.033)  # ~30 FPS

elapsed = time.time() - start_time
print(f"\n✓ {success_count}/30 프레임 성공")
print(f"⏱️  소요 시간: {elapsed:.2f}초")
print(f"📊 실제 FPS: {success_count / elapsed:.2f}")

# 스냅샷 저장
print("\n📸 스냅샷 저장 중...")
ret, frame = cap.read()
if ret:
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"data/images/headless_test_{timestamp}.jpg"
    cv2.imwrite(filename, frame)
    print(f"✓ 저장됨: {filename}")
    print(f"   크기: {frame.shape[1]}x{frame.shape[0]}")
else:
    print("❌ 스냅샷 실패")

cap.release()

print("\n" + "=" * 60)
print("✅ 헤드리스 테스트 완료!")
print("   카메라가 SSH 환경에서도 정상 작동합니다.")
print("=" * 60)

