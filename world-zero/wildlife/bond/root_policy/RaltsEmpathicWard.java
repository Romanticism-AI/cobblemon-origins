package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F018 Empathic Link and Synchronize Ward; private one-recipient policy, not native damage routing. */
final class RaltsEmpathicWard {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int LINK_LIFE=160,LINK_CD=240,CAST=6,WARD_LIFE=80,WARD_CD=280;
    enum Affinity { PSYCHIC, FAIRY, OTHER }
    enum Step { LINK, WARD_AIM, WARD_FINISH, CHECK_LINK }
    enum State { OFF, INVALID, REPLAY, STALE, UNLINKED, LINKED, COOLDOWN, WINDUP, KEPT, SHIELDED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Priest(Read root,PlayerClass role,Affinity affinity,UUID ralts,Object bond,Object life,Object profile,Object room,
                  boolean partyKnown,Object party,V eye,boolean alive) {}
    record Recipient(UUID account,Object actor,Object session,Object life,Object room,Object party,
                     Object consentRevision,V contact,boolean alive,boolean authenticated,boolean optIn) {}
    record Ray(Object revision,Object world,Object room,Object from,Object to,int tick,V eye,V contact,
               boolean loaded,boolean clear) {}
    /** Independent native sampling of H magnitudes and existing shield of this layer only. */
    record WardRead(Object evaluator,Object caster,Object target,Object targetLife,int tick,int hPower,int maxHP,
                    UUID currentWard,int remaining) {}
    record Frame(Priest caster,Recipient target) {}
    record Plan(UUID owner,UUID recipient,Frame frame,WardRead before,int amount,int expires,boolean linked,boolean solo) {}
    record Result(State state,UUID recipient,int until,int amount) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Ray observeRay(Frame exact,int tick);
        WardRead readPowerAndExistingWard(Frame exact,int tick);
        /** Atomic compare of exact consent/health/cap/native layer; replace only if strictly stronger. */
        Commit replaceWardOnce(Plan exact);
    }
    private record Link(Frame own,int until) {}
    private record Pending(Frame aim,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Link link;
    private Pending pending;
    private long sequence=-1;
    private int lastTick=-1,linkReady,wardReady;
    private boolean busy,stopped;

    private RaltsEmpathicWard(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static RaltsEmpathicWard candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                         Path catalog)throws IOException {
        if(!on)return new RaltsEmpathicWard(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F018 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F018");
        return new RaltsEmpathicWard(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static boolean self(Frame a){return a.caster.root.player()==a.target.actor;}
    private boolean valid(Frame a,int tick){
        if(a==null||a.caster==null||a.caster.root==null||a.caster.root.server()!=server||!owner.equals(a.caster.root.account()))
            return false;
        var p=a.caster;var r=a.target;
        if(p.role!=PlayerClass.PRIEST||(p.affinity!=Affinity.PSYCHIC&&p.affinity!=Affinity.FAIRY)
            ||!id(p.ralts)||p.bond==null||p.life==null||p.profile==null||p.room==null||!p.partyKnown||!p.alive
            ||p.eye==null||!p.eye.valid()||!"cobblemon:ralts".equals(p.root.species())||r==null||!id(r.account)
            ||r.actor==null||r.session==null||r.life==null||r.room!=p.room||!r.alive||!r.authenticated
            ||r.contact==null||!r.contact.valid()||p.eye.distance2(r.contact)>100)return false;
        if(self(a)){
            if(!owner.equals(r.account)||r.session!=p.root.session()||r.life!=p.life||p.party!=null||r.party!=null)return false;
        }else if(owner.equals(r.account)||p.party==null||r.party!=p.party||r.consentRevision==null||!r.optIn
            ||r.actor==p.root.pokemon()||r.account.equals(p.ralts))return false;
        var d=roots.assess(p.role,tick,p.ralts,p.root,p.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F018".equals(d.family());
    }
    private static boolean scope(Frame a,Frame b){
        var r=a.target;var s=b.target;
        return casterScope(a.caster,b.caster)&&r.account.equals(s.account)&&r.actor==s.actor
            &&r.session==s.session&&r.life==s.life&&r.room==s.room&&r.party==s.party&&r.consentRevision==s.consentRevision;
    }
    private static boolean casterScope(Priest x,Priest y){
        return x.root.world()==y.root.world()&&x.root.player()==y.root.player()&&x.root.session()==y.root.session()
            &&x.root.party()==y.root.party()&&x.root.pokemon()==y.root.pokemon()
            &&x.ralts.equals(y.ralts)&&x.role==y.role&&x.affinity==y.affinity&&x.bond==y.bond&&x.life==y.life
            &&x.profile==y.profile&&x.room==y.room&&x.party==y.party;
    }
    private static boolean same(Frame a,Frame b){
        return a.caster.root.same(b.caster.root)&&scope(a,b)&&a.caster.eye.equals(b.caster.eye)&&a.target.contact.equals(b.target.contact);
    }
    private static boolean ray(Ray r,Frame f,int tick){
        return r!=null&&r.revision!=null&&r.world==f.caster.root.world()&&r.room==f.caster.room&&r.from==f.caster.root.player()
            &&r.to==f.target.actor&&r.tick==tick&&f.caster.eye.equals(r.eye)&&f.target.contact.equals(r.contact)&&r.loaded&&r.clear;
    }
    private static boolean sameRay(Ray a,Ray b){
        return a.equals(b)&&a.revision==b.revision&&a.world==b.world&&a.room==b.room&&a.from==b.from&&a.to==b.to;
    }
    private static boolean ward(WardRead w,Frame f,int tick){
        return w!=null&&w.evaluator!=null&&w.caster==f.caster.root.player()&&w.target==f.target.actor&&w.targetLife==f.target.life
            &&w.tick==tick&&w.hPower>0&&w.maxHP>0&&w.remaining>=0
            &&(w.remaining==0?w.currentWard==null:id(w.currentWard));
    }
    private static boolean sameWard(WardRead a,WardRead b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.caster==b.caster&&a.target==b.target&&a.targetLife==b.targetLife;
    }
    private static Result no(State s){return new Result(s,null,-1,0);}
    private void clear(){link=null;pending=null;}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-WARD_CD||step==null)return no(State.INVALID);
        if(id<0||id<=sequence)return no(State.REPLAY);
        sequence=id;lastTick=tick;
        if(link!=null&&tick>=link.until)link=null;
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.CHECK_LINK&&link==null)return no(State.UNLINKED);
        if(step==Step.WARD_FINISH&&(pending==null||tick!=pending.due))return no(State.INVALID);
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(!valid(a,tick)){clear();return no(State.STALE);}
            var first=host.observeRay(a,tick);
            var initial=step==Step.WARD_FINISH?host.readPowerAndExistingWard(a,tick):null;
            var b=host.current(owner,tick,step);
            if(!valid(b,tick)||!same(a,b)){clear();return no(State.STALE);}
            var second=host.observeRay(b,tick);
            if(stopped)return no(State.OFF);
            if(!ray(first,a,tick)||!ray(second,b,tick)||!sameRay(first,second)){clear();return no(State.STALE);}
            if(link!=null&&(!casterScope(link.own.caster,b.caster)
                ||((step==Step.CHECK_LINK||link.own.target.account.equals(b.target.account))&&!scope(link.own,b))))link=null;
            return switch(step){
                case CHECK_LINK->link==null?no(State.UNLINKED):new Result(State.LINKED,b.target.account,link.until,0);
                case LINK->{
                    if(tick<linkReady)yield no(State.COOLDOWN);
                    link=new Link(b,tick+LINK_LIFE);linkReady=tick+LINK_CD;
                    yield new Result(State.LINKED,b.target.account,link.until,0);
                }
                case WARD_AIM->{
                    if(pending!=null||tick<wardReady)yield no(State.COOLDOWN);
                    pending=new Pending(b,tick+CAST);
                    yield new Result(State.WINDUP,b.target.account,pending.due,0);
                }
                case WARD_FINISH->finish(b,initial,second,tick);
            };
        }catch(RuntimeException unavailable){clear();return no(State.STALE);}
        finally{busy=false;}
    }
    private Result finish(Frame b,WardRead initial,Ray collider,int tick){
        var expected=pending;pending=null;
        if(expected==null||!scope(expected.aim,b))return no(State.STALE);
        var current=host.readPowerAndExistingWard(b,tick);
        if(stopped)return no(State.OFF);
        if(!ward(initial,b,tick)||!ward(current,b,tick)||!sameWard(initial,current)||current.evaluator==collider.revision)
            return no(State.STALE);
        boolean solo=self(b),linked=link!=null&&scope(link.own,b);
        // 65% of 0.70H base for solo; exact floor in host's integer HP subunits.
        int scale=solo?455:linked?800:700;
        int permitted=(int)Math.min((long)current.hPower*scale/1000L,(long)current.maxHP*6/100L);
        if(permitted<=current.remaining){wardReady=tick+WARD_CD;return no(State.KEPT);}
        var p=new Plan(owner,b.target.account,b,current,permitted,tick+WARD_LIFE,linked,solo);
        try {
            var c=host.replaceWardOnce(p);
            if(c==Commit.REFUSED)return no(State.STALE);
            if(c==Commit.APPLIED){wardReady=tick+WARD_CD;return new Result(State.SHIELDED,p.recipient,p.expires,p.amount);}
        }catch(RuntimeException ambiguous){/* Never retry possible non-idempotent host work. */}
        clear();stopped=true;
        return no(State.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
