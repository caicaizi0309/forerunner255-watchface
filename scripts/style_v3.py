from pathlib import Path
import shutil,datetime
root=Path(__file__).resolve().parent.parent
p=root/'source'/'SummitView.mc'
backup=root/'.local'/('alignment-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
backup.mkdir(parents=True)
shutil.copy2(str(p),str(backup/p.name))
shutil.copy2(str(root/'bin'/'SummitTimeline.prg'),str(backup/'SummitTimeline.prg'))
s=p.read_text(encoding='utf-8')
# Draw large text first; opaque glyph backgrounds can erase adjacent lines.
s=s.replace('        text(dc,39,51,_serifFont,days[date.day_of_week-1]+"."+date.day.format("%02d")+"."+date.month.format("%02d"),Graphics.TEXT_JUSTIFY_LEFT);','        var dateLabel=days[date.day_of_week-1]+"."+date.day.format("%02d")+"."+date.month.format("%02d");')
s=s.replace('        text(dc,20,79,_clockFont,time,Graphics.TEXT_JUSTIFY_LEFT);\n        text(dc,238,94,_brandFont,"SUMMIT",Graphics.TEXT_JUSTIFY_RIGHT);','''        dc.setColor(Graphics.COLOR_BLACK,Graphics.COLOR_TRANSPARENT);
        text(dc,24,82,_clockFont,time,Graphics.TEXT_JUSTIFY_LEFT);
        text(dc,43,47,_serifFont,dateLabel,Graphics.TEXT_JUSTIFY_LEFT);
        text(dc,238,91,_serifFont,"SUMMIT",Graphics.TEXT_JUSTIFY_RIGHT);''')
s=s.replace('24+((row==3)?5:0),112+row*20','30,113+row*20').replace('236-((row==3)?5:0),112+row*20','230,113+row*20')
s=s.replace('var xx=23;xx<238','var xx=30;xx<231')
# Give the lower graph a fixed sunrise and sunset readout with visible no-data state.
s=s.replace('dc.drawLine(39,226,221,226);','dc.drawLine(39,224,221,224);')
s=s.replace('return (224-30*steps/maximum).toNumber();','return (223-30*steps/maximum).toNumber();')
s=s.replace('dc.setPenWidth(2); drawSun(dc,_rise,true); drawSun(dc,_set,false); dc.setPenWidth(1);','''dc.setPenWidth(2);
        drawSun(dc,_rise,true);
        drawSun(dc,_set,false);
        dc.setPenWidth(1);''')
start=s.index('    function drawSun(dc,minute,rising) {')
s=s[:start]+'''    function drawSun(dc,minute,rising) {
        var labelX=rising?85:175;
        if(minute!=null) {
            var px=x(minute);
            dc.fillCircle(px,224,3);
            dc.drawLine(px,226,labelX,230);
        }
        var iconX=labelX-24;
        var tip=rising?234:240;
        var tail=rising?240:234;
        dc.drawLine(iconX,tail,iconX,tip);
        dc.drawLine(iconX,tip,iconX-3,tip+(rising?3:-3));
        dc.drawLine(iconX,tip,iconX+3,tip+(rising?3:-3));
        text(dc,labelX+5,237,Graphics.FONT_TINY,minute==null?"--:--":clock(minute),Graphics.TEXT_JUSTIFY_CENTER);
    }
}
'''
# A 19px SUMMIT is too wide beside 48px time; use a 15px serif font generated separately.
s=s.replace('text(dc,238,91,_serifFont,"SUMMIT"','text(dc,238,91,_brandFont,"SUMMIT"')
p.write_text(s,encoding='utf-8')
# Reuse the previous generator's font routine only.
old=(root/'scripts'/'style_v2.py').read_text(encoding='utf-8')
a=old.index('def font('); b=old.index("font('ClockBlack'",a)
from PIL import Image,ImageDraw,ImageFont
out=root/'resources'/'fonts'
for name in ['BrandBlack.fnt','BrandBlack.png']:
    shutil.copy2(str(out/name),str(backup/name))
exec(old[a:b])
font('BrandBlack','georgiab.ttf',15,' SUMIT0123456789%')
print('V3 alignment updated; backup:',backup)
