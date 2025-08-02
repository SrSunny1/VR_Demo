from ultralytics import YOLO
import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np
from time import sleep

# 加载目标检测模型
model = YOLO("yolov8n.pt")

# 初始化手部检测器
detector = HandDetector(maxHands=2, detectionCon=0.7)

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 1000)

# 初始化变量
r = 50
start_angle = 0
end_angle = 0
angle_add = 10

cls_id = 0

distance_left = 0
distance_right = 0

output_text = set()
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # 手检测
    hands, frame = detector.findHands(frame)  # 注意此句代码要在画图之前，要不手检测会被图遮挡干扰
    # frame = cv2.flip(frame, 1)

    # 绘制绿色矩形背景
    cv2.rectangle(frame, (10, 10), (800, 88), (0, 255, 0), cv2.FILLED)

    # 初始化手部坐标
    x1, y1, x2, y2 = None, None, None, None

    # 初始化输出字符坐标
    m = 11
    n = 75

    if hands:
        for hand in hands:
            lmList = hand["lmList"]
            hand_type = hand["type"]
            if hand_type == "Right":
                x1 = lmList[8][0]
                y1 = lmList[8][1]
                distance_right = int(np.sqrt((lmList[8][0] - lmList[12][0]) ** 2 + (lmList[8][1] - lmList[12][1]) ** 2))

            if hand_type == "Left":
                x2 = lmList[8][0]
                y2 = lmList[8][1]
                distance_left = int(np.sqrt((lmList[8][0] - lmList[12][0]) ** 2 + (lmList[8][1] - lmList[12][1]) ** 2))

        # 检查坐标是否已定义
        if x1 is not None and y1 is not None and x2 is not None and y2 is not None:
            if distance_right < 25 and distance_left < 25:
                # 绘制圆弧
                if end_angle < 360:
                    end_angle += angle_add

                    cv2.ellipse(frame, (x1, y1), (r, r), 0, start_angle, end_angle, (0, 0, 255), 8)
                    cv2.ellipse(frame, (x2, y2), (r, r), 0, start_angle, end_angle, (0, 0, 255), 8)


                # 绘制矩形
                if end_angle >= 340:  # ‘加载'完毕画出可视化图
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                    cv2.circle(frame, (x1, y1), r, (0, 0, 255), 8)
                    cv2.circle(frame, (x2, y2), r, (0, 0, 255), 8)

                # 定义 ROI 区域
                roi_x1 = min(x1, x2)
                roi_y1 = min(y1, y2)
                roi_x2 = max(x1, x2)
                roi_y2 = max(y1, y2)

                # 检查 ROI 区域是否有效
                if roi_x1 >= roi_x2 or roi_y1 >= roi_y2:
                    print("Invalid ROI coordinates. Skipping frame.")
                    continue

                # 裁剪 ROI 区域
                roi_frame = frame[roi_y1:roi_y2, roi_x1:roi_x2]

                # 检查 ROI 是否为空
                if roi_frame.size == 0:
                    print("Empty ROI. Skipping frame.")
                    continue

                # 在 ROI 区域内运行 YOLOv8 检测
                if end_angle >= 350:
                    results = model(roi_frame)

                    # 检查是否有检测到目标
                    if len(results[0].boxes) == 0:
                        print("No")  # 没有检测到目标
                    else:
                        # 解析检测结果
                        for result in results:
                            for box in result.boxes:
                                x1, y1, x2, y2 = map(int, box.xyxy[0])  # 检测框坐标
                                conf = float(box.conf)
                                cls_id = box.cls

                                x1_frame = int(x1) + roi_x1
                                y1_frame = int(y1) + roi_y1
                                x2_frame = int(x2) + roi_x1
                                y2_frame = int(y2) + roi_y1

                                # 在原始帧上绘制检测框
                                cv2.rectangle(frame, (x1_frame, y1_frame), (x2_frame, y2_frame), (255, 0, 0), 2)
                                label = f"{model.names[int(cls_id)]} {conf:.2f}"
                                cv2.putText(frame, label, (x1_frame, y1_frame - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                                name = model.names[int(cls_id)]
                                if name not in output_text:
                                    output_text.add(name)

                        for out in output_text:
                            t_size = cv2.getTextSize(out, cv2.FONT_HERSHEY_PLAIN, 3, 4)[0]
                            width = t_size[0]
                            height = t_size[1]
                            cv2.putText(frame, out, (m, n), cv2.FONT_HERSHEY_PLAIN, 3, (0, 0, 255), 4)
                            m += (width + 5)

            if distance_right > 40 and distance_left > 40:  # 松手（应放在循环外）
                end_angle = 0
                output_text = set()

    # 显示画面
    cv2.imshow("img", frame)

    # 按下 'q' 键退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 释放资源
cap.release()
cv2.destroyAllWindows()