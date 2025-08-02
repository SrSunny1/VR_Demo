import cv2
from cvzone.HandTrackingModule import HandDetector


detector = HandDetector(maxHands = 2, detectionCon = 0.7)

frame_path = 'two.jpg'

frame = cv2.imread(frame_path)

hands, frame = detector.findHands(frame)


if hands:
    for hand in hands:
        lmList = hand['lmList']
        bbox = hand['bbox']
        for idx, lm in enumerate (lmList):
            print(f"关键点{idx}: x={lm[0]}, y= {lm[1]}, z={lm[2]}")

cv2.imshow("img", frame)
cv2.waitKey(0)  # 等待按键按下
cv2.destroyAllWindows()  # 关闭所有窗口