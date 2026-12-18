from PIL import Image,ImageDraw,ImageFont
import os
H=os.path.expanduser('~')
exact=f'{H}/workspace/m-endorphin-exact-transform-dec17/frames'
heur=f'{H}/workspace/m-endorphin-direction-fix-dec17/frames'
out=f'{H}/workspace/m-endorphin-exact-transform-dec17/sbs_frames'
os.makedirs(out,exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28)
for i in range(78,254):
    a=Image.open(f'{exact}/f{i:04d}.jpg').resize((640,360))
    b=Image.open(f'{heur}/f{i:04d}.jpg').resize((640,360))
    img=Image.new('RGB',(1280,420),(10,14,28))
    img.paste(a,(0,60)); img.paste(b,(640,60))
    d=ImageDraw.Draw(img)
    d.text((20,14),'EXACT SOURCE PAIRING (root yaw per frame)',font=font,fill=(120,255,160))
    d.text((660,14),'OLD HEURISTIC TOGGLE',font=font,fill=(255,120,120))
    img.save(f'{out}/f{i-78:04d}.jpg',quality=88)
# contact sheet exact reel: one frame per beat mid
beats=[(78,254),(254,388),(388,567),(567,682),(682,804),(804,946),(946,1058),(1058,1212),(1212,1365),(1365,1507)]
names=['Scoop7','Scoop2','MonsterPlex','Spear4','Clothes14','Clothes18','Snapmare','Lariat','KneeSmash','DDT2']
sheet=Image.new('RGB',(1280,900),(10,14,28)); d=ImageDraw.Draw(sheet)
for idx,((s,e),name) in enumerate(zip(beats,names)):
    for col,frac in enumerate([0.05,0.45,0.85]):
        f=int(s+(e-s)*frac)
        im=Image.open(f'{exact}/f{f:04d}.jpg').resize((420,236))
        x=col*426; y=(idx//3)*270 if idx<9 else 810
        if idx==9: x=426; y=630
        # simpler grid 3 cols x 4 rows of beats? use rows per beat small
    # redo below
sheet=Image.new('RGB',(1280,1800),(10,14,28)); d=ImageDraw.Draw(sheet)
for idx,((s,e),name) in enumerate(zip(beats,names)):
    y=idx*180
    d.text((8,y+70),name,font=font,fill=(255,214,90))
    for col,frac in enumerate([0.05,0.45,0.85]):
        f=int(s+(e-s)*frac)
        im=Image.open(f'{exact}/f{f:04d}.jpg').crop((240,140,1040,720)).resize((320,174))
        sheet.paste(im,(300+col*326,y+3))
sheet.save(f'{H}/workspace/your_files/m-endorphin-exact-contact.jpg',quality=88)
print('done')
