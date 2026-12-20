package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
/** OFF F069 Shell Armor, a one-hit frontal fallback, not a global crit or barrier override. */
final class DwebbleShellArmor {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,ARMED,BASE,MITIGATED }
    record Scope(Read root,Object configuredGuardian,Object room,Object life,Object bond,boolean bugRock){}
    record Crouch(Object actor,Object room,int from,int through,UUID uninterrupted,boolean groundedAll,boolean crouchedAll){}
    record Hit(UUID id,Object action,Object source,Object target,Object room,int tick,boolean pending,boolean front,
               boolean ordinaryHostileAutoAttack,boolean ownBarrierAlreadyCovers,int damage){}
    record Reduction(Scope owner,Hit incoming,int percent){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int t);
        boolean currentlyReservedGuardian(Scope s,int t);
        Crouch exactCrouchWindow(Scope s,int t);
        Hit pendingIncoming(Scope s,int t);
        boolean reduceOnce(Reduction exact);
    }
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> usedCrouch=new HashSet<>(),hits=new HashSet<>();
    private Scope bound;private boolean busy;private int last=-1,ready,until;
    private DwebbleShellArmor(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static DwebbleShellArmor candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new DwebbleShellArmor(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F069 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F069");
        return new DwebbleShellArmor(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-160;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life
            &&a.room==b.room&&a.configuredGuardian==b.configuredGuardian;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.configuredGuardian==null
            ||!s.bugRock||s.room==null||s.life==null||s.bond==null||!"cobblemon:dwebble".equals(s.root.species()))return false;
        var d=roots.assess(null,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F069".equals(d.family())&&host.currentlyReservedGuardian(s,t);
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;until=0;return null;}
        if(bound!=null&&!same(bound,s))until=0;
        bound=s;if(t>=until)until=0;return s;
    }
    Result crouch(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null||t<ready||until>0)return r(State.REFUSED);
            var c=host.exactCrouchWindow(s,t);
            if(c==null||!id(c.uninterrupted)||c.actor!=s.root.player()||c.room!=s.room||c.from<0||c.through!=t
                ||t-c.from<14||!c.groundedAll||!c.crouchedAll||usedCrouch.size()>=65536||!usedCrouch.add(c.uninterrupted))
                return r(State.REFUSED);
            until=t+80;ready=t+160;return new Result(State.ARMED,until);
        }finally{busy=false;}
    }
    Result protect(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);
            var h=host.pendingIncoming(s,t);
            if(h==null||!id(h.id)||h.action==null||h.source==null||h.source==s.root.player()||h.source==s.root.pokemon()
                ||h.target!=s.root.player()||h.room!=s.room||h.tick!=t||!h.pending||h.damage<=0||hits.size()>=65536||!hits.add(h.id))
                return r(State.REFUSED);
            if(until==0||!h.front||!h.ordinaryHostileAutoAttack||h.ownBarrierAlreadyCovers)return r(State.BASE);
            if(!host.reduceOnce(new Reduction(s,h,15)))return r(State.REFUSED);
            until=0;return new Result(State.MITIGATED,15);
        }finally{busy=false;}
    }
}
