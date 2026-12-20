package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
/** OFF F052 Unnerve. Two proven Flying Bond hits on the same hostile earn one scoped defense. */
final class RookideeUnnerve {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,TRACKED,ARMED,BASE,MITIGATED }
    record Scope(Read root,PlayerClass role,boolean flying,Object bond,Object life,Object room) {}
    record Enemy(UUID id,Object body,Object room,boolean eligibleHostile,boolean alive,boolean loaded) {}
    record Strike(UUID cast,UUID hit,Object attacker,Enemy target,int tick,boolean directFlyingBond,boolean actualDamage) {}
    record Incoming(UUID id,Object action,Enemy source,Object recipient,int tick,boolean ordinaryDirect,boolean pending,int damage) {}
    record Defense(Scope owner,Incoming exact,int percent) {}
    record Result(State state,int value) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        Strike provenStrike(Scope owner,int tick);
        Incoming pendingIncoming(Scope owner,int tick);
        boolean mitigateOnce(Defense exact);
    }
    private record First(Enemy target,UUID cast,int tick) {}
    private record Armed(Enemy target,int expires) {}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private final HashMap<UUID,First> first=new HashMap<>();
    private final HashSet<UUID> outgoing=new HashSet<>(),incoming=new HashSet<>();
    private Scope bound;private Armed armed;private int last=-1,ready;private boolean busy;
    private RookideeUnnerve(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static RookideeUnnerve candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new RookideeUnnerve(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F052 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F052");
        return new RookideeUnnerve(r,s,u,h);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&thread==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-200;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean enemy(Scope s,Enemy e){
        return e!=null&&id(e.id)&&e.body!=null&&e.body!=s.root.player()&&e.body!=s.root.pokemon()&&e.room==s.room
            &&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.eligibleHostile&&e.alive&&e.loaded;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.WARRIOR
            ||!s.flying||s.bond==null||s.life==null||s.room==null||!"cobblemon:rookidee".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F052".equals(d.family());
    }
    private void clear(){armed=null;first.clear();}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        bound=s;
        if(armed!=null&&t>=armed.expires)armed=null;
        first.values().removeIf(f->t-f.tick>100);
        return s;
    }
    Result strike(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null||t<ready||armed!=null)return r(State.REFUSED);
            var x=host.provenStrike(s,t);
            if(x==null||!id(x.cast)||!id(x.hit)||x.attacker!=s.root.player()||x.tick!=t||!x.directFlyingBond||!x.actualDamage
                ||!enemy(s,x.target)||outgoing.size()>=65536||!outgoing.add(x.hit))return r(State.REFUSED);
            var f=first.get(x.target.id);
            if(f!=null&&same(f.target,x.target)){
                if(f.cast.equals(x.cast))return r(State.REFUSED);
                armed=new Armed(x.target,t+60);ready=t+200;first.clear();return new Result(State.ARMED,t+60);
            }
            if(first.size()>=128&&!first.containsKey(x.target.id))return r(State.REFUSED);
            first.put(x.target.id,new First(x.target,x.cast,t));return r(State.TRACKED);
        }finally{busy=false;}
    }
    Result protect(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);
            var x=host.pendingIncoming(s,t);
            if(x==null||!id(x.id)||x.action==null||x.recipient!=s.root.player()||x.tick!=t||!x.ordinaryDirect||!x.pending
                ||x.damage<=0||!enemy(s,x.source)||incoming.size()>=65536||!incoming.add(x.id))return r(State.REFUSED);
            if(armed==null||!same(armed.target,x.source))return r(State.BASE);
            if(!host.mitigateOnce(new Defense(s,x,14)))return r(State.REFUSED);
            armed=null;return new Result(State.MITIGATED,14);
        }finally{busy=false;}
    }
}
