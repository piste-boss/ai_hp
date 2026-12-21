"""Edit four filmed clips and track an example reply into the laptop display."""
from pathlib import Path
import sys
from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1])
cv.setNumThreads(3)
width, height = 1600, 1080

def ease(i,a,b):
    p = min(1,max(0,(i-a)/(b-a)))
    return p*p*(3-2*p)

mail_text_scale = .70

@lru_cache(None)
def font(size,weight):
    base_px = round(size*.85)
    return ImageFont.truetype(str(next(Path('/System/Library/Fonts').glob(f'*角* W{weight}.ttc'))),base_px*mail_text_scale)

ink='#1e2630'
muted='#667284'
blue='#1c6cc9'
edge='#cbd3df'

def label(d,x,y,line,size=25,color=ink,weight=4,anchor='lm'):
    d.text((x,y),line,font=font(size,weight),fill=color,anchor=anchor)

def icon(d,x,y,name,color=muted,size=30):
    # Toolbar glyphs in a local 24-unit coordinate system.
    k=size/24
    def xy(a,b): return round(x+(a-12)*k),round(y+(b-12)*k)
    def box(a,b,c,e): return (*xy(a,b),*xy(c,e))
    w=max(2,round(k*1.85))
    def line(*points): d.line([xy(*pt) for pt in points],fill=color,width=w,joint='curve')
    def rect(a,b,c,e): d.rounded_rectangle(box(a,b,c,e),radius=round(2*k),outline=color,width=w)
    if name=='tray':
        line((1,14),(5,4),(19,4),(23,14),(23,20),(1,20),(1,14),(8,14),(10,17),(14,17),(16,14),(23,14))
    elif name=='send': line((2,3),(22,12),(2,21),(5,12),(2,3)); line((5,12),(21,12))
    elif name=='draft':
        line((5,1),(15,1),(20,6),(20,22),(5,22),(5,1)); line((14,1),(14,7),(20,7))
        for n in (12,16): line((8,n),(16,n))
    elif name=='star':
        line((12,2),(15,9),(23,9),(17,14),(19,22),(12,18),(5,22),(7,14),(1,9),(9,9),(12,2))
    elif name=='folder':
        line((2,20),(2,4),(10,4),(12,7),(22,7),(22,20),(2,20));line((2,10),(22,10))
    elif name=='trash':
        line((2,6),(22,6));line((9,3),(15,3));line((5,6),(6,22),(18,22),(19,6))
        for a in (10,14):line((a,9),(a,18))
    elif name=='search':
        d.ellipse(box(2,2,17,17),outline=color,width=w); line((15,15),(22,22))
    elif name=='compose':
        line((12,4),(3,4),(3,21),(20,21),(20,12));line((8,16),(10,11),(19,2),(22,5),(13,14),(8,16))
    elif name=='reply':
        line((10,4),(1,12),(10,20),(10,15),(15,15),(19,16),(23,20),(21,13),(17,10),(10,9),(10,4))
    elif name=='more':
        for a in (4,12,20): d.ellipse(box(a-1.6,10.4,a+1.6,13.6),fill=color)
    elif name=='archive':
        rect(2,3,22,9);rect(4,9,20,21);line((9,13),(15,13))
    elif name=='clip':
        line((20,11),(11,20),(7,21),(3,18),(3,14),(14,3),(18,3),(20,6),(9,17),(7,16),(7,14),(15,6))
    elif name=='spark':
        for a,b,r in ((10,14,10),(19,5,4)):
            d.polygon([xy(a+da*r,b+db*r) for da,db in [(0,-1),(.28,-.28),(1,0),(.28,.28),(0,1),(-.28,.28),(-1,0),(-.28,-.28)]],fill=color)

@lru_cache(None)
def mail_window():
    im=Image.new('RGB',(1440,900),'#fdfefe')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1439,82),fill='#f3f5f9')
    d.rectangle((0,0,265,899),fill='#e5ebf3')
    d.line((265,0,265,900),fill=edge,width=2)
    d.line((266,82,1440,82),fill=edge,width=2)
    for x,c in zip([32,62,92],['#ef6c62','#efbb49','#64bc65']):
        d.ellipse((x-10,32,x+10,52),fill=c)
    icon(d,220,42,'compose',blue,34)
    label(d,25,118,'メールボックス',21,muted,5)
    d.rounded_rectangle((11,147,254,206),11,fill='#c3d9f5')
    for j,(caption,glyph) in enumerate([('受信トレイ','tray'),('スター付き','star'),('送信済み','send'),('下書き','draft'),('アーカイブ','archive'),('ゴミ箱','trash')]):
        y=177+61*j
        icon(d,43,y,glyph,blue)
        label(d,74,y,caption,24,blue if not j else '#404d5d',6 if not j else 4)
    label(d,229,177,'8',22,blue,6,'mm')
    label(d,229,360,'2',22,muted,4,'mm')
    label(d,25,568,'フォルダ',21,muted,5)
    for j,caption in enumerate(['お客様対応','打ち合わせ','請求書']):
        icon(d,43,621+j*61,'folder',blue)
        label(d,74,621+j*61,caption,24,'#404d5d')
    label(d,304,42,'受信トレイ',29,ink,6)
    for j,glyph in enumerate(['archive','trash','folder','reply','more']):
        icon(d,667+j*72,41,glyph,'#48576a',34)
    d.rounded_rectangle((1060,16,1403,67),14,fill='white',outline=edge,width=2)
    icon(d,1090,42,'search',muted,26)
    label(d,1117,42,'メールを検索',23,muted)
    label(d,320,153,'オンライン相談について',41,ink,6)
    icon(d,1363,153,'star',muted,34)
    d.ellipse((319,225,389,295),fill='#4a8d89')
    label(d,354,260,'佐',31,'white',5,'mm')
    label(d,415,239,'佐藤 美咲',29,ink,6)
    label(d,415,282,'宛先：自分',23,muted)
    label(d,1240,242,'10:24',24,muted,4,'rm')
    icon(d,1309,242,'reply')
    icon(d,1363,242,'more')
    label(d,320,359,'遠方からでもオンラインで相談できますか？',38,ink,4)
    # Inline reply editor, with a persistent toolbar and draft status.
    d.rounded_rectangle((311,453,1397,856),18,fill='#ffffff',outline='#b5c1d2',width=2)
    icon(d,362,506,'reply',muted,32)
    label(d,410,506,'佐藤 美咲',28,ink,5)
    label(d,410+round(122*mail_text_scale),506,'<sato@example.jp>',24,muted)
    d.line((344,550,1363,550),fill='#dce2eb',width=2)
    d.rounded_rectangle((349,758,515,826),14,fill=blue)
    label(d,413,792,'送信',29,'white',5,'mm')
    d.line((462,761,462,823),fill='#639fe2',width=2)
    d.polygon([(479,788),(497,788),(488,798)],fill='white')
    label(d,566,792,'Aa',29,muted,5,'mm')
    icon(d,631,792,'clip',muted,34)
    icon(d,697,792,'more')
    icon(d,1334,792,'trash')
    return im

@lru_cache(None)
def screen_light():
    # A cool LCD white point, edge falloff and a soft window reflection.
    y,x=np.mgrid[0:900,0:1440].astype('float32')
    x/=1440
    y/=900
    falloff=.922-.037*y-.065*((x-.53)**2+(y-.45)**2)
    glare=3+17*np.exp(-((x+.31*y-.22)/.19)**2)*(.94-.66*y)
    return falloff[:,:,None]*np.float32([1.01,1,.965]),glare[:,:,None]

def reply(i):
    im=mail_window().copy()
    d=ImageDraw.Draw(im)
    lines=['お問い合わせありがとうございます。','全国どこからでもオンラインでご相談いただけます。']
    n=round(sum(map(len,lines))*np.clip((i-3)/30,0,1))
    icon(d,1090,506,'spark',blue,32)
    label(d,1121,506,'AIで返信を作成中…' if i<33 else 'AIによる返信案',24,blue,5)
    for j,line in enumerate(lines):
        part=line[:n]
        y=610+j*round(52*mail_text_scale)
        label(d,350,y,part,38,ink,4)
        if n<=len(line):
            if i<39 or i>=51:
                x=352+round(d.textlength(part,font=font(38,4)))
                h=round(18*mail_text_scale)
                d.line((x,y-h,x,y+h),fill=blue,width=2)
            break
        n-=len(line)
    gain,glare=screen_light()
    lcd=cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)
    return np.clip(lcd*gain+glare,0,255).astype('uint8')

def insert(frame,i):
    # Recover the four screen corners in the moving shot, independent of the crop.
    key=cv.inRange(cv.cvtColor(frame,cv.COLOR_BGR2HSV),(42,115,40),(88,255,255))
    contour=max(cv.findContours(key,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0],key=cv.contourArea)
    quad=cv.approxPolyDP(cv.convexHull(contour),15,True).reshape(4,2)
    quad=quad[np.argsort(quad[:,1])]
    tl,tr=sorted(quad[:2],key=lambda pt:pt[0])
    bl,br=sorted(quad[2:],key=lambda pt:pt[0])
    pts=np.float32([tl,tr,br,bl])
    center=pts.mean(axis=0)
    pts=center+1.011*(pts-center)
    mapping=cv.getPerspectiveTransform(np.float32([(0,0),(1439,0),(1439,899),(0,899)]),pts)
    display=cv.warpPerspective(reply(i),mapping,(1920,1080),borderMode=cv.BORDER_REPLICATE)
    display=cv.GaussianBlur(display,(5,5),.68)
    mask=cv.fillConvexPoly(np.zeros_like(key),np.int32(pts),255,cv.LINE_AA)
    alpha=cv.GaussianBlur(mask,(7,7),1.15).astype('f')/255
    out=cv.blendLinear(frame,display,1-alpha,alpha)
    # Follow the screen and gently push in as the response appears.
    scale=1+.39*ease(i,0,54)
    x=center[0]-.616*width/scale
    y=max(0,center[1]-.42*height/scale)
    x=min(x,1920-width/scale)
    out=cv.warpAffine(out,np.float32([[scale,0,-x*scale],[0,scale,-y*scale]]),(width,height),borderMode=cv.BORDER_REPLICATE)
    return out

def frames(clip, start, length):
    cap=cv.VideoCapture(str(root/f'piste-{clip}.mp4'))
    fps=cap.get(cv.CAP_PROP_FPS)
    base=round(start*fps)
    cap.set(cv.CAP_PROP_POS_FRAMES,base)
    prev=-1
    for i in range(length):
        target=round(i*fps/24)
        while prev<target:
            ok,f=cap.read()
            assert ok, (clip,i)
            prev+=1
        yield f
    cap.release()

def grade(img, gain, tone):
    curve=np.linspace(0,1,256)
    rgb=np.array(tone)[None,:]+gain*245*(curve**.91)[:,None]
    return cv.LUT(img,np.clip(rgb,0,255).astype('uint8')[None,:,:])

def film():
    scene=3*24
    for f in frames(7844921,3.92,scene):
        f=cv.resize(f,(1920,1080),interpolation=cv.INTER_CUBIC)
        yield grade(f[:,172:1772],1.04,(13,8,4))
    typing=16
    for f in frames(5901174,1.5,typing):
        f=cv.resize(f[:,448:3648],(width,height),interpolation=cv.INTER_AREA)
        yield grade(f,1.10,(14,8,4))
    for i,f in enumerate(frames(6771499,.08,scene-typing)):
        yield insert(grade(f,1.16,(15,5,6)),i)
    # The page overlays its interactive badges for the last three seconds.
    for f in frames(7844847,4.75,scene+8):
        shot=cv.resize(f[212:1022,292:1492],(width,height),interpolation=cv.INTER_CUBIC)
        last=grade(shot,1.015,(13,7,4))
        yield last
    # The opaque HTML overlay now covers the frame.
    for _ in range(scene-8):
        yield last

if __name__=='__main__':
    for f in film():
        sys.stdout.buffer.write(f.tobytes())
