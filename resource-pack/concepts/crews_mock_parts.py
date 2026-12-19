from PIL import Image, ImageDraw, ImageFont
B='/home/claude/repo/resource-pack/dist/ClassicPrison-1.21.4/assets/classicprison/textures/font/'
FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',9)
def ptext(s, col, bold=False, shadow=True):
    """pixel text at game resolution (1 px = 1 game px)"""
    d0=ImageDraw.Draw(Image.new('1',(1,1)))
    w=int(d0.textlength(s,font=FONT))+3; im=Image.new('RGBA',(w,11)); d=ImageDraw.Draw(im); d.fontmode='1'
    if shadow: d.text((1,1),s,font=FONT,fill=tuple(int(c*0.25) for c in col[:3])+(255,))
    d.text((0,0),s,font=FONT,fill=col)
    if bold: d.text((1,0),s,font=FONT,fill=col)
    return im.crop(im.getbbox())
def badge(n):
    b=Image.open(B+f'badge_{n}.png').convert('RGBA')  # 14 px tall = 7 game px
    return b.resize((b.width//2,7),Image.NEAREST) if False else b
def tagline(parts, u):
    """parts: list of (image, scale) where scale 1 = game px; returns RGBA at u px per game px with name tag background"""
    ims=[]
    for im,half in parts:
        ims.append(im.resize((im.width*u//(2 if half else 1), im.height*u//(2 if half else 1)),Image.NEAREST))
    gap=u*2; W=sum(i.width for i in ims)+gap*(len(ims)-1)+2*u; H=9*u+2*u
    out=Image.new('RGBA',(W,H),(0,0,0,0)); bg=Image.new('RGBA',(W,H),(0,0,0,64)); out.alpha_composite(bg)
    x=u
    for i in ims:
        out.alpha_composite(i,(x,(H-i.height)//2)); x+=i.width+gap
    return out
def player(shirt,pants,hair,skin,u):
    # front view, 16 game px wide (arms) x 32 tall, 1 px = u
    im=Image.new('RGBA',(16,32)); d=ImageDraw.Draw(im)
    d.rectangle((4,0,11,7),fill=skin); d.rectangle((4,0,11,2),fill=hair); d.rectangle((4,3,4,4),fill=hair); d.rectangle((11,3,11,4),fill=hair)
    d.point((6,4),fill=(255,255,255)); d.point((7,4),fill=(60,60,140)); d.point((9,4),fill=(60,60,140)); d.point((10,4),fill=(255,255,255))
    d.rectangle((7,6,8,6),fill=(120,70,50))
    d.rectangle((4,8,11,19),fill=shirt); d.rectangle((0,8,3,19),fill=shirt); d.rectangle((12,8,15,19),fill=shirt)
    d.rectangle((0,16,3,19),fill=skin); d.rectangle((12,16,15,19),fill=skin)
    d.rectangle((4,20,11,31),fill=pants); d.line((7,20,7,31),fill=tuple(int(c*0.8) for c in pants)); d.line((8,20,8,31),fill=tuple(int(c*0.8) for c in pants))
    d.rectangle((4,29,11,31),fill=(70,70,70))
    return im.resize((16*u,32*u),Image.NEAREST)

W,H=1700,980; u=3; blk=16*u*2//2*1  # 1 block = 16 game px of the player model scale? player is 32 px = 1.8 blocks
PPB=32*u/1.8   # canvas px per block
img=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(img)
for y in range(H):   # sky
    t=y/H; d.line((0,y,W,y),fill=(int(120+60*t),int(170+50*t),255))
ground=640
for x in range(0,W,48):
    for y in range(ground,H,48):
        c=(110,110,115) if ((x//48+y//48)%2) else (125,125,130)
        d.rectangle((x,y,x+47,y+47),fill=c); d.rectangle((x,y,x+47,y+3),fill=(150,150,155))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
d.rectangle((0,0,W,60),fill=(20,22,28,230)); d.text((24,14),"Crew name above the head - what other players see (mock-up, not a screenshot)",font=F,fill='white')

def stand(x, name, namecol, bad, crew, look, label):
    p=player(*look,u); feet=ground+30
    img.alpha_composite(p,(x-p.width//2, feet-p.height))
    top=feet-p.height    # 1.8 blocks
    parts=[(ptext(name,namecol),False)]
    if bad: parts.append((badge(bad),True))
    nt=tagline(parts,u)
    nt_top=int(feet-2.3*PPB)            # vanilla name tag: top at 2.3 blocks
    img.alpha_composite(nt,(x-nt.width//2, nt_top))
    if crew:
        ct=tagline([(ptext(crew,(85,255,255),bold=True),False)],u)
        bottom=int(feet-(1.8+0.55)*PPB)  # rider point 1.8 + height 0.55
        img.alpha_composite(ct,(x-ct.width//2, bottom-ct.height))
    d.text((x-d.textlength(label,font=f2)/2, feet+40),label,font=f2,fill='white',stroke_width=2,stroke_fill='black')

stand(330,"Juan",(255,255,255),'kingpin',"NOVA",((40,150,160),(50,60,140),(70,45,25),(225,175,140)),"In crew NOVA (Kingpin)")
stand(700,"Snipermeister",(255,255,255),'vip',"NOVA",((170,60,60),(60,60,70),(30,30,30),(200,150,110)),"Same crew: no friendly fire")
stand(1070,"CraftingRecipe",(255,255,255),None,"Reapers",((90,140,60),(90,70,50),(220,190,90),(230,185,150)),"Another crew")
stand(1430,"NewPlayer",(255,255,255),None,None,((120,120,200),(60,60,90),(120,80,40),(215,170,130)),"No crew: just the name tag")
notes=["- Floats just above the name tag and rank badge (crews.yml nametag.height: 0.55, raise/lower to taste)",
       "- Same see-through dark box as the name tag (nametag.background: true), crew name in &b&l",
       "- You never see your own crew name; hidden when invisible, in spectator, or with /crew tag off"]
for i,n in enumerate(notes): d.text((24,H-120+i*34),n,font=f2,fill='white',stroke_width=2,stroke_fill='black')
img.save('/tmp/mock/crew-nametag.png')
