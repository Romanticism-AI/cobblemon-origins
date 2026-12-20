package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F090: settled swept Burrow Slip opens a separate Ground rider for Scratch. */
final class DiglettSandForce {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,PRIMED,HIT,MISS }
    enum Impact { REFUSED,MISS,ACTUAL_HIT }
    record Scope(Read root,PlayerClass role,boolean ground,Object bond,Object life,Object room,V feet,V eye){}
    record Enemy(UUID id,Object body,Object room,V point,boolean visibleLoadedHostile,boolean alive){}
    record Slip(UUID id,Object body,Object room,int tick,V origin,V endpoint,boolean ownBurrowSlip,
                boolean realSweptGroundAndSight,boolean notTeleportForcedOrSpeed){}
    record Attack(Scope caster,Enemy enemy,long seq,int tick,int normalPercentB,int groundPercentB){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Enemy exactAim(Scope caster,int tick);
        Slip exactSettledSlip(Scope owner,int tick);
        Impact executeExactOnce(Attack a);
    }
    private record Wind(Enemy target,long seq,int due){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private Scope bound;private Wind active;
    private final java.util.HashSet<UUID> runs=new java.util.HashSet<>();
    private int scratchReady,primeReady,primeUntil,last=-1;
    private long serial=-1;private boolean busy;
    private DiglettSandForce(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static DiglettSandForce candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new DiglettSandForce(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F090 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F090");
        return new DiglettSandForce(r,s,u,h);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-300;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.ROGUE
            ||!s.ground||s.bond==null||s.life==null||s.room==null||s.feet==null||!s.feet.valid()||s.eye==null||!s.eye.valid()
            ||!"cobblemon:diglett".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F090".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;primeUntil=0;active=null;return null;}
        if(bound!=null&&!same(bound,s)){primeUntil=0;active=null;}
        if(t>=primeUntil)primeUntil=0;
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e,double range){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.room==s.room&&e.point!=null&&e.point.valid()&&e.alive
            &&e.visibleLoadedHostile&&s.eye.distance2(e.point)<=range*range;
    }
    Result moved(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||t<primeReady)return r(State.REFUSED);
            var x=host.exactSettledSlip(s,t);
            if(x==null||!id(x.id)||x.body!=s.root.player()||x.room!=s.room||x.tick!=t||!x.ownBurrowSlip
                ||!x.realSweptGroundAndSight||!x.notTeleportForcedOrSpeed||x.origin==null||!x.origin.valid()
                ||!s.feet.equals(x.endpoint)||runs.size()>=65536)return r(State.REFUSED);
            double horizontal=Math.hypot(x.origin.x()-x.endpoint.x(),x.origin.z()-x.endpoint.z());
            if(horizontal<2||x.origin.distance2(x.endpoint)>3.8*3.8||!runs.add(x.id))return r(State.REFUSED);
            primeUntil=t+80;primeReady=t+160;return new Result(State.PRIMED,primeUntil);
        }finally{busy=false;}
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(active!=null&&t>active.due)active=null;
            if(s==null||seq<0||seq<=serial||active!=null||t<scratchReady)return r(State.REFUSED);
            var e=host.exactAim(s,t);if(!target(s,e,2.4))return r(State.REFUSED);
            serial=seq;active=new Wind(e,seq,t+5);return new Result(State.WINDUP,t+5);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var a=active;
            if(s==null||a==null||seq!=a.seq||t<a.due)return r(State.REFUSED);
            active=null;if(t!=a.due)return r(State.REFUSED);
            var e=host.exactAim(s,t);if(!target(s,e,2.4)||!same(e,a.target))return r(State.REFUSED);
            int bonus=primeUntil>0?32:0;
            var x=host.executeExactOnce(new Attack(s,e,seq,t,136,bonus));
            if(x==null||x==Impact.REFUSED)return r(State.REFUSED);
            scratchReady=t+100;
            if(x==Impact.MISS)return r(State.MISS);
            primeUntil=0;
            return new Result(State.HIT,bonus);
        }finally{busy=false;}
    }
}
