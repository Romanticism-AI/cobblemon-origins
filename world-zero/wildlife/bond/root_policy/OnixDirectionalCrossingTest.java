package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.OnixDirectionalCrossing.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class OnixDirectionalCrossingTest{
    private static int checks;
    static void ok(boolean b){if(!b)throw new AssertionError("F089 crossing "+checks);checks++;}
    public static void main(String[] args){
        var l=new Line(new V(-3,64,0),new V(3,64,0));var room=new Object();var mob=new Object();UUID e=UUID.randomUUID(),p=UUID.randomUUID();long t=1L<<34;
        ok(l.valid()&&CAST==8&&LIFE==120&&COOLDOWN==240&&DAMAGE==55&&THREAT==180&&ROCK_HEAD_PERCENT==18);
        ok(!new Line(new V(-3,64,0),new V(3,65,0)).valid());
        var from=new V(0,64,-.25);var to=new V(0,64,.25);var touch=new V(0,64,0);
        ok(l.enters(from,to));ok(!l.enters(to,from));ok(!l.enters(from,touch));ok(!l.enters(touch,to));
        ok(l.enters(new V(3,64,-.25),new V(3,64,.25)));ok(!l.enters(new V(3.01,64,-.25),new V(3.01,64,.25)));
        ok(!l.enters(new V(0,65,-.25),new V(0,65,.25)));
        var x=new OnixDirectionalCrossing(l,room,t);
        var hit=new Segment(new Object(),e,p,mob,room,t+1,from,to,true);
        ok(x.observe(hit));ok(!x.observe(hit));
        ok(!x.observe(new Segment(new Object(),UUID.randomUUID(),p,new Object(),room,t+2,from,to,true)));
        ok(!x.observe(new Segment(new Object(),UUID.randomUUID(),UUID.randomUUID(),mob,new Object(),t+2,from,to,true)));
        ok(!x.observe(new Segment(new Object(),UUID.randomUUID(),UUID.randomUUID(),mob,room,t+2,from,to,false)));
        x=new OnixDirectionalCrossing(l,room,t);
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+1,from,touch,true)));
        ok(x.observe(new Segment(new Object(),e,p,mob,room,t+2,touch,to,true)));
        x=new OnixDirectionalCrossing(l,room,t);
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+1,from,touch,true)));
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+3,touch,to,true)));
        x=new OnixDirectionalCrossing(l,room,t);
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+1,from,touch,true)));
        ok(!x.observe(new Segment(new Object(),e,p,new Object(),room,t+2,touch,to,true)));
        x=new OnixDirectionalCrossing(l,room,t);
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+1,from,touch,true)));
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+2,touch,from,true)));
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+3,touch,to,true)));
        x=new OnixDirectionalCrossing(l,room,t);
        ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+120,from,to,true)));
        ok(!x.observeNative(null,0));x.close();ok(!x.observe(new Segment(new Object(),e,p,mob,room,t+1,from,to,true)));
        System.out.println("F089 finite unilateral continuous directional crossing checks="+checks+"; detached geometry only, native motion/cast authority required");
    }
}
