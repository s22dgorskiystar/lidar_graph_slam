from pathlib import Path
from PIL import Image, ImageDraw
files=list(Path('D:/lidar/vkr_graph_assets').glob('*.png'))
thumbs=[]
for f in files:
    im=Image.open(f).convert('RGB')
    im.thumbnail((260,190))
    canvas=Image.new('RGB',(300,240),'white')
    canvas.paste(im,((300-im.width)//2,10))
    ImageDraw.Draw(canvas).text((8,210),f.name,fill=(0,0,0))
    thumbs.append(canvas)
cols=4; rows=(len(thumbs)+cols-1)//cols
sheet=Image.new('RGB',(cols*300,rows*240),'white')
for i,t in enumerate(thumbs): sheet.paste(t,((i%cols)*300,(i//cols)*240))
sheet.save('D:/lidar/vkr_graph_assets_all_contact.jpg', quality=95)
print('D:/lidar/vkr_graph_assets_all_contact.jpg', len(files))
