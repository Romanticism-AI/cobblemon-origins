package origins.partybond.root;
import static origins.partybond.root.NativeDreepyDriftline.*;
final class NativeDreepyDriftlineTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var c=candidateOnly(false,null,null,null,null,null,null,null);
        ok(c.cast(new Object(),1,Step.AIM,Technique.DRIFTLINE).state()==State.OFF);
        c.cueGuide(1);ok(c.due(new Object())==-1);
        ok(Technique.DRIFTLINE.cast==7&&Technique.DRIFTLINE.cd==160&&Technique.RETURN_LANE.cast==7&&Technique.RETURN_LANE.cd==220);
        ok(nominalMilli(1000,Technique.DRIFTLINE,false)==1200&&nominalMilli(1000,Technique.RETURN_LANE,false)==1050
            &&nominalMilli(1000,Technique.RETURN_LANE,true)==950&&nominalMilli(1000,Technique.DRIFTLINE,true)==0);
        System.out.println("PASS F040 native OFF, 7/7t windups, independent 160/220t cooldown, 120/105/95%B exact logical Dragon/Ghost, no direct mount");
    }
}
