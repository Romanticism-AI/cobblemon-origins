package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F088: shared Water defense and alternating-range Eddy for one rush. */
final class PoliwagEddyRush{
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,EDDY,MITIGATED,WINDUP,RUSH }
    record Scope(Read root,PlayerClass role,boolean water,Object bond,Object life,Object room,V eye,V facing){}
    enum Band { POUND,WATER_GUN }
    record Hit(UUID cast,Object actor,Object room,int tick,double range,Band band,boolean actualDirectHostileBondHit){}
    record Incoming(UUID id,Object actor,Object victim,Object room,int tick,boolean actualPendingOrdinaryWater,int finalDamage){}
    record Rush(Scope caster,long seq,int tick,V facing,double length,double width,int percentB){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Hit exactSettledCast(Scope owner,int tick);
        Incoming exactIncomingWater(Scope owner,int tick);
        boolean mitigateWaterOnce(Scope owner,Incoming exact,int percent);
        boolean rushOnce(Rush exact);
    }
    private record Wind(long seq,int due,V facing){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> used=new HashSet<>();
    private Scope bound;private Wind pending;
    private int last=-1,ready,eddyReady;private Band prior;
    private final HashSet<UUID> incoming=new HashSet<>();private final int[] eddy=new int[2];private long serial=-1;private boolean busy;
    private PoliwagEddyRush(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static PoliwagEddyRush candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new PoliwagEddyRush(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F088 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F088");
        return new PoliwagEddyRush(r,s,u,h);
    }
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-340;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.WARRIOR||!s.water
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||s.facing==null||!s.facing.valid()
            ||Math.abs(s.facing.distance2(new V(0,0,0))-1)>1e-7||!"cobblemon:poliwag".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F088".equals(d.family());
    }
    private void clear(){java.util.Arrays.fill(eddy,0);pending=null;prior=null;}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        for(int i=0;i<eddy.length;i++)if(t>=eddy[i])eddy[i]=0;
        bound=s;return s;
    }
    private int count(){int hits=0;for(int exp:eddy)if(exp>0)hits++;return hits;}
    private void add(int t){for(int i=0;i<eddy.length;i++)if(eddy[i]==0){eddy[i]=t+200;break;}eddyReady=t+160;prior=null;}
    Result hit(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||t<eddyReady)return r(State.REFUSED);
            var x=host.exactSettledCast(s,t);
            if(x==null||x.cast==null||x.cast.equals(new UUID(0,0))||x.actor!=s.root.player()||x.room!=s.room||x.tick!=t
                ||!x.actualDirectHostileBondHit||x.band==null||!Double.isFinite(x.range)
                ||(x.band==Band.POUND?x.range<0||x.range>2.8:x.range<4.5||x.range>8)
                ||used.size()>=65536||!used.add(x.cast))return r(State.REFUSED);
            if(prior!=null&&prior!=x.band){add(t);return new Result(State.EDDY,count());}
            prior=x.band;return r(State.REFUSED);
        }finally{busy=false;}
    }
    Result protect(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||t<eddyReady)return r(State.REFUSED);
            var x=host.exactIncomingWater(s,t);
            if(x==null||x.id==null||x.id.equals(new UUID(0,0))||x.actor==null||x.actor==s.root.player()||x.actor==s.root.pokemon()
                ||x.victim!=s.root.player()||x.room!=s.room||x.tick!=t||!x.actualPendingOrdinaryWater||x.finalDamage<=0
                ||incoming.size()>=65536||!incoming.add(x.id)||!host.mitigateWaterOnce(s,x,20))return r(State.REFUSED);
            add(t);return new Result(State.MITIGATED,count());
        }finally{busy=false;}
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<ready)return r(State.REFUSED);
            serial=seq;pending=new Wind(seq,t+11,s.facing);return new Result(State.WINDUP,t+11);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due||!s.facing.equals(p.facing))return r(State.REFUSED);
            int pct=145+28*count();
            if(!host.rushOnce(new Rush(s,seq,t,p.facing,4.5,1.7,pct)))return r(State.REFUSED);
            ready=t+340;java.util.Arrays.fill(eddy,0);return new Result(State.RUSH,pct);
        }finally{busy=false;}
    }
}
