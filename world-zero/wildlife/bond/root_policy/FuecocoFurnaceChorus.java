package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F071: one audited Beat per alternating successful Fire cast and one Chorus spend. */
final class FuecocoFurnaceChorus{
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Move { SYLLABLE,ARC,REST,CHORUS,OTHER }
    enum State { OFF,REFUSED,BEAT,WINDUP,CHORUS }
    record Scope(Read root,PlayerClass role,boolean fire,Object bond,Object life,Object room,V eye,V facing){}
    record Hit(UUID cast,Object actor,Object room,Move move,int tick,boolean actualDirectHostileDamage,boolean echoOrPulse){}
    record Chorus(Scope caster,long seq,int tick,V facing,int length,double width,int percentB){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Hit exactSettledCast(Scope owner,int tick);
        boolean chorusOnce(Chorus exact);
    }
    private record Wind(long seq,int due,V facing){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> used=new HashSet<>();
    private Scope bound;private Wind pending;
    private int last=-1,ready,until,beats;private Move prior;private long serial=-1;private boolean busy;
    private FuecocoFurnaceChorus(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static FuecocoFurnaceChorus candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new FuecocoFurnaceChorus(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F071 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F071");
        return new FuecocoFurnaceChorus(r,s,u,h);
    }
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-340;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.MAGE||!s.fire
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||s.facing==null||!s.facing.valid()
            ||Math.abs(s.facing.distance2(new V(0,0,0))-1)>1e-7||!"cobblemon:fuecoco".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F071".equals(d.family());
    }
    private void clear(){beats=0;prior=null;pending=null;}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        if(t>=until)beats=0;
        bound=s;return s;
    }
    Result hit(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);
            var x=host.exactSettledCast(s,t);
            if(x==null||x.cast==null||x.cast.equals(new UUID(0,0))||x.actor!=s.root.player()||x.room!=s.room||x.tick!=t
                ||x.move==null||x.move==Move.OTHER||x.move==Move.CHORUS||!x.actualDirectHostileDamage||x.echoOrPulse
                ||used.size()>=65536||!used.add(x.cast)||prior==x.move)return r(State.REFUSED);
            prior=x.move;if(beats==2)return r(State.REFUSED);
            beats++;until=t+140;return new Result(State.BEAT,beats);
        }finally{busy=false;}
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<ready)return r(State.REFUSED);
            serial=seq;pending=new Wind(seq,t+13,s.facing);return new Result(State.WINDUP,t+13);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due||!s.facing.equals(p.facing))return r(State.REFUSED);
            int pct=125+20*beats;
            if(!host.chorusOnce(new Chorus(s,seq,t,p.facing,8,2.5,pct)))return r(State.REFUSED);
            ready=t+340;beats=0;return new Result(State.CHORUS,pct);
        }finally{busy=false;}
    }
}
