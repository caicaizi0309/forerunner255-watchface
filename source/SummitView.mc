import Toybox.Activity;
import Toybox.ActivityMonitor;
import Toybox.Complications;
import Toybox.Graphics;
import Toybox.Math;
import Toybox.Lang;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;
import Toybox.Application;

class SummitView extends WatchUi.WatchFace {
    var _minute = null;
    var _state as Lang.Dictionary or Null = null;
    var _rise = null;
    var _set = null;
    var _sunCheck = null;
    var _sunDate = null;
    var _clockFont;
    var _serifFont;
    var _brandFont;
    var _graphFont;
    function initialize() {
        WatchFace.initialize();
        _clockFont=WatchUi.loadResource(Rez.Fonts.ClockBlack);
        _serifFont=WatchUi.loadResource(Rez.Fonts.SerifBold);
        _brandFont=WatchUi.loadResource(Rez.Fonts.BrandBlack);
        _graphFont=WatchUi.loadResource(Rez.Fonts.GraphSerif);
    }
    function max(a,b) { return a>b?a:b; }
    function min(a,b) { return a<b?a:b; }
    function text(dc, x, y, font, value, align) {
        dc.drawText(x, y, font, value, align | Graphics.TEXT_JUSTIFY_VCENTER);
    }
    function small(dc, x, y, value, align) {
        text(dc,x,y,_graphFont,value,align);
    }
    function metric(type) {
        try { return Complications.getComplication(new Complications.Id(type)).value; }
        catch(e) { return null; }
    }
    function number(value) { return value == null ? "--" : value.toNumber().toString(); }
    function clock(minute) { return (minute/60).toNumber().format("%02d") + ":" + (minute%60).format("%02d"); }
    function onUpdate(dc) {
        var now=Time.now();
        var epochMinute=(now.value()/60).toNumber();
        if(_minute!=epochMinute) { _state=Timeline.record(false); _minute=epochMinute; }
        dc.setColor(Graphics.COLOR_BLACK,Graphics.COLOR_WHITE); dc.clear();
        var battery=System.getSystemStats().battery;
        // Five independent arc segments, filled in 20% increments.
        for(var i=0;i<5;i+=1) {
            dc.setPenWidth(battery >= (i+1)*20 ? 6 : 2);
            dc.drawArc(130,130,115,Graphics.ARC_CLOCKWISE,126-i*15,114-i*15);
        }
        dc.setPenWidth(1);
        text(dc,130,31,_brandFont,battery.toNumber().toString()+"%",Graphics.TEXT_JUSTIFY_CENTER);
        var date=Gregorian.info(now,Time.FORMAT_SHORT);
        var days=["SUN","MON","TUE","WED","THU","FRI","SAT"];
        var dateLabel=days[date.day_of_week-1]+"."+date.day.format("%02d")+"."+date.month.format("%02d");
        var time=date.hour.format("%02d")+":"+date.min.format("%02d");
        dc.setColor(Graphics.COLOR_BLACK,Graphics.COLOR_TRANSPARENT);
        text(dc,24,87,_clockFont,time,Graphics.TEXT_JUSTIFY_LEFT);
        text(dc,32,58,_serifFont,dateLabel,Graphics.TEXT_JUSTIFY_LEFT);
        text(dc,238,94,_brandFont,"SUMMIT",Graphics.TEXT_JUSTIFY_RIGHT);
        var steps=ActivityMonitor.getInfo().steps;
        var body=metric(Complications.COMPLICATION_TYPE_BODY_BATTERY);
        var recovery=metric(Complications.COMPLICATION_TYPE_RECOVERY_TIME);
        var hr=Activity.getActivityInfo().currentHeartRate;
        var labels=["STEPS","BODY BAT","RECOVERY","HEART"];
        var values=[number(steps),number(body),recovery==null?"--":Math.ceil(recovery/60.0).toNumber().toString()+" H",number(hr)+" BPM"];
        for(var row=0;row<4;row+=1) {
            text(dc,27,118+row*20,_serifFont,labels[row],Graphics.TEXT_JUSTIFY_LEFT);
            text(dc,236,118+row*20,_serifFont,values[row],Graphics.TEXT_JUSTIFY_RIGHT);
        }
        dc.setPenWidth(1);
        drawTimeline(dc,steps);
    }
    function x(minute) { return (39+182*minute/1440.0).toNumber(); }
    function y(steps,maximum) { return (223-30*steps/maximum).toNumber(); }
    function drawTimeline(dc,steps) {
        // dotted lower panel, clipped to the round face
        for(var yy=193;yy<257;yy+=4) {
            for(var xx=8;xx<252;xx+=4) {
                if((xx-130)*(xx-130)+(yy-130)*(yy-130)<123*123) {
                    dc.setColor(Graphics.COLOR_LT_GRAY,Graphics.COLOR_WHITE);
                    dc.fillRectangle(xx,yy,1,1);
                }
            }
        }
        dc.setColor(Graphics.COLOR_BLACK,Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        dc.drawLine(39,224,221,224);
        if(_state!=null && steps!=null) {
            var goal=_state["goal"];
            var maximum=max(1,steps);
            if(goal!=null) { maximum=max(maximum,goal); }
            maximum=maximum*1.15;
            if(goal!=null && steps>=goal) {
                var gy=y(goal,maximum);
                for(var dash=39;dash<221;dash+=7) { dc.drawLine(dash,gy,min(dash+4,221),gy); }
                var hit=_state["hit"];
                if(hit!=null) {
                    dc.drawCircle(x(hit),gy,3);
                    // Approximate observation time is explicitly marked.
                    small(dc,min(193,max(67,x(hit))),189,(_state["approx"]?"~":"")+clock(hit),Graphics.TEXT_JUSTIFY_CENTER);
                }
            }
            dc.setPenWidth(3);
            var previous = null as Lang.Array or Null;
            var points=_state["points"] as Lang.Array;
            for(var i=0;i<points.size();i+=1) {
                var p=points[i] as Lang.Array;
                // Do not bridge periods without samples longer than 30 minutes.
                if(previous!=null && p[0]-previous[0]<=30) { dc.drawLine(x(previous[0]),y(previous[1],maximum),x(p[0]),y(p[1],maximum)); }
                dc.fillCircle(x(p[0]),y(p[1],maximum),2);
                previous=p;
            }
            var last=_state["last"] as Lang.Array or Null;
            if(previous!=null && last!=null && last[0]-previous[0]<=30) { dc.drawLine(x(previous[0]),y(previous[1],maximum),x(last[0]),y(last[1],maximum)); }
        }
        dc.setPenWidth(2);
        drawWeather(dc);
        dc.setPenWidth(1);
    }
    function drawWeather(dc) {
        var w=Application.Storage.getValue("weather-v1") as Lang.Dictionary or Null;
        var d=Gregorian.info(Time.now(),Time.FORMAT_SHORT);
        var today=d.year.format("%04d")+"-"+d.month.format("%02d")+"-"+d.day.format("%02d");
        var caption="-- / --\u00B0C";
        var code=-1;
        if(w!=null && w["date"].equals(today)) {
            caption=w["low"].toNumber().toString()+"-"+w["high"].toNumber().toString()+"\u00B0C";
            code=w["code"].toNumber();
        }
        var width=dc.getTextWidthInPixels(caption,_graphFont);
        var left=((260-width-24)/2).toNumber();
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
        text(dc,left+24,237,_graphFont,caption,Graphics.TEXT_JUSTIFY_LEFT);
    }
}
