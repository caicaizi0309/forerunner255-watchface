
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import shutil, datetime
root=Path(__file__).resolve().parent.parent
backup=root/'.local'/('style-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
backup.mkdir(parents=True)
for p in ['source/SummitView.mc','bin/SummitTimeline.prg']:
    shutil.copy2(str(root/p),str(backup/Path(p).name))
out=root/'resources'/'fonts'
out.mkdir(exist_ok=True)
def font(name, face, size, chars):
    f=ImageFont.truetype('C:/Windows/Fonts/'+face,size)
    ascent,descent=f.getmetrics()
    # use tightly cropped glyphs with shared baseline and monochrome alpha
    atlas=Image.new('RGBA',(512,256),(255,255,255,0))
    x=y=1; row=0; records=[]
    for c in chars:
        mask=f.getmask(c,mode='L')
        w,h=mask.size
        advance=f.getsize(c)[0]
        # Pillow's getoffset is relative to the ascender line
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
font('BrandBlack','ariblk.ttf',15,' SUMIT0123456789%')
font('GraphSerif','georgiab.ttf',15,'0123456789:~')
(out/'fonts.xml').write_text('<fonts><font id="ClockBlack" filename="ClockBlack.fnt"/><font id="SerifBold" filename="SerifBold.fnt"/><font id="BrandBlack" filename="BrandBlack.fnt"/><font id="GraphSerif" filename="GraphSerif.fnt"/></fonts>',encoding='ascii')
p=root/'source'/'SummitView.mc'
s=p.read_text(encoding='utf-8')
s=s.replace('function initialize() { WatchFace.initialize(); }','''var _clockFont;
    var _serifFont;
    var _brandFont;
    var _graphFont;
    function initialize() {
        WatchFace.initialize();
        _clockFont=WatchUi.loadResource(Rez.Fonts.ClockBlack);
        _serifFont=WatchUi.loadResource(Rez.Fonts.SerifBold);
        _brandFont=WatchUi.loadResource(Rez.Fonts.BrandBlack);
        _graphFont=WatchUi.loadResource(Rez.Fonts.GraphSerif);
    }''')
s=s.replace('Graphics.FONT_XTINY,value,align','_graphFont,value,align')
s=s.replace('battery >= (i+1)*20 ? 4 : 1','battery >= (i+1)*20 ? 6 : 2')
s=s.replace('small(dc,130,36,battery.toNumber().toString()+"%",Graphics.TEXT_JUSTIFY_CENTER);','text(dc,130,31,_brandFont,battery.toNumber().toString()+"%",Graphics.TEXT_JUSTIFY_CENTER);')
s=s.replace('small(dc,30,52,days','text(dc,39,51,_serifFont,days')
a=s.index('        var font=Graphics.FONT_NUMBER_HOT;')
b=s.index('        var steps=',a)
s=s[:a]+'''        text(dc,20,79,_clockFont,time,Graphics.TEXT_JUSTIFY_LEFT);
        text(dc,238,94,_brandFont,"SUMMIT",Graphics.TEXT_JUSTIFY_RIGHT);
'''+s[b:]
s=s.replace('small(dc,30,115+row*18,labels[row],Graphics.TEXT_JUSTIFY_LEFT);','text(dc,24+((row==3)?5:0),112+row*20,_serifFont,labels[row],Graphics.TEXT_JUSTIFY_LEFT);')
s=s.replace('small(dc,231,115+row*18,values[row],Graphics.TEXT_JUSTIFY_RIGHT);','text(dc,236-((row==3)?5:0),112+row*20,_serifFont,values[row],Graphics.TEXT_JUSTIFY_RIGHT);')
s=s.replace('dc.drawLine(30,180,230,180);','''dc.setPenWidth(1);
        for(var xx=23;xx<238;xx+=4) { dc.fillRectangle(xx,184,2,2); }''')
s=s.replace('return (43+175*minute/1440.0).toNumber();','return (39+182*minute/1440.0).toNumber();')
s=s.replace('return (220-25*steps/maximum).toNumber();','return (224-30*steps/maximum).toNumber();')
s=s.replace('dc.drawLine(43,222,218,222);','''// dotted lower panel, clipped to the round face
        for(var yy=188;yy<257;yy+=4) {
            for(var xx=8;xx<252;xx+=4) {
                if((xx-130)*(xx-130)+(yy-130)*(yy-130)<123*123) {
                    dc.setColor(Graphics.COLOR_LT_GRAY,Graphics.COLOR_WHITE);
                    dc.fillRectangle(xx,yy,1,1);
                }
            }
        }
        dc.setColor(Graphics.COLOR_BLACK,Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        dc.drawLine(39,226,221,226);''')
s=s.replace('for(var dash=43;dash<218;dash+=6) { dc.drawLine(dash,gy,min(dash+3,218),gy); }','for(var dash=39;dash<221;dash+=7) { dc.drawLine(dash,gy,min(dash+4,221),gy); }')
s=s.replace('var previous = null as Lang.Array or Null;','dc.setPenWidth(3);\n            var previous = null as Lang.Array or Null;')
s=s.replace('maximum),1);','maximum),2);')
s=s.replace('drawSun(dc,_rise,true); drawSun(dc,_set,false);','dc.setPenWidth(2); drawSun(dc,_rise,true); drawSun(dc,_set,false); dc.setPenWidth(1);')
s=s.replace('px,222,2','px,226,3').replace('px,224,labelX,228','px,228,labelX,231').replace('small(dc,labelX,242','small(dc,labelX,244')
p.write_text(s,encoding='utf-8')
print('Updated; backup:',backup)
