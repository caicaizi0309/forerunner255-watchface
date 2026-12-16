from pathlib import Path
import shutil,datetime
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent.parent
b=r/'.local'/('v5-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')); b.mkdir(parents=True)
for n in ['source/SummitView.mc','bin/SummitTimeline.prg','designer/index.html','resources/fonts/GraphSerif.fnt','resources/fonts/GraphSerif.png']:
 shutil.copy2(str(r/n),str(b/Path(n).name))
out=r/'resources'/'fonts'
old=(r/'scripts'/'style_v2.py').read_text(encoding='utf-8')
exec(old[old.index('def font('):old.index("font('ClockBlack'")])
font('GraphSerif','georgiab.ttf',15,'0123456789:~- /C'+chr(176)+'?')
p=r/'source'/'SummitView.mc'; s=p.read_text(encoding='utf-8')
s=s.replace('text(dc,238,96,_brandFont','text(dc,238,94,_brandFont')
s=s.replace('text(dc,227,118+row*20','text(dc,236,118+row*20')
s=s.replace('        for(var xx=15;xx<255;xx+=4) { dc.fillRectangle(xx,188,2,2); }\n','')
a=s.index('        // Temporary sampling diagnostic'); z=s.index('        dc.setPenWidth(1);',a); s=s[:a]+s[z:]
s=s.replace('"-- / -- C"','"-- / --\\u00B0C"').replace('+" C";','+"\\u00B0C";')
s=s.replace('getTextWidthInPixels(caption,Graphics.FONT_TINY)','getTextWidthInPixels(caption,_graphFont)').replace('text(dc,left+24,237,Graphics.FONT_TINY,caption','text(dc,left+24,237,_graphFont,caption')
s=s.replace('var left=(260-width-24)/2;','var left=((260-width-24)/2).toNumber();')
s=s.replace('text(dc,130,31,_brandFont','text(dc,130,31,_brandFont')
p.write_text(s,encoding='utf-8')
p=r/'designer'/'index.html'; s=p.read_text(encoding='utf-8')
s=s.replace("T('date','日期','WED.16.12',43,47,19)","T('date','日期','WED.16.12',32,58,19)").replace("24,82,48","24,87,48").replace("238,91,15","238,94,15").replace("30,113+i*20","27,118+i*20").replace("230,113+i*20","236,118+i*20")
s=s.replace("{id:'separator',label:'点阵分隔线',type:'separator',x:30,y:184,length:200,width:2,spacing:4,visible:true},","{id:'separator',label:'点阵分隔线',type:'separator',x:15,y:188,length:240,width:2,spacing:4,visible:false},")
s=s.replace("x:0,y:188,width:1","x:0,y:193,width:1")
s=s.replace("T('rise','日出','↑ 06:42',85,237,14,'Georgia','center'),T('set','日落','↓ 17:36',175,237,14,'Georgia','center')","{...T('weather','天气','13-17°C',130,237,15,'Georgia','center'),type:'weather'}")
s=s.replace("summit-layout-v3","summit-layout-v5").replace("恢复 V3","恢复 V5").replace("version:3,device","version:5,device")
s=s.replace("if(a.type==='text'){ctx.font=", "if(a.type==='weather'){ctx.font=a.weight+' '+a.size+'px '+a.family;ctx.textAlign='left';ctx.textBaseline='middle';let w=ctx.measureText(a.text).width,left=a.x-(w+24)/2,cx=left+9,cy=a.y;ctx.lineWidth=2;ctx.beginPath();ctx.arc(cx-3,cy-1,4,Math.PI,0);ctx.arc(cx+3,cy-2,5,Math.PI,0);ctx.lineTo(cx+8,cy+4);ctx.lineTo(cx-7,cy+4);ctx.lineTo(cx-7,cy);ctx.stroke();ctx.beginPath();ctx.moveTo(cx-4,cy+6);ctx.lineTo(cx-6,cy+9);ctx.moveTo(cx+3,cy+6);ctx.lineTo(cx+1,cy+9);ctx.stroke();ctx.fillText(a.text,left+24,cy);boxes[a.id]=[left,cy-10,w+24,20]}\nif(a.type==='text'){ctx.font=")
s=s.replace("if(a.type==='text'){field(","if(a.type==='text'||a.type==='weather'){field(")
p.write_text(s,encoding='utf-8')
print('V5 source, fonts, HTML updated; backup:',b)
