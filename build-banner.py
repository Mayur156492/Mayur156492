"""Render a seamless ASCII sheet with a cold monochromatic palette."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from math import sin, pi

OUT=Path(__file__).resolve().parent
W,H=960,384
BG=(10,11,16)
BLUE=(155,197,218)
FROST=(225,233,239)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def mix(alpha):return tuple(round(a+(b-a)*alpha) for a,b in zip(BG,BLUE))
chars='.:--=+*#%'
tiles={}
for z in range(30):
    font=ImageFont.truetype(FONT,round(8+z*.15))
    for k,c in enumerate(chars):
        alpha=.16+z*.018+.25*k/(len(chars)-1)
        tile=Image.new('RGB',(13,18),BG)
        d=ImageDraw.Draw(tile)
        d.text((6,9),c,font=font,fill=mix(alpha),anchor='mm')
        mask=Image.new('L',tile.size)
        ImageDraw.Draw(mask).text((6,9),c,font=font,fill=255,anchor='mm')
        tiles[z,k]=tile,mask
title=ImageFont.truetype(FONT,28)
small=ImageFont.truetype(FONT,12)
def center_spaced(d,text,y,font,fill,spacing):
    widths=[d.textlength(c,font=font) for c in text]
    x=(W-sum(widths)-spacing*(len(text)-1))/2
    for c,width in zip(text,widths):
        d.text((x,y),c,font=font,fill=fill,anchor='lt')
        x+=width+spacing
def frame(phase):
    im=Image.new('RGB',(W,H),BG)
    for z in range(30):
        for x in range(90):
            a=sin(x*.088-z*.16-phase)
            k=min(len(chars)-1,int((a+1)/2*(len(chars)-1)))
            xx=480+(x-44.5)*(5.7+z*.13)
            yy=52+z*7.2+34*a+15*sin(x*.04+z*.12-2*phase)
            tile,mask=tiles[z,k]
            im.paste(tile,(round(xx-6),round(yy-9)),mask)
    d=ImageDraw.Draw(im)
    center_spaced(d,'MAYUR KAITHWAS',326,title,FROST,4)
    center_spaced(d,'BUILD. EXPLORE. EVOLVE.',360,small,BLUE,3)
    return im
if __name__=='__main__':
    frames=[frame(2*pi*i/96).quantize(colors=64) for i in range(96)]
    OUT.mkdir(exist_ok=True)
    frames[0].save(OUT/'banner.gif',save_all=True,append_images=frames[1:],duration=125,loop=0,optimize=True,disposal=2)
    frame(0).save('/tmp/nightfall-preview.png')
