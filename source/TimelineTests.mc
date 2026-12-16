import Toybox.Test;
import Toybox.Lang;
import Toybox.Graphics;

(:test)
function firstUseAboveGoal(logger) {
    var s=Timeline.advance(null,20261216,800,9000,8000,false);
    Test.assert(s["hit"] == null);
    Test.assertEqual(s["goal"],8000);
    return true;
}
(:test)
function sampledCrossing(logger) {
    var s=Timeline.advance(null,20261216,800,7900,8000,false);
    s=Timeline.advance(s,20261216,815,8100,8000,false);
    Test.assertEqual(s["hit"],815);
    Test.assertEqual(s["approx"],true);
    return true;
}
(:test)
function goalEventCrossing(logger) {
    var s=Timeline.advance(null,20261216,800,7900,8000,false);
    s=Timeline.advance(s,20261216,802,8000,8000,true);
    Test.assertEqual(s["hit"],802);
    Test.assertEqual(s["approx"],false);
    return true;
}
(:test)
function midnightReset(logger) {
    var s=Timeline.advance(null,20261216,1430,8100,8000,true);
    s=Timeline.advance(s,20261217,1,12,8500,false);
    Test.assert(s["hit"] == null);
    Test.assertEqual(s["goal"],8500);
    Test.assertEqual((s["points"] as Lang.Array).size(),1);
    return true;
}
(:test)
function resetAndMissingData(logger) {
    var s=Timeline.advance(null,20261216,800,7900,8000,false);
    s=Timeline.advance(s,20261216,815,null,null,false);
    Test.assertEqual((s["last"] as Lang.Array)[1],7900);
    s=Timeline.advance(s,20261216,820,20,8000,false);
    Test.assertEqual((s["points"] as Lang.Array).size(),1);
    Test.assert(s["hit"] == null);
    return true;
}
(:test)
function goalChangeDoesNotRewriteHistory(logger) {
    var s=Timeline.advance(null,20261216,800,7900,8000,false);
    s=Timeline.advance(s,20261216,815,8100,10000,true);
    Test.assertEqual(s["goal"],8000);
    Test.assertEqual(s["approx"],true);
    return true;
}

(:test)
function timelineRenderingBranches(logger) {
    var buffer=Graphics.createBufferedBitmap({:width=>260,:height=>260});
    var bitmap=buffer.get();
    var dc=bitmap.getDc();
    dc.setColor(Graphics.COLOR_BLACK,Graphics.COLOR_WHITE);
    dc.clear();
    var view=new SummitView();
    view._rise=402; view._set=1095;
    view._state=Timeline.advance(null,20261216,600,1000,8000,false);
    view.drawTimeline(dc,1000);
    view._state=Timeline.advance(view._state,20261216,615,8100,8000,true);
    view.drawTimeline(dc,8100);
    view._state["approx"]=true;
    view.drawTimeline(dc,8100);
    view._rise=null;view._set=null;
    view.drawTimeline(dc,null);
    return true;
}
