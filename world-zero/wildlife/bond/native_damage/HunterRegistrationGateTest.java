package origins.partybond.root;

import java.util.concurrent.atomic.AtomicInteger;
import static origins.partybond.root.HunterRegistrationGate.Lease;

final class HunterRegistrationGateTest {
    private static int tests;
    private static void need(boolean value,String why){if(!value)throw new AssertionError(why);tests++;}
    private static Object ref(){return new Object();}
    private static Lease lease(long generation){
        return new Lease(ref(),ref(),ref(),ref(),ref(),ref(),ref(),generation);
    }
    public static void main(String[] args){
        var g=new HunterRegistrationGate<Object>();
        var installed=new AtomicInteger();Runnable register=installed::incrementAndGet;
        Lease a=lease(20);Object hostA=ref();
        need(!g.arm(a,hostA,()->false,register)&&installed.get()==0,"unattested must not register");
        need(g.owner()==null&&g.world(a.server(),a.world())==null,"closed wrapper inert");
        need(!g.arm(null,hostA,()->true,register)&&installed.get()==0,"missing lease");
        need(!g.arm(new Lease(a.server(),a.world(),a.actor(),a.connection(),a.exactTarget(),null,
            a.authorization(),a.generation()),hostA,()->true,register)&&installed.get()==0,"missing native session token");
        need(g.arm(a,hostA,()->true,register)&&installed.get()==1,"first approved arm");
        need(!g.arm(lease(21),ref(),()->true,register)&&installed.get()==1,"one active scope; second arm cannot replace");
        need(g.world(a.server(),a.world())==hostA&&g.owns(hostA),"exact scoped wrapper");
        need(g.world(ref(),a.world())==null&&g.world(a.server(),ref())==null,"foreign server/world wrappers inert");
        need(g.leaveWorld(a.world(),ref())==null&&g.leaveWorld(ref(),a.exactTarget())==null,"foreign unload ignored");
        need(g.disconnect(ref(),a.connection())==null&&g.disconnect(a.server(),ref())==null,"foreign disconnect ignored");
        need(g.stop(ref())==null&&g.retire(ref())==null&&g.owner()==hostA,"foreign stop/close ignored");
        need(g.disconnect(a.server(),a.connection())==hostA&&g.owner()==null,"exact disconnect retires immediately");
        need(g.disconnect(a.server(),a.connection())==null&&g.retire(hostA)==null,"repeat close idempotent");
        need(!g.arm(a,hostA,()->true,register),"old generation cannot rearm after logout");

        // Same account/world may rejoin with new native actor/network/authority.
        Lease b=new Lease(a.server(),a.world(),ref(),ref(),a.exactTarget(),ref(),ref(),21);
        Object hostB=ref();
        need(g.owner()==null,"login alone does not attach a scope");
        need(!g.arm(b,hostB,()->false,register)&&g.owner()==null,"fresh connection alone does not authorize");
        need(g.arm(b,hostB,()->true,register)&&installed.get()==1,"fresh independently approved rejoin reuses wrappers");
        need(g.disconnect(a.server(),a.connection())==null&&g.retire(hostA)==null&&g.owns(hostB),
             "stale disconnect or stale close cannot retire rejoin");
        need(g.leaveWorld(b.world(),b.exactTarget())==hostB&&g.owner()==null,"exact target unload retires");
        need(g.leaveWorld(b.world(),b.exactTarget())==null,"repeat target unload harmless");
        Lease c=lease(22);Object hostC=ref();
        need(g.arm(c,hostC,()->true,register)&&installed.get()==1,"later native instance uses the one bank");
        need(g.stop(a.server())==null&&g.owns(hostC),"old server stop cannot retire another instance");
        need(g.stop(c.server())==hostC&&g.owner()==null&&g.stop(c.server())==null,"exact stop logically unsubscribes");
        need(!g.arm(lease(21),ref(),()->true,register),"generation smaller than prior rejected across instances");

        var race=new HunterRegistrationGate<Object>();var approvals=new AtomicInteger();var calls=new AtomicInteger();
        Lease stale=lease(100);
        need(!race.arm(stale,ref(),()->approvals.getAndIncrement()==0,calls::incrementAndGet)&&calls.get()==1,
             "authority falls during append; no scope published");
        need(race.owner()==null&&!race.arm(stale,ref(),()->true,calls::incrementAndGet),"spent registration authorizer cannot replay");
        need(race.arm(lease(101),ref(),()->true,calls::incrementAndGet)&&calls.get()==1,"fresh scope may use intact installed bank");

        var partial=new HunterRegistrationGate<Object>();var parts=new AtomicInteger();
        need(!partial.arm(lease(1),ref(),()->true,()->{parts.incrementAndGet();throw new LinkageError("partial append");}),
             "partial listener registration rejected");
        need(!partial.free()&&partial.owner()==null,"partial install poisons bank with inert wrappers");
        need(!partial.arm(lease(2),ref(),()->true,parts::incrementAndGet)&&parts.get()==1,"no retry, no duplicate wrappers");

        var nested=new HunterRegistrationGate<Object>();Object owner=ref();
        need(nested.arm(lease(5),owner,()->true,()->{
            need(nested.owner()==null,"never publish during append");
            need(!nested.arm(lease(6),ref(),()->true,()->{}),"recursive arm blocked");
        })&&nested.owns(owner),"publish after successful explicit append");
        need(nested.retire(owner)==owner&&nested.owner()==null,"manual close drops active wrapper owner");
        System.out.printf("%d private Hunter registration/lifecycle assertions; no native event registered%n",tests);
    }
}
