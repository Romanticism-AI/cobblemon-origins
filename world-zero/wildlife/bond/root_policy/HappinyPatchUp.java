package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF Moltres F074 genuine effective triage/Prepared Pouch, not item production or a native callback. */
final class HappinyPatchUp {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int PAIR=160,RESERVE_CD=280,CAST=7,HEAL_CD=100;
    enum Phase { OBSERVE_HEAL, AIM, FINISH }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, LOGGED, RESERVED, WINDUP, EMPTY, HEALED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Priest(Read root,PlayerClass role,boolean normal,UUID happiny,Object bond,Object life,Object room,Object party,
                  Object profile,V eye,boolean alive,boolean partyKnown) {}
    record Ally(UUID account,Object actor,Object session,Object life,Object room,Object party,Object consent,V contact,
                boolean authenticated,boolean alive,boolean willing,boolean loaded,boolean visible) {}
    record Healed(UUID cast,Object evaluator,Object healer,Object recipient,Object recipientLife,int tick,int before,int after,int max,
                  boolean manualDirect,boolean acceptedNative) {}
    record Health(Object evaluator,Object healer,Object recipient,Object life,int tick,int hp,int max,int hPower) {}
    record Frame(Priest priest,Ally target,Healed observed) {}
    record Plan(UUID owner,long cast,Frame exact,Health before,int amount,boolean reserve) {}
    record Result(State state,boolean reserve,int amount) {}
    interface Host {
        Frame current(UUID owner,int tick,Phase phase);
        Health health(Frame exact,int tick);
        /** Atomic exact target heal (no synthetic event to charge pouch). Reports APPLIED only for real HP restored. */
        Commit healPatchOnce(Plan exact);
    }
    private record Pending(Frame start,long cast,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> receipts=new HashSet<>();
    private Pending pending;
    private Priest active;
    private int lastTick=-1,lastReal=-1,nextReserve,ready;
    private long serial=-1;
    private boolean reserve,busy,stopped;

    private HappinyPatchUp(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static HappinyPatchUp candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                       Path catalog)throws IOException{
        if(!on)return new HappinyPatchUp(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F074 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F074");
        return new HappinyPatchUp(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static boolean self(Frame f){return f.target.actor==f.priest.root.player();}
    private boolean valid(Frame f,int tick,Phase phase){
        if(f==null||f.priest==null||f.priest.root==null||f.priest.root.server()!=server||!owner.equals(f.priest.root.account()))
            return false;
        var p=f.priest;var a=f.target;
        if(p.role!=PlayerClass.PRIEST||!p.normal||!id(p.happiny)||p.bond==null||p.life==null||p.room==null
            ||p.profile==null||p.eye==null||!p.eye.valid()||!p.alive||!p.partyKnown||!"cobblemon:happiny".equals(p.root.species())
            ||a==null||!id(a.account)||a.actor==null||a.actor==p.root.pokemon()||a.account.equals(p.happiny)||a.session==null||a.life==null
            ||a.room!=p.room||!a.authenticated||!a.alive||!a.loaded||!a.visible||a.contact==null||!a.contact.valid()
            ||(phase!=Phase.OBSERVE_HEAL&&p.eye.distance2(a.contact)>144))return false;
        if(self(f)){
            if(!owner.equals(a.account)||a.session!=p.root.session()||a.life!=p.life||a.party!=p.party)return false;
        }else if(owner.equals(a.account)||p.party==null||p.party!=a.party||a.consent==null||!a.willing)return false;
        var d=roots.assess(p.role,tick,p.happiny,p.root,p.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F074".equals(d.family());
    }
    private static boolean scope(Priest a,Priest b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.happiny.equals(b.happiny)&&a.bond==b.bond
            &&a.life==b.life&&a.profile==b.profile&&a.room==b.room&&a.party==b.party;
    }
    private static boolean sameAlly(Ally a,Ally b){
        return a.account.equals(b.account)&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.room==b.room
            &&a.party==b.party&&a.consent==b.consent;
    }
    private static boolean exact(Frame a,Frame b){
        return a.priest.root.same(b.priest.root)&&scope(a.priest,b.priest)&&sameAlly(a.target,b.target)
            &&a.priest.eye.equals(b.priest.eye)&&a.target.contact.equals(b.target.contact);
    }
    private static boolean real(Healed h,Frame f,int tick){
        return h!=null&&id(h.cast)&&h.evaluator!=null&&h.healer==f.priest.root.player()&&h.recipient==f.target.actor
            &&h.recipientLife==f.target.life&&h.tick==tick&&h.before>0&&h.after>h.before&&h.after<=h.max&&h.manualDirect&&h.acceptedNative;
    }
    private static boolean sameHeal(Healed a,Healed b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.healer==b.healer&&a.recipient==b.recipient&&a.recipientLife==b.recipientLife;
    }
    private static boolean health(Health h,Frame f,int tick){
        return h!=null&&h.evaluator!=null&&h.healer==f.priest.root.player()&&h.recipient==f.target.actor&&h.life==f.target.life
            &&h.tick==tick&&h.hp>0&&h.max>=h.hp&&h.hPower>0;
    }
    private static boolean sameHealth(Health a,Health b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.healer==b.healer&&a.recipient==b.recipient&&a.life==b.life;
    }
    private void clear(){active=null;pending=null;reserve=false;lastReal=-1;}
    private Result out(State state){return new Result(state,reserve,0);}
    Result update(long event,int tick,Phase phase){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,false,0);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-RESERVE_CD||phase==null)return out(State.INVALID);
        if(event<0||event<=serial)return out(State.REPLAY);
        serial=event;lastTick=tick;
        if(pending!=null&&tick>pending.due)pending=null;
        var saved=pending;
        if(phase==Phase.AIM&&(pending!=null||tick<ready))return out(State.NOT_READY);
        if(phase==Phase.FINISH&&(saved==null||saved.due!=tick))return out(State.NOT_READY);
        if(phase==Phase.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,phase);
            if(a==null||!valid(a,tick,phase))return out(State.STALE);
            if(active!=null&&!scope(active,a.priest))clear();
            active=a.priest;
            if(phase==Phase.FINISH&&(!scope(saved.start.priest,a.priest)||!sameAlly(saved.start.target,a.target)))return out(State.STALE);
            var first=phase==Phase.FINISH?host.health(a,tick):null;
            var b=host.current(owner,tick,phase);
            if(!valid(b,tick,phase)||!exact(a,b)){clear();return out(State.STALE);}
            if(stopped)return out(State.OFF);
            if(phase==Phase.OBSERVE_HEAL){
                if(!real(a.observed,a,tick)||!real(b.observed,b,tick)||!sameHeal(a.observed,b.observed))return out(State.INVALID);
                if(receipts.contains(b.observed.cast))return out(State.REPLAY);
                if(receipts.size()>=65536){clear();stopped=true;return out(State.OFF);}
                receipts.add(b.observed.cast);
                if(!reserve&&tick>=nextReserve&&lastReal>=0&&tick-lastReal<PAIR){
                    reserve=true;lastReal=-1;nextReserve=tick+RESERVE_CD;return out(State.RESERVED);
                }
                lastReal=tick;return out(State.LOGGED);
            }
            if(phase==Phase.AIM){pending=new Pending(b,event,tick+CAST);return out(State.WINDUP);}
            var hp=host.health(b,tick);
            if(stopped)return out(State.OFF);
            if(!health(first,a,tick)||!health(hp,b,tick)||!sameHealth(first,hp))return out(State.STALE);
            boolean spend=reserve&&!self(b)&&(long)hp.hp*100<40L*hp.max;
            int amount=(int)Math.min((long)hp.hPower*(spend?115:100)/100L,hp.max-hp.hp);
            if(amount==0)return out(State.EMPTY);
            try{
                var c=host.healPatchOnce(new Plan(owner,saved.cast,b,hp,amount,spend));
                if(c==Commit.REFUSED)return out(State.STALE);
                if(c==Commit.APPLIED){
                    ready=tick+HEAL_CD;if(spend)reserve=false;
                    return new Result(State.HEALED,reserve,amount);
                }
            }catch(RuntimeException ambiguous){/* did the heal land? Never repeat a possibly committed payment. */}
            clear();stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
