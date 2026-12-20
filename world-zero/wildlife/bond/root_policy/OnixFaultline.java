package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F089: virtual unilateral Faultline, exact first crossing, owner-only Rock Head. */
final class OnixFaultline {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,ARMED,CROSSED,BASE,MITIGATED }
    enum Tier { NORMAL,ELIGIBLE_ELITE,NO_CONTROL }
    record Scope(Read root,Object guardian,Object life,Object bond,Object room,boolean rockGround,V eye){}
    record Enemy(UUID id,Object body,Object room,Tier tier,boolean actualLivingHostile){}
    record Trip(UUID event,long line,Enemy who,int tick,V prior,V after,boolean authoritativeSweptGrounded){}
    record Damage(Scope owner,Trip event,int basePercent,int threatPercent,int slow,int slowTicks){}
    record Incoming(UUID hit,Object action,Enemy source,Object recipient,int tick,int amount,boolean pendingOrdinaryDirect){}
    record Protection(Scope actor,Incoming incoming,int percent){}
    record Result(State state,int value){}
    interface Host {
        Scope scope(UUID caster,int t);
        boolean currentReservedGuardian(Scope s,int t);
        boolean visibleSupportedSegment(Scope s,V a,V b,int t);
        Trip exactTrip(Scope s,long line,int t);
        boolean applyCrossingOnce(Damage x);
        Incoming pendingDamage(Scope s,int t);
        boolean mitigateOnce(Protection x);
    }
    private record Line(long seq,V a,V b,int expires){}
    private record Wind(long seq,V a,V b,int due){}
    private record Guard(Enemy e,int expires){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> targets=new HashSet<>(),seen=new HashSet<>(),hits=new HashSet<>();
    private Scope bound;private Line line;private Wind pending;private Guard guard;
    private long serial=-1;private int last=-1,lineReady,shieldReady;private boolean busy;
    private OnixFaultline(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static OnixFaultline candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new OnixFaultline(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F089 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F089");
        return new OnixFaultline(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-240;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room
            &&a.guardian==b.guardian;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.guardian==null||!s.rockGround
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||!"cobblemon:onix".equals(s.root.species()))return false;
        var d=roots.assess(null,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F089".equals(d.family())&&host.currentReservedGuardian(s,t);
    }
    private void clear(){pending=null;line=null;guard=null;targets.clear();}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        bound=s;if(line!=null&&t>=line.expires){line=null;targets.clear();}
        if(guard!=null&&t>=guard.expires)guard=null;
        return s;
    }
    private boolean points(Scope s,V a,V b,int t){
        return a!=null&&b!=null&&a.valid()&&b.valid()&&Math.abs(Math.hypot(a.x()-b.x(),a.z()-b.z())-6)<1e-7
            &&s.eye.distance2(a)<=64&&s.eye.distance2(b)<=64&&host.visibleSupportedSegment(s,a,b,t);
    }
    private boolean enemy(Scope s,Enemy e){
        return e!=null&&id(e.id)&&e.body!=null&&e.body!=s.root.player()&&e.body!=s.root.pokemon()&&e.room==s.room
            &&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.tier!=null&&e.actualLivingHostile;
    }
    Result begin(int t,long seq,V a,V b){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<lineReady||!points(s,a,b,t))return r(State.REFUSED);
            serial=seq;pending=new Wind(seq,a,b,t+8);return new Result(State.WINDUP,t+8);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var w=pending;if(s==null||w==null||seq!=w.seq||t<w.due)return r(State.REFUSED);
            pending=null;if(t!=w.due||!points(s,w.a,w.b,t))return r(State.REFUSED);
            line=new Line(seq,w.a,w.b,t+120);targets.clear();lineReady=t+240;return new Result(State.ARMED,line.expires);
        }finally{busy=false;}
    }
    private static boolean crosses(Line l,V before,V after){
        if(before==null||after==null||!before.valid()||!after.valid())return false;
        double dx=l.b.x()-l.a.x(),dz=l.b.z()-l.a.z();
        double u=dx*(before.z()-l.a.z())-dz*(before.x()-l.a.x());
        double v=dx*(after.z()-l.a.z())-dz*(after.x()-l.a.x());
        if(!Double.isFinite(u)||!Double.isFinite(v)||u>=0||v<0)return false;
        double p=u/(u-v);
        double x=before.x()+p*(after.x()-before.x()),z=before.z()+p*(after.z()-before.z());
        double along=((x-l.a.x())*dx+(z-l.a.z())*dz)/36;
        return along>=0&&along<=1;
    }
    Result cross(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var l=line;if(s==null||l==null)return r(State.REFUSED);
            var x=host.exactTrip(s,l.seq,t);
            if(x==null||!id(x.event)||x.line!=l.seq||x.tick!=t||!x.authoritativeSweptGrounded||!enemy(s,x.who)
                ||!crosses(l,x.prior,x.after)||targets.size()>=4096||targets.contains(x.who.id)||seen.size()>=65536||!seen.add(x.event))
                return r(State.REFUSED);
            int slow=x.who.tier==Tier.NORMAL?16:x.who.tier==Tier.ELIGIBLE_ELITE?8:0;
            if(!host.applyCrossingOnce(new Damage(s,x,55,180,slow,slow==16?20:slow==8?15:0)))return r(State.REFUSED);
            targets.add(x.who.id);
            if(t>=shieldReady&&guard==null){guard=new Guard(x.who,t+80);shieldReady=t+180;}
            return r(State.CROSSED);
        }finally{busy=false;}
    }
    Result protect(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);
            var x=host.pendingDamage(s,t);
            if(x==null||!id(x.hit)||x.action==null||x.recipient!=s.root.player()||x.tick!=t||x.amount<=0||!enemy(s,x.source)
                ||!x.pendingOrdinaryDirect||hits.size()>=65536||!hits.add(x.hit))return r(State.REFUSED);
            if(guard==null||!same(guard.e,x.source))return r(State.BASE);
            if(!host.mitigateOnce(new Protection(s,x,18)))return r(State.REFUSED);
            guard=null;return new Result(State.MITIGATED,18);
        }finally{busy=false;}
    }
}
