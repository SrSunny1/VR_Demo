import cv2
import pyautogui
from cvzone.HandTrackingModule import HandDetector

# 初始化 HandDetector
detector = HandDetector(maxHands=1, detectionCon=0.8)

# 打开摄像头
cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # 设置视频帧宽度
cap.set(4, 720)   # 设置视频帧高度

# 屏幕尺寸
screen_width, screen_height = pyautogui.size()

# 鼠标移动的平滑系数
smoothing = 3
ploc_x, ploc_y = 0, 0  # 上一帧的鼠标位置
cloc_x, cloc_y = 0, 0  # 当前帧的鼠标位置

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # 检测手部关键点
    hands, frame = detector.findHands(frame, flipType=True)

    if hands:
        # 获取第一只手的关键点列表
        hand = hands[0]
        lmList = hand['lmList']

        # 获取食指指尖（关键点 8）的坐标
        x1, y1, _ = lmList[8]  # 食指指尖
        x2, y2, _ = lmList[12]  # 中指指尖

        # 将食指指尖坐标映射到屏幕坐标
        mouse_x = int((x1 / frame.shape[1]) * screen_width)
        mouse_y = int((y1 / frame.shape[0]) * screen_height)

        # 平滑鼠标移动
        cloc_x = ploc_x + (mouse_x - ploc_x) / smoothing
        cloc_y = ploc_y + (mouse_y - ploc_y) / smoothing

        # 移动鼠标
        pyautogui.moveTo(cloc_x, cloc_y)
        ploc_x, ploc_y = cloc_x, cloc_y

        # 检测食指和中指之间的距离
        fingers = detector.fingersUp(hand)
        if fingers[1] == 1 and fingers[2] == 0:  # 只有食指竖起
            # 点击鼠标左键
            pyautogui.click()

    # 显示画面
    cv2.imshow("Hand Mouse Control", frame)

    # 按下 'q' 键退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 释放资源
cap.release()
cv2.destroyAllWindows()