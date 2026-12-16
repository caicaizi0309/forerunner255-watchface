from pathlib import Path
import shutil,datetime
r=Path(__file__).resolve().parent.parent
b=r/'.local'/('weather-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')); b.mkdir(parents=True)
for n in ['source/SummitView.mc','source/Timeline.mc','source/TimelineTests.mc','manifest.xml','bin/SummitTimeline.prg']:
 shutil.copy2(str(r/n),str(b/Path(n).name))
p=r/'manifest.xml'; s=p.read_text(encoding='utf-8').replace('<iq:uses-permission id="Background"/>','<iq:uses-permission id="Background"/><iq:uses-permission id="Communications"/>'); p.write_text(s,encoding='utf-8')
p=r/'source'/'Timeline.mc'; s=p.read_text(encoding='utf-8').replace('import Toybox.ActivityMonitor;','import Toybox.ActivityMonitor;\nimport Toybox.Communications;')
s=s.replace('function onTemporalEvent() { Timeline.record(false); Background.exit(null); }','''function onTemporalEvent() {
        Timeline.record(false);
        var now=Time.now().value();
        var previous=Application.Storage.getValue("weather-attempt-v1");
        if(previous!=null && now>=previous && now-previous<3600) { Background.exit(null); return; }
        Application.Storage.setValue("weather-attempt-v1",now);
        try {
            Communications.makeWebRequest("https://api.open-meteo.com/v1/forecast",
                {"latitude"=>22.54,"longitude"=>114.06,"daily"=>"weather_code,temperature_2m_max,temperature_2m_min","timezone"=>"Asia/Shanghai","forecast_days"=>1},
                {:method=>Communications.HTTP_REQUEST_METHOD_GET,:responseType=>Communications.HTTP_RESPONSE_CONTENT_TYPE_JSON},
                method(:onWeather));
        } catch(e) { Background.exit(null); }
    }
    function onWeather(code,data) {
        try {
            if(code==200 && data!=null && data["daily"]!=null) {
                var daily=data["daily"];
                Application.Storage.setValue("weather-v1",{"date"=>daily["time"][0],"low"=>daily["temperature_2m_min"][0],"high"=>daily["temperature_2m_max"][0],"code"=>daily["weather_code"][0]});
            }
        } catch(e) {}
        Background.exit(null);
    }''')
p.write_text(s,encoding='utf-8')
p=r/'source'/'SummitView.mc'; s=p.read_text(encoding='utf-8').replace('import Toybox.Weather;','import Toybox.Application;')
a=s.index('    function sunMinute('); z=s.index('    function onUpdate(',a); s=s[:a]+s[z:]
s=s.replace(' updateSun(now);','')
for old,new in [('24,82,_clockFont','24,87,_clockFont'),('43,47,_serifFont','32,58,_serifFont'),('238,91,_brandFont','238,96,_brandFont'),('30,113+row*20','27,118+row*20'),('230,113+row*20','236,118+row*20'),('var xx=30;xx<231','var xx=15;xx<255'),('xx,184,2,2','xx,188,2,2'),('var yy=188','var yy=193')]: s=s.replace(old,new)
s=s.replace('        drawSun(dc,_rise,true);\n        drawSun(dc,_set,false);','''        drawWeather(dc);
        // Temporary sampling diagnostic in the graph area.
        if(_state!=null) {
            var pts=_state["points"] as Lang.Array;
            var latest=_state["last"] as Lang.Array or Null;
            text(dc,130,195,Graphics.FONT_XTINY,"N="+pts.size().toString()+(latest==null?"":" "+clock(latest[0])),Graphics.TEXT_JUSTIFY_CENTER);
        }''')
a=s.index('    function drawSun('); s=s[:a]+'''    function drawWeather(dc) {
        var w=Application.Storage.getValue("weather-v1");
        var d=Gregorian.info(Time.now(),Time.FORMAT_SHORT);
        var today=d.year.format("%04d")+"-"+d.month.format("%02d")+"-"+d.day.format("%02d");
        var caption="-- / -- C";
        var code=-1;
        if(w!=null && w["date"].equals(today)) {
            caption=w["low"].toNumber().toString()+"-"+w["high"].toNumber().toString()+" C";
            code=w["code"].toNumber();
        }
        var width=dc.getTextWidthInPixels(caption,Graphics.FONT_TINY);
        var left=(260-width-24)/2;
        var cx=left+9; var cy=237;
        dc.setColor(Graphics.COLOR_BLACK,Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        if(code==0) {
            dc.drawCircle(cx,cy,4);
            for(var i=0;i<8;i+=1) {
                var angle=i*0.785398;
                dc.drawLine(cx+(6*Math.cos(angle)).toNumber(),cy+(6*Math.sin(angle)).toNumber(),cx+(9*Math.cos(angle)).toNumber(),cy+(9*Math.sin(angle)).toNumber());
            }
        } else if(code>=0) {
            dc.drawArc(cx-3,cy-1,4,Graphics.ARC_COUNTER_CLOCKWISE,0,180);
            dc.drawArc(cx+3,cy-2,5,Graphics.ARC_COUNTER_CLOCKWISE,0,180);
            dc.drawLine(cx-7,cy,cx-7,cy+4);
            dc.drawLine(cx-7,cy+4,cx+8,cy+4);
            dc.drawLine(cx+8,cy+4,cx+8,cy-2);
            if(code>=51) { dc.drawLine(cx-4,cy+6,cx-6,cy+9); dc.drawLine(cx+3,cy+6,cx+1,cy+9); }
        } else { text(dc,cx,cy,Graphics.FONT_TINY,"?",Graphics.TEXT_JUSTIFY_CENTER); }
        text(dc,left+24,237,Graphics.FONT_TINY,caption,Graphics.TEXT_JUSTIFY_LEFT);
    }
}
'''
# Ensure the foreground is refreshed even if background ran in the same minute.
s=s.replace('if(_minute!=epochMinute) { _state=Timeline.record(false); _minute=epochMinute; }','if(_minute!=epochMinute) { _state=Timeline.record(false); _minute=epochMinute; }')
p.write_text(s,encoding='utf-8')
print('V4 written, backup:',b)
