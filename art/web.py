from PIL import Image,ImageFilter
import os
def g(n): 
    f=f'/tmp/t/f_{n}.png'; return Image.open(f if os.path.exists(f) else f'/tmp/t/p_{n}.png')
for n in('wall','board','wide','tall'):
    i=g(n); i=i.convert('RGB') if n=='wall' else i; i.save(f'/home/claude/darts/www/art/{n}.webp',quality=88 if n!="board" else 90,method=6); print(n,i.size,os.path.getsize(f'/home/claude/darts/www/art/{n}.webp')//1024,'KB')
