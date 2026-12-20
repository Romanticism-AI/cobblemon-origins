package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F061: stationary Living Loam and capped Withdraw; no physical terrain effects. */
final class TurtwigWithdraw{
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,ANCHORED,BASE,LOAM,WITHDRAW }
    record Scope(Read root,Object reservedGuardian,Object room,Object life,Object bond,boolean grass,V feet,int maxHP){}
    record Motion(Object player,Object room,int from,int to,V anchor,boolean stayedSupported,boolean complete,double maximumDisplacement){}
    record Incoming(UUID id,Object action,Object attacker,Object victim,Object room,int tick,int damage,boolean ordinaryDirectHostile,
                    boolean pending){}
    record Cut(Scope target,Incoming exact,int prevention){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        boolean currentGuardian(Scope s,int tick);
        /** Null anchor asks for the position at 'from'; past trajectory must be loaded and complete. */
        Motion history(Scope s,int from,int tick,V anchor);
        Incoming pendingDamage(Scope s,int tick);
        boolean mitigateOnce(Cut c);
    }
    private record Cast(Scope source,long seq,int due){}
    private record Anchor(Scope s,int born,int expires){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private final HashSet<UUID> incoming=new HashSet<>();
    private Scope bound;private Cast cast;private Anchor active;
    private long serial=-1;private int ready,last=-1;private boolean busy;
    private TurtwigWithdraw(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static TurtwigWithdraw candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new TurtwigWithdraw(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F061 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F061");
        return new TurtwigWithdraw(r,s,u,h);
    }
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&thread==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-140;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room
            &&a.reservedGuardian==b.reservedGuardian;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.reservedGuardian==null||!s.grass
            ||s.bond==null||s.life==null||s.room==null||s.feet==null||!s.feet.valid()||s.maxHP<=0
            ||!"cobblemon:turtwig".equals(s.root.species()))return false;
        var d=roots.assess(null,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F061".equals(d.family())&&host.currentGuardian(s,t);
    }
    private boolean stationary(Scope s,int since,int tick,V fixed){
        if(since<0)return false;
        var m=host.history(s,since,tick,fixed);
        return m!=null&&m.player==s.root.player()&&m.room==s.room&&m.from==since&&m.to==tick&&m.anchor!=null&&m.anchor.valid()
            &&(fixed==null||fixed.equals(m.anchor))&&m.stayedSupported&&m.complete&&Double.isFinite(m.maximumDisplacement)
            &&m.maximumDisplacement>=0&&m.maximumDisplacement<=.5&&s.feet.distance2(m.anchor)<=.25;
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;cast=null;active=null;return null;}
        if(bound!=null&&!same(bound,s)){cast=null;active=null;}
        if(active!=null&&(t>=active.expires||!stationary(s,active.born,t,active.s.feet)))active=null;
        bound=s;return s;
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(cast!=null&&t>cast.due)cast=null;
            if(s==null||seq<0||seq<=serial||cast!=null||t<ready||!stationary(s,t,t,s.feet))return r(State.REFUSED);
            serial=seq;cast=new Cast(s,seq,t+2);return new Result(State.WINDUP,t+2);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var c=cast;
            if(s==null||c==null||seq!=c.seq||t<c.due)return r(State.REFUSED);
            cast=null;if(t!=c.due||!same(s,c.source)||!stationary(s,t-2,t,c.source.feet))return r(State.REFUSED);
            active=new Anchor(s,t,t+40);ready=t+140;return new Result(State.ANCHORED,t+40);
        }finally{busy=false;}
    }
    Result protect(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);
            var h=host.pendingDamage(s,t);
            if(h==null||h.id==null||h.id.equals(new UUID(0,0))||h.action==null||h.attacker==null||h.attacker==s.root.player()
                ||h.attacker==s.root.pokemon()||h.victim!=s.root.player()||h.room!=s.room||h.tick!=t||h.damage<=0
                ||!h.ordinaryDirectHostile||!h.pending||incoming.size()>=65536||!incoming.add(h.id))return r(State.REFUSED);
            int loam=stationary(s,t-20,t,null)?(int)((long)h.damage*8/100):0;
            int with=active==null?0:(int)Math.min((long)h.damage*28/100,(long)s.maxHP*10/100);
            int best=Math.max(loam,with);
            if(best==0)return r(State.BASE);
            if(!host.mitigateOnce(new Cut(s,h,best)))return r(State.REFUSED);
            return new Result(with>=loam?State.WITHDRAW:State.LOAM,best);
        }finally{busy=false;}
    }
}
