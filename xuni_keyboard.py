import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np
from time import sleep
import cvzone
from pynput.keyboard import Controller

# 打开摄像头
cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # 设置视频帧宽度
cap.set(4, 720)  # 设置视频帧高度

# 初始化 HandDetector
detector = HandDetector(detectionCon=0.7, maxHands=2)  # 确保参数类型正确

keyboard = Controller()

#  字母键盘
keys = [
    ["Q", "W", "E", "r", "t", "Y", "U", "i", "O", "p"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", "Et"],
    ["Z", "X", "C", "V", "B", "n", "M", "(", ")", """"""]
]

class Button:
    def __init__(self, pos1, pos2, text):
        self.pos1 = pos1
        self.pos2 = pos2
        self.text = text


buttonlist = []
for i in range(len(keys)):
    for x, key in enumerate(keys[i]):
        # list.append()还可以增加类的，比如本文Buttton，如果不以Button类加进去，那么后面的button.pos1
        #等都没法表示，注意此处类的应用。 不用类也OK，改成button[0]也是可以的
        buttonlist.append(Button([100 * x + 50, 100 * i + 50], [100 * x + 125, 100 * i + 125], key))


# 画出字母键盘（虚拟键盘）
# def Draw_keys(frame, buttonlist):
#     for button in buttonlist:
#         x1, y1 = button.pos1
#         x2, y2 = button.pos2
#         text = button.text
#         if text == 'Et':
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), cv2.FILLED)
#             cv2.putText(frame, text, (x1 + 10, y1 + 50), cv2.FONT_HERSHEY_PLAIN, 3, (0, 0, 255), 3)
#         else:
#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), cv2.FILLED)
#             cv2.putText(frame, text, (x1 + 20, y1 + 66), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
#
#     return frame

#  画出透明的虚拟键盘
def Draw_keys(frame, buttonlist):
    New_frame = np.zeros_like(frame, np.uint8)
    for button in buttonlist:
        x1, y1 = button.pos1
        x2, y2 = button.pos2
        text = button.text

        cvzone.cornerRect(New_frame, (x1, y1, x2 - x1, y2 - y1), 30, 5, 0)
        if text == 'Et':
            cv2.rectangle(New_frame, (x1, y1), (x2, y2), (0, 255, 0), cv2.FILLED)
            cv2.putText(New_frame, text, (x1 + 10, y1 + 50), cv2.FONT_HERSHEY_PLAIN, 3, (0, 0, 255), 3)
        else:
            cv2.rectangle(New_frame, (x1, y1), (x2, y2), (0, 255, 0), cv2.FILLED)
            cv2.putText(New_frame, text, (x1 + 20, y1 + 66), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)

    out = frame.copy()
    alpha = 0.1
    mask = New_frame.astype(bool)
    out[mask] = cv2.addWeighted(frame, alpha, New_frame, 1-alpha, 0)[mask]

    return out

outputText = " "

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # 左右翻转视频画面，便于我操作。
    frame = cv2.flip(frame, 1)
    # 检测手部关键点
    hands, frame = detector.findHands(frame)
    # 画出虚拟键盘
    frame = Draw_keys(frame, buttonlist)
    # 画出输出字符串的背景矩形
    cv2.rectangle(frame, (50, 350), (1000, 450), (0, 255, 255), cv2.FILLED)

    # 获取手部关键点位置
    if hands:
        for hand in hands:
            lmList = hand['lmList']  # 获取第一只手的关键点列表 [x, y ,z] , z代表距离摄像头水平线的远近，越小越近
            bbox = hand['bbox']      # 获取第一只手的边界框  [x1, y1, x2, y2]
            if lmList:
                for button in buttonlist:
                    x1, y1 = button.pos1  # 左上角坐标
                    x2, y2 = button.pos2  # 右下角坐标
                    text = button.text  # 字母标签

                    # 计算食指和中指前端距离，索引分别为8和12
                    distance = int(np.sqrt((lmList[8][0] - lmList[12][0]) ** 2 + (lmList[8][1] - lmList[12][1]) ** 2))

                    # 判断是否点击
                    if x1 < lmList[8][0] < x2 and y1 < lmList[8][1] < y2 and distance < 55:

                        # 模拟键盘按键按下操作。它的作用是向操作系统发送一个虚拟的按键事件，就像用户实际按下了键盘上的某个键一样
                        # 如果加上下一行代码，会导致操作系统阻塞，而不能执行下一行矩形代码。
                        # keyboard.press(text)  #
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), cv2.FILLED)
                        cv2.putText(frame, text, (x1 + 20, y1 + 66), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)

                        outputText += button.text
                        sleep(0.25)

                        # 注意休眠位置，防止因为读帧太快导致重复读，休眠可以给手移动的时间，如果不休眠，这一帧手在什么地方
                        # 下一帧手还在附近，会导致一直读同一个字母

   # 这句位置也容易出错，上面循环把这一帧的所有字母判别一遍之后如果找到text就加入outputText
   # 然后跳出循环输出字符串，之所以会出现一个一个输的情况是因为前面重复的被覆盖掉了，只有最新出现的text才后不被覆盖
   # 从而出现一种每次都只出现最新的text的错觉。
    cv2.putText(frame, outputText, (60, 425), cv2.FONT_HERSHEY_PLAIN, 4, (0, 255, 0), 4)


    # 显示图像
    cv2.imshow("Hand Tracking", frame)

    # 按下 'q' 键退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 释放资源
cap.release()
cv2.destroyAllWindows()