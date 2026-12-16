import Toybox.ActivityMonitor;
import Toybox.Communications;
import Toybox.Application;
import Toybox.Background;
import Toybox.System;
import Toybox.Lang;
import Toybox.Time;
import Toybox.Time.Gregorian;

// Shared persistent daily samples. Missing time ranges are never fabricated.
(:background)
module Timeline {
    function record(goalEvent) {
        var now = Time.now();
        var local = Gregorian.info(now, Time.FORMAT_SHORT);
        var date = local.year * 10000 + local.month * 100 + local.day;
        var minute = local.hour * 60 + local.min;
        var info = ActivityMonitor.getInfo();
        var state = Application.Storage.getValue("timeline-v1") as Lang.Dictionary or Null;
        state = advance(state, date, minute, info.steps, info.stepGoal, goalEvent);
        Application.Storage.setValue("timeline-v1", state);
        return state;
    }
    function advance(state as Lang.Dictionary or Null, date, minute, steps, incomingGoal, goalEvent) as Lang.Dictionary {
        if (state == null || state["date"] != date) {
            state = {"date"=>date, "points"=>[], "goal"=>null,
                "hit"=>null, "approx"=>false, "last"=>null};
        }
        var goal = incomingGoal;
        if (steps == null) { return state; }
        // Keep the first valid goal for this day, so the historical crossing stays meaningful.
        if (state["goal"] == null && goal != null && goal > 0) { state["goal"] = goal; }
        goal = state["goal"];
        var points = state["points"] as Lang.Array;
        var last = state["last"] as Lang.Array or Null;
        if (last != null && (minute < last[0] || steps < last[1])) {
            // Clock rollback or tracker reset: start a new segment; keep bounded storage.
            points = [];
            state["points"] = points;
            state["hit"] = null;
            last = null;
        }
        if (goal != null && steps >= goal && state["hit"] == null) {
            if (goalEvent || (last != null && last[1] < goal)) {
                state["hit"] = minute;
                state["approx"] = !(goalEvent && incomingGoal == goal);
            }
            // Already above goal on first install: show the line but no invented hit time.
        }
        var latest = points.size() == 0 ? null : points[points.size()-1] as Lang.Array;
        if (latest == null || minute - latest[0] >= 15 || goalEvent) {
            if (points.size() < 110) { points.add([minute, steps]); }
        }
        state["last"] = [minute, steps];
        return state;
    }
}

(:background)
class SummitService extends System.ServiceDelegate {
    function initialize() { ServiceDelegate.initialize(); }
    function onTemporalEvent() {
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
    function onWeather(code as Lang.Number,data as Communications.ContentType or Null) as Void {
        try {
            if(code==200 && data instanceof Lang.Dictionary) {
                var daily=(data as Lang.Dictionary)["daily"] as Lang.Dictionary;
                Application.Storage.setValue("weather-v1",{"date"=>(daily["time"] as Lang.Array)[0],"low"=>(daily["temperature_2m_min"] as Lang.Array)[0],"high"=>(daily["temperature_2m_max"] as Lang.Array)[0],"code"=>(daily["weather_code"] as Lang.Array)[0]});
            }
        } catch(e) {}
        Background.exit(null);
    }
    function onGoalReached(goalType) {
        Timeline.record(goalType == Application.GOAL_TYPE_STEPS);
        Background.exit(null);
    }
}
