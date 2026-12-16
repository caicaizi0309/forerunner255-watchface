import Toybox.Application;
import Toybox.Background;
import Toybox.Time;
import Toybox.WatchUi;

(:background)
class SummitApp extends Application.AppBase {
    function initialize() { AppBase.initialize(); }
    function getInitialView() {
        Background.registerForTemporalEvent(new Time.Duration(900));
        Background.registerForGoalEvent(Application.GOAL_TYPE_STEPS);
        return [new SummitView()];
    }
    function getServiceDelegate() { return [new SummitService()]; }
    function onBackgroundData(data) { WatchUi.requestUpdate(); }
}
