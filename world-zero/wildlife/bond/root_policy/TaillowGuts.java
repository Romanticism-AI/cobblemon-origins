package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
/** OFF F060 Guts: one real hostile post-hit threshold crossing, not a low-health aura. */
final class TaillowGuts {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,ARMED,BUFFED }
    record Scope(Read root,PlayerClass role,boolean normalFlying,Object life,Object bond,Object room,int hp,int maxHP){}
    record Wound(UUID id,Object action,Object attacker,Object victim,Object room,int tick,int priorHP,int afterHP,int maxHP,
                 boolean actualOrdinaryDirectHostile){}
    record Output(Scope actor,Wound trigger,int expires,int speedPercent,int directDamagePercent){}
    record Result(State state,int expires){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Wound completedPostDamage(Scope s,int tick);
        boolean applyOwnerBuffOnce(Output output);
    }
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> wounds=new HashSet<>();
    private Scope bound;private int last=-1,ready,until;private boolean busy;
    private TaillowGuts(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static TaillowGuts candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new TaillowGuts(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F060 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F060");
        return new TaillowGuts(r,s,u,h);
    }
    private static Result r(State s){return new Result(s,0);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-440;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.ROGUE
            ||!s.normalFlying||s.bond==null||s.life==null||s.room==null||s.hp<=0||s.maxHP<s.hp
            ||!"cobblemon:taillow".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F060".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;until=0;return null;}
        if(bound!=null&&!same(bound,s))until=0;
        bound=s;if(t>=until)until=0;return s;
    }
    Result damage(int t){
        if(!open(t))return r(host==null?State.OFF:State.REFUSED);
        busy=true;
        try{
            var s=read(t);if(s==null||t<ready)return r(State.REFUSED);
            var x=host.completedPostDamage(s,t);
            if(x==null||x.id==null||x.id.equals(new UUID(0,0))||x.action==null||x.attacker==null
                ||x.attacker==s.root.player()||x.attacker==s.root.pokemon()||x.victim!=s.root.player()||x.room!=s.room
                ||x.tick!=t||!x.actualOrdinaryDirectHostile||x.maxHP!=s.maxHP||x.afterHP!=s.hp||x.priorHP>s.maxHP
                ||100L*x.priorHP<35L*s.maxHP||100L*x.afterHP>=35L*s.maxHP||wounds.size()>=65536||!wounds.add(x.id))
                return r(State.REFUSED);
            if(!host.applyOwnerBuffOnce(new Output(s,x,t+80,15,8)))return r(State.REFUSED);
            until=t+80;ready=t+440;return new Result(State.ARMED,until);
        }finally{busy=false;}
    }
    Result current(int t){
        if(!open(t))return r(host==null?State.OFF:State.REFUSED);
        busy=true;
        try{return read(t)!=null&&until>0?new Result(State.BUFFED,until):r(State.REFUSED);}
        finally{busy=false;}
    }
}
