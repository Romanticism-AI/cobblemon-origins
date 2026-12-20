package origins.partybond.root;

import java.util.UUID;

final class HunterSessionScopeTest {
    private static final UUID ACTOR=new UUID(1,2),DEPLOYMENT=new UUID(3,4);
    private static final Object[] PARTS={new Object(),new Object(),new Object(),new Object(),new Object(),
        new Object(),new Object(),new Object(),ACTOR,DEPLOYMENT,new Object()};
    private static int tested;
    private static void check(boolean yes){tested++;if(!yes)throw new AssertionError("case "+tested);}
    private static HunterSessionScope.Facts facts(int deny){
        return new HunterSessionScope.Facts(deny!=0,deny!=1,deny!=2,deny!=3,deny!=4,deny!=5,deny!=6,
            deny!=7,deny!=8,deny==9,deny!=10,deny!=11);
    }
    private static HunterSessionScope.Seat seat(int tick,int badFact,int replaced,Object replacement){
        var p=PARTS.clone();
        if(replaced>=0)p[replaced]=replacement;
        return new HunterSessionScope.Seat(p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],
            (UUID)p[8],(UUID)p[9],p[10],facts(badFact),tick);
    }
    private static HunterSessionScope.Seat good(int tick){return seat(tick,-1,-1,null);}
    public static void main(String[] args)throws InterruptedException{
        var gate=new HunterSessionScope();
        check(gate.current(good(10))==null); // Observation is never opt-in.
        check(gate.optIn(null,good(10),15)==null);
        check(gate.optIn(good(10),null,15)==null);
        check(gate.optIn(good(10),good(11),15)==null);
        for(int duration:new int[]{-1,0,1201,Integer.MAX_VALUE})check(gate.optIn(good(10),good(10),duration)==null);
        check(gate.optIn(good(Integer.MAX_VALUE),good(Integer.MAX_VALUE),1)==null);
        check(gate.optIn(good(-1),good(-1),1)==null);
        for(int j=0;j<12;j++){
            var denial=seat(10,j,-1,null);
            check(!denial.good());
            check(gate.optIn(denial,denial,15)==null);
            check(gate.optIn(good(10),denial,15)==null);
            var active=gate.optIn(good(10),good(10),15);
            check(active!=null&&gate.current(denial)==null);
            check(gate.current(good(10))==null);
        }
        for(int j=0;j<PARTS.length;j++){
            var replacement=(j==8||j==9)?new UUID(4,5):new Object();
            var other=seat(10,-1,j,replacement);
            check(gate.optIn(good(10),other,15)==null);
            var active=gate.optIn(good(10),good(10),15);
            check(active!=null&&gate.current(other)==null);
            check(gate.current(good(10))==null);
            var missing=seat(10,-1,j,null);
            check(gate.optIn(missing,missing,15)==null);
        }
        for(int j:new int[]{8,9}){
            var zero=seat(10,-1,j,new UUID(0,0));
            check(gate.optIn(zero,zero,15)==null);
        }
        var alias=seat(10,-1,6,PARTS[2]);
        check(gate.optIn(alias,alias,15)==null);
        var first=gate.optIn(good(10),good(10),15);
        check(first!=null&&first.generation()>0&&first.until()==25);
        check(gate.optIn(good(10),good(10),1)==null);
        check(!gate.revoke(new Object()));
        check(gate.current(good(24))==first);
        check(gate.current(good(25))==null);
        check(gate.current(good(24))==null);
        check(gate.optIn(good(23),good(23),1)==null);
        var second=gate.optIn(good(25),good(25),3);
        check(second!=null&&second.generation()>first.generation()&&second.authorization()!=first.authorization());
        check(!gate.revoke(first.authorization())&&gate.current(good(25))==second);
        check(gate.current(good(26))==second&&gate.current(good(25))==null);
        var reconnect=new HunterSessionScope();
        var newChannel=seat(0,-1,4,new Object());
        check(reconnect.current(newChannel)==null);
        var third=reconnect.optIn(newChannel,newChannel,1200);
        check(third!=null&&third.generation()>second.generation());
        check(!reconnect.revoke(second.authorization()));
        check(reconnect.revoke(third.authorization())&&reconnect.current(newChannel)==null);
        check(!reconnect.revoke(third.authorization()));
        var lifetime=new HunterSessionScope();
        var active=lifetime.optIn(good(10),good(10),30);
        var original=active.seat();
        Object[] exact={original.server(),original.world(),original.actor(),original.connection(),original.target(),
            original.specimen(),original.signedSession(),original.deployment(),active.generation(),active.authorization()};
        for(int j=0;j<exact.length;j++){
            var wrong=exact.clone();
            wrong[j]=j==7?new UUID(33,33):j==8?(Object)Long.valueOf(active.generation()+1):new Object();
            check(!retire(lifetime,wrong)&&lifetime.current(good(10),active)==active);
        }
        var registered=new HunterRegistrationGate<Object>();
        Object firstHost=new Object();
        var firstLease=new HunterRegistrationGate.Lease(exact[0],exact[1],exact[2],exact[3],exact[4],
            exact[6],exact[9],(Long)exact[8]);
        check(registered.arm(firstLease,firstHost,()->lifetime.current(good(10))==active,()->{}));
        var removed=new java.util.concurrent.atomic.AtomicBoolean();
        var terminal=new Thread(()->{
            Object old=registered.leaveWorld(original.world(),original.target());
            removed.set(old==firstHost&&retire(lifetime,exact));
        });
        terminal.start();terminal.join();
        check(removed.get()&&registered.owner()==null&&lifetime.current(good(10),active)==null);
        check(!retire(lifetime,exact)&&lifetime.current(good(11))==null);
        // Unload and reload may preserve native object identities; new explicit approval is still required.
        var again=lifetime.optIn(good(12),good(12),20);
        check(again!=null&&again.generation()>active.generation()&&again.authorization()!=active.authorization());
        check(!retire(lifetime,exact)&&lifetime.current(good(12),again)==again);
        check(lifetime.current(null,active)==null&&lifetime.current(good(12),again)==again);
        for(int j:new int[]{3,4,5,6,7}){
            check(lifetime.current(seat(13,-1,j,new Object()),again)==null);
            check(lifetime.current(good(13))==null);
            again=lifetime.optIn(good(13),good(13),20);
            check(again!=null);
        }
        System.out.println(tested+" Hunter session/terminal-scope decisions passed");
    }
    private static boolean retire(HunterSessionScope gate,Object[] a){
        return gate.retireNative(a[0],a[1],a[2],a[3],a[4],a[5],a[6],(UUID)a[7],(Long)a[8],a[9]);
    }
}
