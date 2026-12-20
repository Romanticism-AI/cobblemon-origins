package origins.partybond.root;

import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.UnaryOperator;
import static origins.partybond.root.HunterHitCorrelation.Scope;
import static origins.partybond.root.PidgeyKeenEye.*;

final class HunterHitCorrelationTest {
    private static final UUID POKEMON=UUID.fromString("026ec4d7-9441-4b4f-bda3-6e82bb52b32b");
    private static final V HIT=new V(4,124,6);
    private static int tests;
    private static void need(boolean yes,String reason){if(!yes)throw new AssertionError(reason);tests++;}
    private static Scope scope(int tick,long serial){
        return new Scope(new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),
                         new Object(),new Object(),new Object(),POKEMON,Affinity.FLYING,HIT,tick,serial,new Object());
    }
    private static Scope rewrite(Scope s,int pos,Object v){
        return new Scope(pos==0?v:s.world(),pos==1?v:s.actor(),pos==2?v:s.victim(),pos==3?v:s.source(),
            pos==4?v:s.session(),pos==5?v:s.connection(),pos==6?v:s.specimen(),pos==7?v:s.lease(),
            pos==8?v:s.encounter(),pos==9?v:s.activeBond(),pos==10?(UUID)v:s.pidgey(),pos==11?(Affinity)v:s.affinity(),
            pos==12?(V)v:s.impact(),pos==13?(Integer)v:s.tick(),pos==14?(Long)v:s.serial(),pos==15?v:s.primary());
    }
    private static HunterHitCorrelation seeded(Scope s){
        var c=new HunterHitCorrelation();
        need(c.begin(s,20,5),"pre won");
        return c;
    }
    private static HunterHitCorrelation.Proven end(HunterHitCorrelation c,Scope s,Scope observed,float hp,float base,float taken,boolean blocked){
        return c.finish(s.tick(),s.victim(),s.source(),observed,hp,base,taken,blocked);
    }
    private static void noHealth(Scope s,float hp,float base,float taken,boolean blocked,String why){
        need(end(seeded(s),s,s,hp,base,taken,blocked)==null,why);
    }
    private static void altered(Scope s,UnaryOperator<Scope> edit,String why){
        var c=seeded(s);
        need(end(c,s,edit.apply(s),17,5,4,false)==null,why);
        need(end(c,s,s,17,5,4,false)==null,"invalid matching callback burned");
    }
    public static void main(String[] args)throws Exception {
        Scope a=scope(125,5001);
        var c=new HunterHitCorrelation();
        need(end(c,a,a,17,5,4,false)==null,"AFTER alone");
        need(c.begin(a,20,5),"exact before accepted");
        var hit=end(c,a,a,17,5,4,false);
        need(hit!=null&&hit.before()==20&&hit.after()==17&&hit.scope().same(a),"actual finite, nonlethal native loss");
        need(end(c,a,a,17,5,4,false)==null,"double AFTER");
        need(!c.begin(scope(125,5002),20,5),"another authorization same tick fenced");
        need(!c.begin(rewrite(a,13,126),20,5),"stale grant across ticks");
        Scope next=scope(126,5002);
        need(c.begin(next,20,5)&&end(c,next,next,16,6,4,false)!=null,"next tick and fresh server authorization");
        need(!c.begin(scope(124,6000),20,5),"backwards tick refused");

        for(int i=0;i<10;i++){
            int index=i;
            altered(a,x->rewrite(x,index,new Object()),"look-alike native reference "+i);
        }
        altered(a,x->rewrite(x,10,new UUID(11,12)),"replacement Pidgey UUID");
        altered(a,x->rewrite(x,11,Affinity.NORMAL),"affinity drift");
        altered(a,x->rewrite(x,12,new V(5,124,6)),"native hit point drift");
        altered(a,x->rewrite(x,13,126),"later native tick in scope");
        altered(a,x->rewrite(x,14,5500L),"different host operation");
        altered(a,x->rewrite(x,15,new Object()),"other native invocation with same refs");
        altered(a,x->rewrite(x,15,null),"after native primary returned");
        need(!new HunterHitCorrelation().begin(rewrite(a,15,null),20,5),"same source but not actually Vanilla primary");
        altered(a,x->null,"no longer admitted");
        need(!new HunterHitCorrelation().begin(rewrite(a,11,Affinity.OTHER),20,5),"unapproved affinity");
        need(!new HunterHitCorrelation().begin(rewrite(a,10,new UUID(0,0)),20,5),"zero UUID");
        need(!new HunterHitCorrelation().begin(rewrite(a,12,new V(Double.NaN,10,10)),20,5),"nonfinite impact");
        need(!new HunterHitCorrelation().begin(a,Float.POSITIVE_INFINITY,4),"nonfinite health before");
        need(!new HunterHitCorrelation().begin(a,20,Float.NaN),"not actual damage before");
        noHealth(a,20,4,4,false,"absorbed or invulnerable, no health loss");
        noHealth(a,21,4,4,false,"healed");
        noHealth(a,0,60,40,false,"lethal");
        noHealth(a,17,5,0,false,"unapplied");
        noHealth(a,17,5,-4,false,"negative damage");
        noHealth(a,17,5,Float.POSITIVE_INFINITY,false,"nonfinite damage taken");
        noHealth(a,17,Float.NaN,4,false,"nonfinite base damage");
        noHealth(a,15,5,3,false,"loss exceeds native reported amount");
        noHealth(a,16,5,4,true,"shield blocked");
        noHealth(a,Float.NaN,5,4,false,"nonfinite health after");

        var inter=seeded(a);
        inter.noticeAllow(a.tick(),a.victim(),new Object()); // another native source inside this hit
        need(end(inter,a,a,17,5,4,false)==null,"reentrant loss cannot be blamed on Hunter");
        need(!inter.begin(scope(125,5010),20,5),"ambiguity fences same tick");
        var repeat=seeded(a);
        repeat.noticeAllow(a.tick(),a.victim(),a.source());
        need(end(repeat,a,a,17,5,4,false)==null,"duplicate pre hook");
        var other=seeded(a);
        other.noticeAllow(a.tick(),new Object(),new Object());
        need(other.finish(a.tick(),new Object(),a.source(),a,17,5,4,false)==null,"wrong target");
        need(end(other,a,a,17,5,4,false)!=null,"unrelated target does not forge or steal exact pair");
        var wrong=seeded(a);
        need(wrong.finish(a.tick(),a.victim(),new Object(),a,17,5,4,false)==null,"wrong raw source");
        need(end(wrong,a,a,17,5,4,false)==null,"ambiguous raw source fences");
        var late=seeded(a);
        need(late.finish(126,a.victim(),a.source(),a,17,5,4,false)==null,"later tick");
        need(!late.begin(rewrite(a,13,126),20,5),"abandoned pre not reusable");

        var t=seeded(a);
        var offThread=new AtomicBoolean();
        var worker=new Thread(()->offThread.set(end(t,a,a,17,5,4,false)!=null));
        worker.start();worker.join();
        need(!offThread.get(),"cross-thread AFTER denied");
        need(end(t,a,a,17,5,4,false)!=null,"cross-thread cannot consume");
        var exit=seeded(a);exit.cancel(a.tick());
        need(end(exit,a,a,17,5,4,false)==null,"logout/leave clears pending");
        need(!exit.begin(scope(125,5002),20,5),"logout does not reopen same tick");
        exit.close();
        need(!exit.begin(scope(126,5002),20,5),"revoked ingress cannot reopen");
        System.out.printf("%d Hunter ingress decision assertions; no native event dispatched%n",tests);
    }
}
