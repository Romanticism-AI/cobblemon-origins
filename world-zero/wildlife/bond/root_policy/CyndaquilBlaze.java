package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F067: actual frontal autoattack evasion and separately scoped Ember Quills. */
final class CyndaquilBlaze {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,ARMED,BLAZE,WINDUP,HIT,MISS }
    record Scope(Read root,PlayerClass role,boolean fire,Object bond,Object life,Object room,V feet,V facing,int hp,int maxHP,boolean outsidePositionalDuel) {}
    record Step(UUID id,Object body,Object room,int tick,V before,V after,boolean actualBaseAshstep,
                boolean nativeSweptLoaded,boolean voluntaryLateral) {}
    record Telegraph(UUID id,Object attack,Object target,Object room,int tick,UUID step,
                     boolean frontalUnscriptedAutoattack,boolean actuallyResolved,boolean oldWouldHit,boolean newWouldHit) {}
    record Quills(Scope s,long seq,int tick,V facing,int fullAngle,int range,int basePercentB,int bonusFirstHitPercentB) {}
    enum Commit { REFUSED,MISS,ACTUAL_HIT }
    record Result(State state,int value) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        Step settledStep(Scope s,int tick);
        Telegraph settledAttack(Scope s,Step exact,int tick);
        Commit quillsOnce(Quills exact);
    }
    private record Wind(long seq,int due,V facing){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private final HashSet<UUID> steps=new HashSet<>(),attacks=new HashSet<>();
    private Scope bound;private Step step;private Wind pending;
    private int primeUntil;
    private int last=-1,passiveReady,quillsReady;private long serial=-1;private boolean busy;
    private CyndaquilBlaze(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static CyndaquilBlaze candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new CyndaquilBlaze(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F067 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F067");
        return new CyndaquilBlaze(r,s,u,h);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&thread==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-240;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.ROGUE
            ||!s.fire||s.hp<=0||s.maxHP<s.hp||s.bond==null||s.life==null||s.room==null||s.feet==null||!s.feet.valid()||s.facing==null
            ||!s.facing.valid()||Math.abs(s.facing.distance2(new V(0,0,0))-1)>1e-7||!"cobblemon:cyndaquil".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F067".equals(d.family());
    }
    private void clear(){step=null;pending=null;primeUntil=0;}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        if(step!=null&&t-step.tick>6)step=null;
        if(t>=primeUntil)primeUntil=0;
        bound=s;return s;
    }
    Result observeStep(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);
            var d=host.settledStep(s,t);
            if(d==null||!id(d.id)||d.body!=s.root.player()||d.room!=s.room||d.tick!=t||d.before==null||!d.before.valid()
                ||d.after==null||!d.after.equals(s.feet)||!d.actualBaseAshstep||!d.nativeSweptLoaded||!d.voluntaryLateral
                ||d.before.distance2(d.after)<=0||d.before.distance2(d.after)>9||steps.size()>=65536||!steps.add(d.id))
                return r(State.REFUSED);
            step=d;return new Result(State.ARMED,t+6);
        }finally{busy=false;}
    }
    Result observeAttack(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null||step==null||t<passiveReady)return r(State.REFUSED);
            var hit=host.settledAttack(s,step,t);
            if(hit==null||!id(hit.id)||hit.attack==null||hit.target!=s.root.player()||hit.room!=s.room||hit.tick!=t
                ||!step.id.equals(hit.step)||!s.feet.equals(step.after)||!hit.frontalUnscriptedAutoattack||!hit.actuallyResolved
                ||!hit.oldWouldHit||hit.newWouldHit||attacks.size()>=65536||!attacks.add(hit.id))return r(State.REFUSED);
            step=null;primeUntil=t+100;passiveReady=t+240;return new Result(State.BLAZE,primeUntil);
        }finally{busy=false;}
    }
    Result beginQuills(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<quillsReady)return r(State.REFUSED);
            serial=seq;pending=new Wind(seq,t+3,s.facing);return new Result(State.WINDUP,t+3);
        }finally{busy=false;}
    }
    Result finishQuills(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);var w=pending;
            if(s==null||w==null||w.seq!=seq||t<w.due)return r(State.REFUSED);
            pending=null;
            if(t!=w.due||!s.facing.equals(w.facing))return r(State.REFUSED);
            boolean primed=primeUntil>0;
            boolean fallback=!primed&&t>=passiveReady&&s.outsidePositionalDuel&&100L*s.hp<40L*s.maxHP;
            int pct=85+(primed?18:fallback?8:0);
            var x=host.quillsOnce(new Quills(s,seq,t,w.facing,70,3,85,pct-85));
            if(x==null||x==Commit.REFUSED)return r(State.REFUSED);
            quillsReady=t+80;
            if(x==Commit.MISS)return r(State.MISS);
            if(primed)primeUntil=0;
            else if(fallback)passiveReady=t+240;
            return new Result(State.HIT,pct);
        }finally{busy=false;}
    }
}
