import os, math, random
from PIL import Image, ImageDraw, ImageFilter
S=2; W=1024*S
def C(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def main():
    random.seed(3); im=Image.new("RGB",(W,W),C("#fdf0d5")); d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,0,W,720*S],fill=C("#fde8c8")); d.rectangle([0,720*S,W,W],fill=C("#d9a066"))
    for x in range(0,1024,170): d.line([x*S,720*S,(x-120)*S,W],fill=C("#c48a4e"),width=5*S)
    # window light + plant shelf (the scene of the crime's origin)
    d.rounded_rectangle([660*S,60*S,965*S,430*S],30*S,fill=C("#bfe3e0"),outline=C("#7a4a2b"),width=12*S)
    d.line([812*S,60*S,812*S,430*S],fill=C("#7a4a2b"),width=9*S)
    d.ellipse([700*S,95*S,790*S,185*S],fill=C("#fff3a6"))
    d.polygon([(660)*S,430*S,(965)*S,430*S,(1024)*S,760*S,(520)*S,760*S],fill=(255,236,170,70))
    d.rectangle([70*S,300*S,330*S,325*S],fill=C("#7a4a2b"))
    d.polygon([130*S,235*S,215*S,235*S,200*S,300*S,145*S,300*S],fill=C("#2f9e8f"))
    for a in range(-60,70,24):
        x=172+70*math.sin(math.radians(a)); y=235-75*math.cos(math.radians(a))
        d.line([172*S,235*S,x*S,y*S],fill=C("#2e7d4f"),width=10*S)
        d.ellipse([(x-22)*S,(y-16)*S,(x+22)*S,(y+16)*S],fill=C("#3fae6a"))
    d.ellipse([95*S,820*S,930*S,985*S],fill=C("#b5544d"))  # rug
    d.ellipse([150*S,845*S,875*S,960*S],outline=C("#f2b544"),width=8*S)
    # overturned flowerpot left, soil spill, snapped plant
    d.polygon([150*S,760*S,330*S,700*S,375*S,835*S,205*S,900*S],fill=C("#c65b39"),outline=C("#9c4527"))
    d.ellipse([300*S,690*S,405*S,850*S],fill=C("#a84e30"))  # pot mouth
    d.ellipse([325*S,720*S,385*S,820*S],fill=C("#4a2f22"))  # soil inside
    for _ in range(45):
        x,y=random.gauss(470,95),random.gauss(845,42)
        r=random.randint(7,24); d.ellipse([(x-r)*S,(y-r//2)*S,(x+r)*S,(y+r//2)*S],fill=C(random.choice(["#4a2f22","#5f3d2a","#3a251a"])))
    for a in (-35,-5,30,65):  # fallen leaves/stems from pot
        x=400+150*math.cos(math.radians(a)); y=800+70*math.sin(math.radians(a))
        d.line([385*S,790*S,x*S,y*S],fill=C("#2e7d4f"),width=9*S)
        d.ellipse([(x-34)*S,(y-18)*S,(x+34)*S,(y+18)*S],fill=C("#3fae6a"))
    # spilled coffee cup right + puddle + drips
    d.ellipse([640*S,855*S,985*S,950*S],fill=C("#8a5632"))
    d.ellipse([700*S,870*S,920*S,930*S],fill=C("#a9744a"))
    d.rounded_rectangle([790*S,745*S,950*S,865*S],38*S,fill=C("#ffffff"),outline=C("#cbb99f"),width=6*S)
    d.arc([905*S,765*S,995*S,850*S],-70,90,fill=C("#ffffff"),width=24*S)
    d.ellipse([805*S,750*S,935*S,800*S],fill=C("#6f4527"))
    d.line([820*S,800*S,800*S,880*S],fill=C("#8a5632"),width=14*S)
    # proud cat center: upright, chest out, tail curled around paws
    d.arc([330*S,700*S,720*S,960*S],20,200,fill=C("#e08a3c"),width=52*S)  # tail wrap
    for a in range(35,190,28):
        x=525+195*math.cos(math.radians(a)); y=830+130*math.sin(math.radians(a))
        d.line([(x-14)*S,(y-20)*S,(x+14)*S,(y+20)*S],fill=C("#b96f2c"),width=10*S)
    d.ellipse([375*S,470*S,675*S,900*S],fill=C("#f0a04b"))  # body
    d.ellipse([450*S,590*S,600*S,875*S],fill=C("#fff1dc"))  # chest
    d.rounded_rectangle([445*S,760*S,505*S,905*S],28*S,fill=C("#f0a04b"),outline=C("#c97a33"),width=4*S)
    d.rounded_rectangle([545*S,760*S,605*S,905*S],28*S,fill=C("#f0a04b"),outline=C("#c97a33"),width=4*S)
    for x in (460,480,560,580): d.line([x*S,875*S,x*S,900*S],fill=C("#c97a33"),width=5*S)
    # one paw still dusty / coffee-stained: the tell
    d.ellipse([545*S,855*S,605*S,905*S],fill=C("#8a5632"))
    # ears + head held high
    d.polygon([405*S,330*S,430*S,165*S,530*S,265*S],fill=C("#e08a3c"),outline=C("#b96f2c"))
    d.polygon([645*S,330*S,620*S,165*S,520*S,265*S],fill=C("#e08a3c"),outline=C("#b96f2c"))
    d.polygon([438*S,300*S,452*S,215*S,505*S,270*S],fill=C("#f2b8a0"))
    d.polygon([612*S,300*S,598*S,215*S,545*S,270*S],fill=C("#f2b8a0"))
    d.ellipse([385*S,235*S,665*S,545*S],fill=C("#f5a952"))
    for x in (475,525,575): d.line([x*S,255*S,x*S,300*S],fill=C("#c97a33"),width=10*S)  # forehead stripes
    d.ellipse([440*S,400*S,610*S,545*S],fill=C("#fff1dc"))
    # deadpan half-lidded eyes looking away from both messes
    for cx in (465,585):
        d.ellipse([(cx-38)*S,365*S,(cx+38)*S,430*S],fill=C("#ffffff"))
        d.ellipse([(cx-6)*S,380*S,(cx+26)*S,425*S],fill=C("#2e7d4f"))
        d.ellipse([(cx+6)*S,388*S,(cx+16)*S,418*S],fill=C("#14231a"))
        d.rectangle([(cx-40)*S,358*S,(cx+40)*S,392*S],fill=C("#f5a952"))  # heavy lids
        d.line([(cx-40)*S,392*S,(cx+40)*S,392*S],fill=C("#b96f2c"),width=7*S)
    d.polygon([508*S,452*S,542*S,452*S,525*S,478*S],fill=C("#e56a7d"))  # nose
    d.arc([485*S,465*S,525*S,510*S],10,150,fill=C("#8a4b3a"),width=6*S)  # smug mouth
    d.arc([525*S,465*S,565*S,510*S],30,170,fill=C("#8a4b3a"),width=6*S)
    for sgn in (-1,1):
        for dy in (-14,2,18):
            d.line([(525+sgn*55)*S,(465+dy)*S,(525+sgn*165)*S,(450+dy*2)*S],fill=C("#8a6a4a"),width=4*S)
    for cx in (420,630): d.ellipse([(cx-38)*S,445*S,(cx+38)*S,492*S],fill=(244,150,130,110))
    # foreground evidence redrawn over rug/tail: soil clumps + fallen leaves
    for _ in range(38):
        x,y=random.gauss(360,110),random.gauss(880,34)
        r=random.randint(8,26); d.ellipse([(x-r)*S,(y-r//2)*S,(x+r)*S,(y+r//2)*S],fill=C(random.choice(["#4a2f22","#5f3d2a"])))
    for x,y,a in [(285,835,-30),(360,895,15),(455,860,40),(210,895,5)]:
        d.ellipse([(x-42)*S,(y-18)*S,(x+42)*S,(y+18)*S],fill=C("#3fae6a"))
        d.line([(x-40)*S,y*S,(x+40)*S,y*S],fill=C("#2e7d4f"),width=5*S)
    # paw prints leading from pot to cat to coffee
    for x,y in [(430,925),(500,945),(615,930),(680,905)]:
        d.ellipse([(x-16)*S,(y-11)*S,(x+16)*S,(y+11)*S],fill=(74,47,34,170))
        for dx in (-18,0,18): d.ellipse([(x+dx-7)*S,(y-26)*S,(x+dx+7)*S,(y-12)*S],fill=(74,47,34,170))
    im=im.resize((1024,1024),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2,percent=80))
    os.makedirs("/output",exist_ok=True); im.save("/output/entry.png",optimize=True)
if __name__=="__main__": main()
