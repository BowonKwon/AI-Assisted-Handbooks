import torch, torch.nn.functional as F
from PIL import Image
import torchvision.transforms as T
from p12_shift import CNN
img = Image.new("L", (200, 150), color=255)          # 흰 바탕 그림판 이미지라고 가정
tf = T.Compose([T.Resize((28, 28)), T.ToTensor()])
x = tf(img); print("변환 후", tuple(x.shape))
m = CNN().eval()
try:
    m(x)
except Exception as e:
    print("배치 차원 없이:", type(e).__name__, str(e)[:80])
xb = x.unsqueeze(0); print("unsqueeze 후", tuple(xb.shape))
with torch.no_grad():
    p = F.softmax(m(xb), 1)[0]
print("출력", tuple(p.shape), "합", round(p.sum().item(), 4), "흰 바탕 평균", round(x.mean().item(), 3))
