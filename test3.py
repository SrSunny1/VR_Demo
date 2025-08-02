import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# 打开摄像头
cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # 设置视频帧宽度
cap.set(4, 1000)  # 设置视频帧高度

# 初始化变量
r = 50
start_angle = 0
end_angle = 0
angle_add = 10

# 设置中文字体路径（需要指定支持中文的字体文件）
font_path = "simsun.ttc"  # 例如宋体字体文件路径
font_size = 40  # 字体大小
font = ImageFont.truetype(font_path, font_size)  # 加载字体

def put_chinese_text(image, text, position, font, color):
    """
    在图像上绘制中文文本
    :param image: OpenCV 图像
    :param text: 中文文本
    :param position: 文本位置 (x, y)
    :param font: PIL 字体对象
    :param color: 文本颜色 (B, G, R)
    :return: 绘制后的图像
    """
    # 将 OpenCV 图像转换为 PIL 图像
    image_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(image_pil)

    # 绘制文本
    draw.text(position, text, font=font, fill=color)

    # 将 PIL 图像转换回 OpenCV 图像
    return cv2.cvtColor(np.array(image_pil), cv2.COLOR_RGB2BGR)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # 绘制绿色矩形背景
    cv2.rectangle(frame, (10, 10), (800, 88), (0, 255, 0), cv2.FILLED)

    # 在矩形上绘制中文文本
    text = "roi区域内检测到"
    frame = put_chinese_text(frame, text, (11, 35), font, (255, 255, 255))

    # 显示图像
    cv2.imshow("img", frame)

    # 按下 'q' 键退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 释放资源
cap.release()
cv2.destroyAllWindows()