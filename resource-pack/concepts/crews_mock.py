from PIL import Image, ImageDraw, ImageFont
import sys; sys.path.insert(0,'/tmp/mock')
from mock import player, badge
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
u=6; PPB=32*u/1.8
def mctext(s,col,size,bold=False):
    f=ImageFont.truetype(BOLD if bold else REG, size); d0=ImageDraw.Draw(Image.new('RGBA',(1,1)))
    w=int(d0.textlength(s,font=f))+u+2; h=int(size*1.25)+u
    im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im)
    d.text((u//2,u//2),s,font=f,fill=tuple(int(c*0.25) for c in col[:3])+(255,))
    d.text((0,0),s,font=f,fill=col)
    return im.crop(im.getbbox())
def tag(items):
    pad=u; gap=u*2; hgt=9*u
    W=sum(i.width for i in items)+gap*(len(items)-1)+2*pad
    out=Image.new('RGBA',(W,hgt+2*pad),(0,0,0,64)); x=pad
    for i in items:
        out.alpha_composite(i,(x,(out.height-i.height)//2)); x+=i.width+gap
    return out
def bimg(n):
    b=badge(n); return b.resize((b.width*u//2,b.height*u//2),Image.NEAREST)
W,H=1700,1560
img=Image.new('RGBA',(W,H),(30,32,38,255)); d=ImageDraw.Draw(img)
TF=ImageFont.truetype(BOLD,28); f2=ImageFont.truetype(REG,22); f3=ImageFont.truetype(BOLD,22)
d.text((24,16),"Crews - mock-up of how it should look in game (not a screenshot)",font=TF,fill='white')
# ---- scene
top,bot=70,800
for y in range(top,bot):
    t=(y-top)/(bot-top); d.line((0,y,W,y),fill=(int(120+60*t),int(170+50*t),255))
ground=640
for x in range(0,W,72):
    for y in range(ground,bot,72):
        c=(110,110,115) if ((x//72+y//72)%2) else (125,125,130)
        d.rectangle((x,y,x+71,min(y+71,bot)),fill=c); d.rectangle((x,y,x+71,y+4),fill=(150,150,155))
def stand(x,name,bad,crew,look,label):
    p=player(*look,u); feet=ground+40
    img.alpha_composite(p,(x-p.width//2,feet-p.height))
    items=[mctext(name,(255,255,255),8*u)]
    if bad: items.append(bimg(bad))
    nt=tag(items); nbot=int(feet-2.05*PPB)
    img.alpha_composite(nt,(x-nt.width//2,nbot-nt.height))
    if crew:
        ct=tag([mctext(crew,(85,255,255),8*u,bold=True)]); cb=int(feet-2.35*PPB)-0
        cb=min(cb, nbot-nt.height-u)   # never overlap
        img.alpha_composite(ct,(x-ct.width//2,cb-ct.height))
    d.text((x-d.textlength(label,font=f2)/2,feet+30),label,font=f2,fill='white',stroke_width=2,stroke_fill='black')
stand(300,"Juan",'kingpin',"NOVA",((40,150,160),(50,60,140),(70,45,25),(225,175,140)),"Crew NOVA, Kingpin")
stand(860,"Snipermeister",'vip',"NOVA",((170,60,60),(60,60,70),(30,30,30),(200,150,110)),"Crew NOVA, VIP")
stand(1400,"NewPlayer",None,None,((120,120,200),(60,60,90),(120,80,40),(215,170,130)),"No crew: just the name tag")
# ---- menu
mx,my=60,880; S=4   # GUI pixel scale
gw,gh=176*S,(17+18*3+7)*S
panel=Image.new('RGBA',(gw,gh),(198,198,198,255)); pd=ImageDraw.Draw(panel)
pd.rectangle((0,0,gw-1,gh-1),outline=(0,0,0),width=S); pd.line((S,S,gw-2*S,S),fill=(255,255,255),width=S); pd.line((S,S,S,gh-2*S),fill=(255,255,255),width=S)
pd.text((8*S,5*S),"Crew",font=ImageFont.truetype(REG,9*S),fill=(64,64,64))
def slot(i):
    return (8*S+(i%9)*18*S, 18*S+(i//9)*18*S)
def icon(kind):
    ic=Image.new('RGBA',(16,16)); q=ImageDraw.Draw(ic)
    if kind=='pane': q.rectangle((0,0,15,15),fill=(120,120,120,150)); q.rectangle((0,0,15,15),outline=(90,90,90))
    if kind=='tag': q.polygon([(2,6),(6,2),(14,10),(10,14)],fill=(222,196,140),outline=(90,70,40)); q.ellipse((4,4,6,6),fill=(80,60,40))
    if kind=='gold': q.polygon([(1,11),(5,6),(15,6),(11,11)],fill=(250,210,60),outline=(150,110,20)); q.rectangle((1,11,11,13),fill=(200,150,30))
    if kind=='head': q.rectangle((2,2,13,13),fill=(225,175,140)); q.rectangle((2,2,13,5),fill=(70,45,25)); q.point([(5,8),(10,8)],fill=(60,60,140)); q.rectangle((2,2,13,13),outline=(40,30,20))
    if kind=='hook': q.ellipse((5,1,10,6),outline=(150,150,150),width=2); q.line((7,6,7,14),fill=(120,80,40),width=2)
    if kind=='lime': q.ellipse((3,3,12,12),fill=(120,220,60),outline=(60,120,30))
    if kind=='barrier': q.ellipse((2,2,13,13),outline=(220,30,30),width=2); q.line((4,11,11,4),fill=(220,30,30),width=2)
    if kind=='arrow': q.line((2,13,13,2),fill=(120,80,40),width=1); q.polygon([(13,2),(9,3),(12,6)],fill=(200,200,200)); q.line((2,13,4,10),fill=(240,240,240))
    return ic.resize((16*S,16*S),Image.NEAREST)
layout={10:'tag',12:'gold',14:'head',16:'hook',22:'lime',26:'barrier',18:'arrow'}
for i in range(27):
    x,y=slot(i); pd.rectangle((x,y,x+18*S-1,y+18*S-1),fill=(139,139,139)); pd.line((x,y,x+18*S-1,y),fill=(55,55,55),width=S); pd.line((x,y,x,y+18*S-1),fill=(55,55,55),width=S)
    panel.alpha_composite(icon(layout.get(i,'pane')),(x+S,y+S))
img.alpha_composite(panel,(mx,my))
# tooltip on the bank
tip=["&6&lCrew Bank","&7Balance: &a$32,500,000","&7Level 4 at &a$50,000,000","","&eLeft-click &7to put in &a$100,000","&eRight-click &7to put in &a$1,000,000","&eShift-click &7to put in &a$10,000,000","&7Or type &b/crew deposit <amount>"]
C={'6':(255,170,0),'7':(170,170,170),'a':(85,255,85),'e':(255,255,85),'b':(85,255,255),'f':(255,255,255)}
tf=ImageFont.truetype(REG,9*S//2*1+8); tfb=ImageFont.truetype(BOLD,9*S//2*1+8)
lines=[]
for t in tip:
    segs=[]; cur='f'; bold=False
    parts=t.split('&')
    for k,pp in enumerate(parts):
        if k==0 and pp: segs.append((pp,cur,bold)); continue
        if not pp: continue
        code,txt=pp[0],pp[1:]
        if code=='l': bold=True
        elif code in C: cur=code; bold=False
        if txt: segs.append((txt,cur,bold))
    lines.append(segs)
lh=30; tw=max(sum(d.textlength(s,font=tfb if b else tf) for s,_,b in L) for L in lines)+30; th=lh*len(lines)+20
tx,ty=mx+gw+30, my
d.rectangle((tx,ty,tx+tw,ty+th),fill=(16,0,16,240),outline=(80,0,255),width=3)
for i,L in enumerate(lines):
    x=tx+15
    for s,c,b in L:
        f=tfb if b else tf; d.text((x,ty+10+i*lh),s,font=f,fill=C[c]); x+=d.textlength(s,font=f)
d.text((mx,my+gh+40),"/crew menu: Crew info - Bank (hover shown) - Members - Weekly Crate Keys - name-above-head on/off - Back - Leave",font=f2,fill='white')
img=img.crop((0,0,W,my+gh+90)); img.save("/home/claude/repo/resource-pack/concepts/crews-mockup.png")
