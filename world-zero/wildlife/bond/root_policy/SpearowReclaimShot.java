package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
/** OFF F059 Keen Eye and exact aimed Reclaim Shot. */
final class SpearowReclaimShot {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,TRACKED,ARMED,WINDUP,HIT,MISS }
    record Scope(Read root,PlayerClass role,boolean normalFlying,Object bond,Object life,Object room,origins.partybond.root.PidgeyKeenEye.V eye) {}
    record Enemy(UUID id,Object body,Object room,origins.partybond.root.PidgeyKeenEye.V point,boolean eligibleHostile,boolean alive,boolean loaded) {}
    record Strike(UUID cast,UUID hit,Object attacker,Enemy target,int tick,boolean directNonProc,boolean actualDamage) {}
    record Shot(Scope owner,Enemy exact,long seq,int tick,int percentB) {}
    enum Confirm { REFUSED,MISS,HIT }
    record Result(State state,int value) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        Strike provenStrike(Scope owner,int tick);
        Enemy firstVisibleRay(Scope owner,int tick);
        boolean stationarySince(Scope owner,int start,int tick);
        Confirm shootOnce(Shot shot);
    }
    private record First(Enemy target,UUID cast,int tick) {}
    private record Armed(Enemy target,int expires) {}
    private record Wind(Enemy target,long seq,int due) {}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private final HashMap<UUID,First> first=new HashMap<>();
    private final HashSet<UUID> outgoing=new HashSet<>();
    private Scope bound;private Armed armed;private Wind pending;
    private long serial=-1;private int last=-1,ready,shotReady;private boolean busy;
    private SpearowReclaimShot(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static SpearowReclaimShot candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new SpearowReclaimShot(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F059 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F059");
        return new SpearowReclaimShot(r,s,u,h);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&thread==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-280;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean enemy(Scope s,Enemy e){
        return e!=null&&id(e.id)&&e.body!=null&&e.body!=s.root.player()&&e.body!=s.root.pokemon()&&e.room==s.room
            &&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.point!=null&&e.point.valid()&&e.eligibleHostile&&e.alive&&e.loaded;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.HUNTER
            ||s.eye==null||!s.eye.valid()||!s.normalFlying||s.bond==null||s.life==null||s.room==null||!"cobblemon:spearow".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F059".equals(d.family());
    }
    private void clear(){armed=null;pending=null;first.clear();}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        bound=s;
        if(armed!=null&&t>=armed.expires)armed=null;
        first.values().removeIf(f->t-f.tick>120);
        return s;
    }
    Result strike(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null||t<ready||armed!=null)return r(State.REFUSED);
            var x=host.provenStrike(s,t);
            if(x==null||!id(x.cast)||!id(x.hit)||x.attacker!=s.root.player()||x.tick!=t||!x.directNonProc||!x.actualDamage
                ||!enemy(s,x.target)||outgoing.size()>=65536||!outgoing.add(x.hit))return r(State.REFUSED);
            var prior=first.get(x.target.id);
            if(prior!=null&&same(prior.target,x.target)){
                if(prior.cast.equals(x.cast))return r(State.REFUSED);
                armed=new Armed(x.target,t+100);ready=t+160;first.clear();return new Result(State.ARMED,t+100);
            }
            if(first.size()>=128&&!first.containsKey(x.target.id))return r(State.REFUSED);
            first.put(x.target.id,new First(x.target,x.cast,t));return r(State.TRACKED);
        }finally{busy=false;}
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<shotReady||!host.stationarySince(s,t,t))return r(State.REFUSED);
            var e=host.firstVisibleRay(s,t);
            if(!enemy(s,e)||s.eye.distance2(e.point)>324)return r(State.REFUSED);
            serial=seq;pending=new Wind(e,seq,t+9);return new Result(State.WINDUP,t+9);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);var a=pending;
            if(s==null||a==null||seq!=a.seq||t<a.due)return r(State.REFUSED);
            pending=null;if(t!=a.due||!host.stationarySince(s,t-9,t))return r(State.REFUSED);
            var e=host.firstVisibleRay(s,t);if(!enemy(s,e)||!same(e,a.target)||s.eye.distance2(e.point)>324)return r(State.REFUSED);
            boolean enhanced=armed!=null&&same(armed.target,e);
            int pct=enhanced?180:145;
            var out=host.shootOnce(new Shot(s,e,seq,t,pct));
            if(out==null||out==Confirm.REFUSED)return r(State.REFUSED);
            if(enhanced)armed=null;
            shotReady=t+280;return new Result(out==Confirm.HIT?State.HIT:State.MISS,pct);
        }finally{busy=false;}
    }
}
