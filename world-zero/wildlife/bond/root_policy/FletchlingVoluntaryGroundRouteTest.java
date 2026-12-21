package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.FletchlingVoluntaryGroundRoute.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class FletchlingVoluntaryGroundRouteTest{
    static void ok(boolean b){if(!b)throw new AssertionError();}
    static Tick move(Scope s,int t,V a,V b,Kind k,Object input){return new Tick(s,new Object(),new Object(),new Object(),input,t,a,b,k,true,true,true,true,true,true);}
    public static void main(String[] args){
        var s=new Scope(new Object(),new Object(),new Object(),new Object(),UUID.randomUUID(),new Object(),new Object(),new Object(),new Object(),UUID.randomUUID());
        var f=new FletchlingVoluntaryGroundRoute(true,new Authority(){public boolean current(Scope x,V p,int t){return x==s;}public boolean accepted(Tick t){return true;}});
        var p=new V(0,0,0);ok(f.begin(s,p,100));
        for(int t=101;t<=140;t++){var q=new V((t-100)*.1,0,0);ok(f.advance(move(s,t,p,q,Kind.VOLUNTARY,new Object())));p=q;}
        var two=f.read(s,p,100,140);ok(two!=null&&two.voluntaryDistance()>3.99&&two.began()==100);
        var last=f.read(s,p,120,140);ok(last!=null&&last.voluntaryDistance()==2&&last.began()==120&&last.evaluator()==two.evaluator());
        ok(!f.advance(move(s,141,p,new V(5,0,0),Kind.TELEPORT,new Object()))&&f.read(s,p,120,140)==null);
        ok(f.begin(s,p,150));var token=new Object();var q=new V(5,0,0);ok(f.advance(move(s,151,p,q,Kind.VOLUNTARY,token)));
        ok(!f.advance(move(s,152,q,new V(6,0,0),Kind.VOLUNTARY,token))&&f.read(s,q,150,151)==null);
        ok(f.begin(s,q,160));ok(!f.advance(move(s,162,q,new V(6,0,0),Kind.VOLUNTARY,new Object())));
        var off=new FletchlingVoluntaryGroundRoute(false,null);ok(!off.begin(s,q,0));
        System.out.println("PASS F042 rolling exact voluntary ground proof, 40/80t window, read identity, teleport/replay/gap refusal");
    }
}
