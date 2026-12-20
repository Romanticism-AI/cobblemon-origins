package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F053: rare low-health bow hit chain and exact Leaf Dart. */
final class RowletOvergrow {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,HIT,MISS,TRACKED,ARMED }
    enum Impact { REFUSED,MISS,ACTUAL_DIRECT_HIT }
    record Scope(Read root,PlayerClass role,boolean grassFlying,Object bond,Object life,Object fight,V eye,int health,int maxHealth){}
    record Enemy(UUID id,Object body,Object fight,V hitpoint,boolean firstLoadedVisibleHostile,boolean alive,boolean eligibleHostile){}
    record Shot(Scope s,Enemy target,long seq,int tick,int percentB){}
    record BowHit(UUID cast,UUID event,Object shooter,Enemy target,int tick,boolean directActualBowDamage){}
    record Result(State state,int value){}
    interface Host {
        Scope scope(UUID owner,int tick);
        Enemy first(Scope owner,int tick);
        BowHit exactBowHit(Scope owner,int tick);
        Impact leafDartOnce(Shot exact);
    }
    private record Windup(long seq,int due,Enemy target){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private Scope bound;private Windup active;
    private int phase,expires,dartReady,passiveReady,last=-1;
    private final java.util.HashSet<UUID> casts=new java.util.HashSet<>(),events=new java.util.HashSet<>();
    private long serial=-1;private boolean busy;
    private RowletOvergrow(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static RowletOvergrow candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new RowletOvergrow(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F053 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F053");
        return new RowletOvergrow(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&thread==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-260;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.fight==b.fight;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.HUNTER||!s.grassFlying
            ||s.bond==null||s.life==null||s.fight==null||s.eye==null||!s.eye.valid()||s.health<=0||s.maxHealth<s.health
            ||!"cobblemon:rowlet".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F053".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;active=null;phase=0;return null;}
        if(bound!=null&&!same(bound,s)){active=null;phase=0;}
        if(phase==2&&t>=expires)phase=0;
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e){return eligible(s,e)&&e.firstLoadedVisibleHostile&&s.eye.distance2(e.hitpoint)<=169;}
    private boolean eligible(Scope s,Enemy e){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.fight==s.fight&&e.hitpoint!=null&&e.hitpoint.valid()&&e.alive&&e.eligibleHostile;
    }
    Result bowHit(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);
            if(s==null||t<passiveReady||phase==2||100L*s.health>=45L*s.maxHealth)return r(State.REFUSED);
            var x=host.exactBowHit(s,t);
            if(x==null||!id(x.cast)||!id(x.event)||x.shooter!=s.root.player()||x.tick!=t||!x.directActualBowDamage
                ||!eligible(s,x.target)||casts.size()>=65536||events.size()>=65536||casts.contains(x.cast)||!events.add(x.event))
                return r(State.REFUSED);
            casts.add(x.cast);
            if(++phase==1)return r(State.TRACKED);
            expires=t+120;passiveReady=t+240;
            return new Result(State.ARMED,expires);
        }finally{busy=false;}
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(active!=null&&t>active.due)active=null;
            if(s==null||seq<0||seq<=serial||active!=null||t<dartReady)return r(State.REFUSED);
            var e=host.first(s,t);if(!target(s,e))return r(State.REFUSED);
            serial=seq;active=new Windup(seq,t+5,e);return new Result(State.WINDUP,t+5);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);var a=active;
            if(s==null||a==null||seq!=a.seq||t<a.due)return r(State.REFUSED);
            active=null;if(t!=a.due)return r(State.REFUSED);
            var e=host.first(s,t);
            if(!target(s,e)||!e.id.equals(a.target.id)||e.body!=a.target.body)return r(State.REFUSED);
            int pct=112+(phase==2?25:0);
            var x=host.leafDartOnce(new Shot(s,e,seq,t,pct));
            if(x==null||x==Impact.REFUSED)return r(State.REFUSED);
            dartReady=t+80;if(phase==2)phase=0;
            return new Result(x==Impact.MISS?State.MISS:State.HIT,pct);
        }finally{busy=false;}
    }
}
