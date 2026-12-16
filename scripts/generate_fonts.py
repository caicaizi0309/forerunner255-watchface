"""Generate local bitmap assets. Requires Windows fonts and Pillow 6.x.
Do not redistribute generated proprietary-font assets without permission.
"""
from pathlib import Path
from PIL import Image, ImageFont
root=Path(__file__).resolve().parent.parent
out=root/'resources'/'fonts'
out.mkdir(exist_ok=True)
def font(name, face, size, chars):
    f=ImageFont.truetype('C:/Windows/Fonts/'+face,size)
    ascent,descent=f.getmetrics()
    atlas=Image.new('RGBA',(512,256),(255,255,255,0))
    x=y=1; row=0; records=[]
    for c in chars:
        mask=f.getmask(c,mode='L')
        w,h=mask.size
        advance=f.getsize(c)[0]
        ox,oy=f.getoffset(c)
        if x+w+1>512: x=1; y+=row+2; row=0
        if w and h:
            m=Image.new('L',(w,h)); m.putdata(list(mask)); m=m.point(lambda v:255 if v>=110 else 0)
            atlas.paste((255,255,255,255),(x,y,x+w,y+h),m)
        records.append('char id=%d x=%d y=%d width=%d height=%d xoffset=%d yoffset=%d xadvance=%d page=0 chnl=15'%(ord(c),x,y,w,h,ox,oy,advance))
        x+=max(w,1)+2; row=max(row,h)
    atlas.save(str(out/(name+'.png')))
    lines=['info face="%s" size=%d bold=1 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1'%(name,size),'common lineHeight=%d base=%d scaleW=512 scaleH=256 pages=1 packed=0 alphaChnl=0 redChnl=4 greenChnl=4 blueChnl=4'%(ascent+descent,ascent),'page id=0 file="%s.png"'%name,'chars count=%d'%len(records)]+records+['kernings count=0']
    (out/(name+'.fnt')).write_text('\n'.join(lines)+'\n',encoding='ascii')
font('ClockBlack','ariblk.ttf',48,'0123456789:')
font('SerifBold','georgiab.ttf',19,' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:%-~')
font('BrandBlack','georgiab.ttf',15,' SUMIT0123456789%')
font('GraphSerif','georgiab.ttf',15,'0123456789:~- /C'+chr(176)+'?')
