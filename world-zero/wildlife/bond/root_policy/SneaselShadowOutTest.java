package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;
import static origins.partybond.root.SneaselShadowOut.State;
public final class SneaselShadowOutTest{
    private static final Object S=new Object(),W=new Object(),A=new Object(),SESSION=new Object(),PARTY=new Object(),MON=new Object(),ROOM=new Object();
    private static final UUID ACCOUNT=UUID.randomUUID(),SPECIMEN=UUID.randomUUID();
    private static Frame frame(int t,Object session){return new Frame(new Read(S,W,A,session,PARTY,MON,t,ACCOUNT,ACCOUNT,ACCOUNT,SPECIMEN,
        "cobblemon:sneasel",true,true,true,true),ROOM,new Box(-5,62,-5,5,68,5),new V(.5,64,.5),0,new Box(.2,64,.2,.8,65.8,.8));}
    private static Frame f(int t){return frame(t,SESSION);}
    private static final class GroundProbe implements Ground{
        boolean blocked,unloaded;
        public boolean loaded(int x,int z){return !unloaded;}
        public boolean drySupport(int x,int y,int z){return !blocked;}
        public boolean dryAir(int x,int y,int z){return true;}
        public boolean collisionFree(Box b){return true;}
    }
    private static class Run implements SneaselShadowOut.Attempt{
        final Frame f;final GroundProbe ground=new GroundProbe();int commits;boolean stale;
        Run(Frame f){this.f=f;}
        public Frame current(){return stale?frame(f.read().tick(),new Object()):f;}
        public Ground ground(){return ground;}
        public boolean commit(Frame x,Path p){commits++;return true;}
    }
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored){
        var g=new GroundProbe();ok(sweepDistance(f(0),Input.LEFT,g,3.5).arrival().equals(new V(4,64,.5)));
        ok(sweepDistance(f(0),Input.RIGHT,g,3.5).arrival().equals(new V(-3,64,.5))&&sweepDistance(f(0),Input.LEFT,g,2.5)==null);
        var s=new SneaselShadowOut(true);ok(new SneaselShadowOut(false).begin(1,0,f(0),Input.LEFT)==State.OFF);
        ok(s.begin(1,0,f(0),Input.BACK)==State.INVALID&&s.begin(1,0,f(0),Input.LEFT)==State.WINDUP);
        var a=new Run(f(4));ok(s.finish(1,3,a)==State.WAIT&&a.commits==0&&s.finish(1,4,a)==State.MOVED&&a.commits==1);
        ok(s.finish(1,4,a)==State.REPLAY&&s.recovering(11)&&!s.recovering(12)&&s.begin(2,263,f(263),Input.RIGHT)==State.COOLDOWN_ACTIVE);
        ok(s.begin(2,264,f(264),Input.RIGHT)==State.WINDUP);
        var blocked=new Run(f(268));blocked.ground.blocked=true;ok(s.finish(2,268,blocked)==State.UNSAFE&&blocked.commits==0);
        ok(s.begin(3,269,f(269),Input.RIGHT)==State.WINDUP);var stale=new Run(f(273));stale.stale=true;
        ok(s.finish(3,273,stale)==State.UNSAFE&&stale.commits==0);
        ok(s.begin(4,274,f(274),Input.RIGHT)==State.WINDUP&&s.finish(4,279,new Run(f(279)))==State.EXPIRED);
        System.out.println("PASS F022 exact 3.5 lateral dry sweep, four-tick cast, 260 recovery, obstruction/session/expiry and no rear/equipment grant");
    }
}
