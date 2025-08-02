import cv2

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 1000)

# 初始化变量
r = 50
start_angle = 0
end_angle = 0
angle_add = 10

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    cv2.rectangle(frame, (10, 10), (800, 88), (0, 255, 0), cv2.FILLED)
    cv2.putText(frame, "roi区域内检测到", (11, 75), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)

    cv2.imshow("img", frame)

    # 按下 'q' 键退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 释放资源
cap.release()
cv2.destroyAllWindows()