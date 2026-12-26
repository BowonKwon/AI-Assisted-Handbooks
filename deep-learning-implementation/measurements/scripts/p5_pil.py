"""5.4 펼친 이미지가 차지하는 메모리. PIL RGB 128×128 을 2,000장 만들어 프로세스 메모리의 증가를 잰다."""
import os, psutil
from PIL import Image
p = psutil.Process(os.getpid()); a = p.memory_info().rss
L = [Image.new("RGB", (128, 128), (i % 255, 1, 2)) for i in range(2000)]
print("장당 %.0f 바이트 (128×128×4 = %d)" % ((p.memory_info().rss - a) / 2000, 128 * 128 * 4))
