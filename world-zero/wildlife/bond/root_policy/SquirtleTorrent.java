package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F026 Torrent. Single exact settled hostile-damage trigger, no Fury from falling or stale low HP. */
final class SquirtleTorrent {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int ICD=240,LIFE=80;
    enum Phase { DAMAGE_TAKEN, WATER_JET }
    enum State { OFF, INVALID, REPLAY, STALE, BASE, COOLDOWN, ARMED, APPLIED, MISS, UNKNOWN }
    enum Commit { APPLIED_ON_HIT, MISS, REFUSED }
    record Guardian(UUID owner,Object session,Object revision,Object role) {}
    record Caster(Read root,Guardian guardian,boolean water,UUID squirtle,Object bond,Object life,Object room,V eye) {}
    record Incoming(UUID id,Object action,Object source,Object victim,Object room,int tick,boolean settled,
                    boolean hostileDirectOrdinary,int max,int before,int after,int exactShellBraceBlocked,
                    Object shellBraceProvenance) {}
    record Jet(UUID id,Object action,Object attacker,Object target,UUID targetId,Object room,V impact,int tick,
               boolean pendingExactWaterJet,boolean controlledHostile,boolean loaded,boolean visible,boolean firstTarget) {}
    record Frame(Caster caster,Incoming incoming,Jet jet) {}
    record Receipt(Object observer,Object action,Object subject,Object room,int tick,boolean independentlyVerified) {}
    record Plan(UUID owner,Frame exact,Jet jet,UUID trigger) {}
    interface Host {
        Frame current(UUID owner,int tick,Phase phase);
        boolean reservedGuardian(Guardian g);
        /** Resolve real finalized damage/brace accounting or authorized native first-target trace independently. */
        Receipt corroborate(Frame f,int tick,Phase phase);
        /** Reports APPLIED only if actual Water Jet hits and one tier was atomically consumed/settled, not a duplicate hit. */
        Commit spendOnSuccessfulJetOnce(Plan p);
    }
    private record Charge(Caster scope,UUID trigger,int expires) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> events=new HashSet<>();
    private Charge charged;
    private int lastTick=-1,ready;
    private long sequence=-1;
    private boolean stopped,busy;

    private SquirtleTorrent(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static SquirtleTorrent candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                       Path catalog)throws IOException {
        if(!on)return new SquirtleTorrent(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("private F026 scope required");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F026");
        return new SquirtleTorrent(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Caster x,int tick){
        if(x==null||x.root==null||x.root.server()!=server||!owner.equals(x.root.account())||x.guardian==null
            ||!owner.equals(x.guardian.owner)||x.guardian.session!=x.root.session()||x.guardian.revision==null
            ||x.guardian.role==null||!host.reservedGuardian(x.guardian)||!x.water||!id(x.squirtle)||x.bond==null
            ||x.life==null||x.room==null||x.eye==null||!x.eye.valid()||!"cobblemon:squirtle".equals(x.root.species()))return false;
        var d=roots.assess(null,tick,x.squirtle,x.root,x.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F026".equals(d.family());
    }
    private static boolean scope(Caster a,Caster b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.squirtle.equals(b.squirtle)
            &&a.guardian.revision==b.guardian.revision&&a.guardian.role==b.guardian.role&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean exact(Caster a,Caster b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye);}
    private static boolean take(Frame f,int tick){
        var h=f.incoming;var x=f.caster;
        return h!=null&&f.jet==null&&id(h.id)&&h.action!=null&&h.source!=null&&h.source!=x.root.player()
            &&h.source!=x.root.pokemon()&&h.victim==x.root.player()&&h.room==x.room&&h.tick==tick&&h.settled
            &&h.hostileDirectOrdinary&&h.max>0&&h.before>0&&h.before<=h.max&&h.after>0&&h.after<=h.before
            &&h.exactShellBraceBlocked>=0&&(h.exactShellBraceBlocked==0?h.shellBraceProvenance==null:h.shellBraceProvenance!=null);
    }
    private boolean fire(Frame f,int tick){
        var j=f.jet;var x=f.caster;
        return j!=null&&f.incoming==null&&id(j.id)&&j.action!=null&&j.attacker==x.root.player()&&j.target!=null
            &&j.target!=j.attacker&&j.target!=x.root.pokemon()&&id(j.targetId)&&!owner.equals(j.targetId)
            &&!x.squirtle.equals(j.targetId)&&j.room==x.room&&j.impact!=null&&j.impact.valid()&&x.eye.distance2(j.impact)<=100
            &&j.tick==tick&&j.pendingExactWaterJet&&j.controlledHostile&&j.loaded&&j.visible&&j.firstTarget;
    }
    private static boolean exactHit(Frame a,Frame b,boolean taking){
        if(taking){
            var x=a.incoming;var y=b.incoming;
            return x.equals(y)&&x.action==y.action&&x.source==y.source&&x.victim==y.victim&&x.room==y.room
                &&x.shellBraceProvenance==y.shellBraceProvenance;
        }
        var x=a.jet;var y=b.jet;
        return x.equals(y)&&x.action==y.action&&x.attacker==y.attacker&&x.target==y.target&&x.room==y.room;
    }
    private static boolean verified(Receipt r,Frame f,int tick,boolean taking){
        Object action=taking?f.incoming.action:f.jet.action;
        Object subject=taking?f.incoming.victim:f.jet.target;
        return r!=null&&r.observer!=null&&r.observer!=action&&r.action==action&&r.subject==subject
            &&r.room==f.caster.room&&r.tick==tick&&r.independentlyVerified;
    }
    private static boolean sameReceipt(Receipt a,Receipt b){
        return a.equals(b)&&a.observer==b.observer&&a.action==b.action&&a.subject==b.subject&&a.room==b.room;
    }
    private static boolean trigger(Incoming h){
        return (long)h.exactShellBraceBlocked*100>=5L*h.max
            ||((long)h.before*100>35L*h.max&&(long)h.after*100<=35L*h.max);
    }
    State handle(long id,int tick,Phase phase){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return State.OFF;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-ICD||phase==null)return State.INVALID;
        if(id<0||id<=sequence)return State.REPLAY;
        sequence=id;lastTick=tick;
        if(charged!=null&&tick>=charged.expires)charged=null;
        boolean taking=phase==Phase.DAMAGE_TAKEN;
        busy=true;
        try{
            var a=host.current(owner,tick,phase);
            if(a==null||!valid(a.caster,tick)){charged=null;return State.INVALID;}
            if(charged!=null&&!scope(charged.scope,a.caster))charged=null;
            if(taking?!take(a,tick):!fire(a,tick))return State.INVALID;
            var event=taking?a.incoming.id:a.jet.id;
            if(events.contains(event))return State.REPLAY;
            if(events.size()>=65536){stopped=true;charged=null;return State.OFF;}
            events.add(event);
            if(taking&&(!trigger(a.incoming)||tick<ready))return trigger(a.incoming)?State.COOLDOWN:State.BASE;
            if(!taking&&charged==null)return State.BASE;
            var first=host.corroborate(a,tick,phase);
            var b=host.current(owner,tick,phase);
            if(b==null||!valid(b.caster,tick)||!exact(a.caster,b.caster)){charged=null;return State.STALE;}
            if((taking?!take(b,tick):!fire(b,tick))||!exactHit(a,b,taking))return State.STALE;
            var second=host.corroborate(b,tick,phase);
            if(stopped)return State.OFF;
            if(!verified(first,a,tick,taking)||!verified(second,b,tick,taking)||!sameReceipt(first,second))
                return State.STALE;
            if(taking){charged=new Charge(b.caster,b.incoming.id,tick+LIFE);ready=tick+ICD;return State.ARMED;}
            try{
                var c=host.spendOnSuccessfulJetOnce(new Plan(owner,b,b.jet,charged.trigger));
                if(c==Commit.APPLIED_ON_HIT){charged=null;return State.APPLIED;}
                if(c==Commit.MISS||c==Commit.REFUSED)return State.MISS;
            }catch(RuntimeException ambiguous){/* no duplicate native proc after an uncertain write */}
            charged=null;stopped=true;
            return State.UNKNOWN;
        }catch(RuntimeException unavailable){charged=null;return State.STALE;}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){charged=null;stopped=true;}}
}
