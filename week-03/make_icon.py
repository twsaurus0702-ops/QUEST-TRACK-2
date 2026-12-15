"""Pillow 로 말랑이 아이콘(icon.ico)을 만든다."""
import os

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
S = 512

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.ellipse((40, 130, 472, 470), fill=(150, 118, 215, 255))          # 몸
d.ellipse((90, 170, 400, 420), fill=(176, 146, 236, 255))          # 밝은 면
shine = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(shine).ellipse((120, 190, 230, 250), fill=(255, 255, 255, 190))
img = Image.alpha_composite(img, shine.filter(ImageFilter.GaussianBlur(3)))
d = ImageDraw.Draw(img)
d.ellipse((170, 290, 200, 320), fill=(35, 20, 60, 255))            # 눈
d.ellipse((312, 290, 342, 320), fill=(35, 20, 60, 255))
d.arc((226, 310, 286, 360), 20, 160, fill=(35, 20, 60, 255), width=8)  # 입

img.save(os.path.join(HERE, "icon.ico"),
         sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icon.ico 만들었어요")
