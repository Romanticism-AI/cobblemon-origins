package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F055 Thread Guard: one target-wide shared slot, no redirected hit. */
final class SewaddleThreadGuard {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,ARMED,BASE,MITIGATED }
    record Scope(Read root,Object guardian,Object room,Object life,Object bond,boolean bugGrass,V eye){}
    record Ally(UUID id,Object body,Object room,Object session,V pos,boolean loaded,boolean visible,
               boolean alive,boolean allyAndConsent,int maxHP){}
    record Hit(UUID id,Object action,Object attacker,Object target,Object room,int tick,int ordinaryDamage,boolean directHostile,boolean pending){}
    record Reduction(Scope caster,Ally ally,Hit hit,int prevention){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        boolean currentReservedGuardian(Scope caster,int tick);
        Ally recipient(Scope caster,UUID player,int tick);
        Hit pending(Scope caster,Ally recipient,int tick);
        boolean applyExactOnce(Reduction exact);
    }
    /** All candidate instances on one server must use one coordinator on the same native worker. */
    static final class Registry {
        private final Thread thread=Thread.currentThread();
        private final Object server;
        private int last=-1;
        private boolean busy;
        private final HashMap<UUID,Guard> byTarget=new HashMap<>();
        private final HashSet<UUID> seenHits=new HashSet<>();
        private Registry(Object server){this.server=java.util.Objects.requireNonNull(server);}
        static Registry forServer(Object server){return new Registry(server);}
    }
    private record Guard(SewaddleThreadGuard who,Scope caster,Ally target,int expires){}
    private record Pending(Scope caster,Ally target,long seq,int due){}
    private final RootBondPolicy roots;private final UUID owner;private final Host host;private final Registry shared;
    private Pending active;private long serial=-1;
    private int ready;
    private SewaddleThreadGuard(RootBondPolicy r,Registry reg,UUID u,Host h){roots=r;shared=reg;owner=u;host=h;}
    static SewaddleThreadGuard candidateOnly(boolean on,RootBondPolicy r,Registry reg,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new SewaddleThreadGuard(null,null,null,null);
        if(r==null||reg==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F055 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F055");
        return new SewaddleThreadGuard(r,reg,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!shared.busy&&shared.thread==Thread.currentThread()&&t>=0&&t>=shared.last&&t<=Integer.MAX_VALUE-160;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life
            &&a.room==b.room&&a.guardian==b.guardian;
    }
    private static boolean same(Ally a,Ally b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room&&a.session==b.session;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=shared.server||!owner.equals(s.root.account())||s.guardian==null
            ||!s.bugGrass||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()
            ||!"cobblemon:sewaddle".equals(s.root.species()))return false;
        var d=roots.assess(null,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F055".equals(d.family())&&host.currentReservedGuardian(s,t);
    }
    private boolean ally(Scope s,Ally a,UUID id,boolean aiming){
        return a!=null&&id(id)&&id.equals(a.id)&&a.body!=null&&a.body!=s.root.pokemon()&&!a.id.equals(s.root.pokemonId())
            &&a.room==s.room&&a.session!=null&&a.pos!=null&&a.pos.valid()&&a.loaded&&a.alive&&a.maxHP>0
            &&(!aiming||a.visible&&s.eye.distance2(a.pos)<=64)
            &&(owner.equals(id)?a.body==s.root.player()&&a.session==s.root.session():a.body!=s.root.player()&&a.allyAndConsent);
    }
    private Scope read(int t){
        shared.last=t;shared.byTarget.values().removeIf(g->t>=g.expires);
        var s=host.scope(owner,t);
        if(!valid(s,t)){active=null;shared.byTarget.values().removeIf(g->g.who==this);return null;}
        shared.byTarget.values().removeIf(g->g.who==this&&!same(s,g.caster));
        return s;
    }
    Result begin(int t,long seq,UUID recipient){
        if(!open(t))return refuse();
        shared.busy=true;
        try{
            var s=read(t);if(active!=null&&t>active.due)active=null;
            if(s==null||seq<0||seq<=serial||active!=null||t<ready||!id(recipient))return r(State.REFUSED);
            var a=host.recipient(s,recipient,t);if(!ally(s,a,recipient,true))return r(State.REFUSED);
            serial=seq;active=new Pending(s,a,seq,t+4);return new Result(State.WINDUP,t+4);
        }finally{shared.busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();
        shared.busy=true;
        try{
            var s=read(t);var p=active;
            if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            active=null;if(t!=p.due||!same(s,p.caster))return r(State.REFUSED);
            var a=host.recipient(s,p.target.id,t);
            if(!ally(s,a,p.target.id,true)||!same(a,p.target)||shared.byTarget.containsKey(a.id)||shared.byTarget.size()>=4096)
                return r(State.REFUSED);
            shared.byTarget.put(a.id,new Guard(this,s,a,t+80));ready=t+160;
            return new Result(State.ARMED,t+80);
        }finally{shared.busy=false;}
    }
    Result protect(int t,UUID recipient){
        if(!open(t))return refuse();
        shared.busy=true;
        try{
            var s=read(t);if(s==null||!id(recipient))return r(State.REFUSED);
            var g=shared.byTarget.get(recipient);if(g==null||g.who!=this)return r(State.BASE);
            var a=host.recipient(s,recipient,t);
            if(!ally(s,a,recipient,false)||!same(a,g.target)){shared.byTarget.remove(recipient,g);return r(State.REFUSED);}
            var x=host.pending(s,a,t);
            if(x==null||!id(x.id)||x.action==null||x.attacker==null||x.attacker==a.body||x.attacker==s.root.player()
                ||x.target!=a.body||x.room!=a.room||x.tick!=t||x.ordinaryDamage<=0||!x.directHostile||!x.pending
                ||shared.seenHits.size()>=65536||!shared.seenHits.add(x.id))return r(State.REFUSED);
            int reduction=(int)Math.min((long)x.ordinaryDamage*22/100,(long)a.maxHP*7/100);
            if(!host.applyExactOnce(new Reduction(s,a,x,reduction)))return r(State.REFUSED);
            shared.byTarget.remove(recipient,g);
            return new Result(State.MITIGATED,reduction);
        }finally{shared.busy=false;}
    }
}
