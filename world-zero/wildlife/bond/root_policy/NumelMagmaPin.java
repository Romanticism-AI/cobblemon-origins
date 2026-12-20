package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F078: actual stationary long cast and limited virtual magma pins. */
final class NumelMagmaPin{
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,HEAT,WINDUP,PINNED }
    record Scope(Read root,PlayerClass role,boolean fireGround,Object bond,Object life,Object room,V eye){}
    record Prep(UUID cast,Object actor,Object room,int started,int finished,boolean authenticBondCast,
                boolean voluntarilyStationary,boolean complete){}
    record Pin(long serial,V center,int expires){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Prep exactSettledPrep(Scope owner,int tick);
        boolean visibleValidPoint(Scope owner,V pos,int tick);
    }
    private record Wind(long seq,int due,V point){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> used=new HashSet<>();
    private Scope bound;private Wind pending;
    private int last=-1,ready,until,heatReady;
    private final java.util.ArrayList<Pin> pins=new java.util.ArrayList<>();private long serial=-1;private boolean busy;
    private NumelMagmaPin(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static NumelMagmaPin candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new NumelMagmaPin(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F078 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F078");
        return new NumelMagmaPin(r,s,u,h);
    }
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-200;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.MAGE||!s.fireGround
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||!"cobblemon:numel".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F078".equals(d.family());
    }
    private void clear(){until=0;pins.clear();pending=null;}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        if(t>=until)until=0;
        pins.removeIf(p->t>=p.expires);
        bound=s;return s;
    }
    Result prepared(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||t<heatReady||until>0)return r(State.REFUSED);
            var x=host.exactSettledPrep(s,t);
            if(x==null||x.cast==null||x.cast.equals(new UUID(0,0))||x.actor!=s.root.player()||x.room!=s.room
                ||x.started<0||x.finished!=t||t-x.started<11||!x.authenticBondCast||!x.voluntarilyStationary||!x.complete
                ||used.size()>=65536||!used.add(x.cast))return r(State.REFUSED);
            until=t+140;heatReady=t+180;return new Result(State.HEAT,until);
        }finally{busy=false;}
    }
    private boolean point(Scope s,V p,int t){return p!=null&&p.valid()&&s.eye.distance2(p)<=144&&host.visibleValidPoint(s,p,t);}
    Result begin(int t,long seq,V p){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<ready||!point(s,p,t))return r(State.REFUSED);
            serial=seq;pending=new Wind(seq,t+7,p);return new Result(State.WINDUP,t+7);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due||!point(s,p.point,t))return r(State.REFUSED);
            int expiry=t+(until>0?200:160);until=0;
            if(pins.size()==3)pins.removeFirst();
            pins.add(new Pin(seq,p.point,expiry));ready=t+140;
            return new Result(State.PINNED,expiry);
        }finally{busy=false;}
    }
    java.util.List<Pin> view(int t){
        if(!open(t))return java.util.List.of();busy=true;
        try{return read(t)==null?java.util.List.of():java.util.List.copyOf(pins);}
        finally{busy=false;}
    }
}
