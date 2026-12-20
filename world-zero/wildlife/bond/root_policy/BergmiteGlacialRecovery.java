package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF-only F008 glacial recovery pulse after one independently witnessed hostile native hit. */
final class BergmiteGlacialRecovery {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF, INVALID, REPLAY, STALE, NO_EFFECT, COOLDOWN, HEALED, REFUSED, UNKNOWN }
    enum Weather { CLEAR, SNOW, RAIN, THUNDER, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    /** Private fixtures only. Exact approvedNotes don't fix a heal amount, trigger frequency or weather mapping. */
    record Rules(float pulseHP,int recoveryWindow,int cooldown) {
        boolean valid(){return Float.isFinite(pulseHP)&&pulseHP>0&&pulseHP<=64&&recoveryWindow>=1&&recoveryWindow<=400
            &&cooldown>=1&&cooldown<=400;}
    }
    record Guardian(UUID owner,Object session,Object revision,Object provisionalRole) {}
    record Hit(UUID id,Object action,Object source,Object victim,Object room,Object life,int tick,
               float lostHP,boolean settled,boolean directControlledHostile) {}
    /** Independent current native reads; arbitrary snowfall or a placed ice block alone is not authorization. */
    record Climate(Object evaluator,Object world,Object room,V feet,int sampled,Weather weather,
                   boolean loaded,boolean glacialAuthorized,boolean hazardous) {}
    record Health(Object evaluator,Object actor,Object life,UUID latestDamage,int sampled,float hp,float max,boolean alive) {}
    record Frame(Read root,Guardian guardian,boolean iceAffinity,UUID bergmite,Object activeBond,Object life,Object room,
                 V feet,Hit hit) {}
    record Pulse(UUID owner,Frame frame,Health health,Climate climate,float exactHeal) {}
    interface Host {
        Frame current(UUID owner,int tick);
        boolean provisionalGuardian(Guardian guardian);
        Health readNativeHealth(Frame exact,int tick);
        Climate readNativeClimate(Frame exact,int tick);
        /** Atomically compare all current witnesses, then capped heal to this same owner/life; no effect immunity. */
        Commit healOnce(Pulse exact);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Rules rules;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> consumed=new HashSet<>();
    private long sequence=-1;
    private int lastTick=-1,ready;
    private boolean stopped,busy;

    private BergmiteGlacialRecovery(RootBondPolicy roots,Object server,UUID owner,Rules rules,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.rules=rules;this.host=host;
    }
    static BergmiteGlacialRecovery candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID owner,
                                                Rules rules,Host host,Path catalog)throws IOException{
        if(!enabled)return new BergmiteGlacialRecovery(null,null,null,null,null);
        if(roots==null||server==null||!real(owner)||rules==null||!rules.valid()||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F008 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F008");
        return new BergmiteGlacialRecovery(roots,server,owner,rules,host);
    }
    private static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())||f.guardian==null
            ||!owner.equals(f.guardian.owner)||f.guardian.session!=f.root.session()||f.guardian.revision==null
            ||f.guardian.provisionalRole==null||!host.provisionalGuardian(f.guardian)
            ||!f.iceAffinity||!real(f.bergmite)||f.activeBond==null||f.life==null||f.room==null
            ||f.feet==null||!f.feet.valid()||!"cobblemon:bergmite".equals(f.root.species()))return false;
        var h=f.hit;
        if(h==null||!real(h.id)||h.action==null||h.source==null||h.source==f.root.player()||h.source==f.root.pokemon()
            ||h.victim!=f.root.player()||h.room!=f.room||h.life!=f.life||h.tick<0||h.tick>=tick
            ||tick-h.tick>rules.recoveryWindow||!h.settled||!h.directControlledHostile
            ||!Float.isFinite(h.lostHP)||h.lostHP<=0)return false;
        var d=roots.assess(null,tick,f.bergmite,f.root,f.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F008".equals(d.family());
    }
    private static boolean same(Frame a,Frame b){
        return a.root.same(b.root)&&a.guardian.revision==b.guardian.revision&&a.guardian.provisionalRole==b.guardian.provisionalRole
            &&a.bergmite.equals(b.bergmite)&&a.activeBond==b.activeBond&&a.life==b.life&&a.room==b.room&&a.feet.equals(b.feet)
            &&a.hit.equals(b.hit)&&a.hit.action==b.hit.action&&a.hit.source==b.hit.source&&a.hit.victim==b.hit.victim;
    }
    private static boolean validHealth(Health h,Frame f,int tick) {
        return h!=null&&h.evaluator!=null&&h.evaluator!=f.hit.action&&h.actor==f.root.player()
            &&h.life==f.life&&f.hit.id.equals(h.latestDamage)&&h.sampled==tick&&h.alive&&Float.isFinite(h.hp)
            &&Float.isFinite(h.max)&&h.hp>0.0f&&h.max>=h.hp;
    }
    private static boolean validClimate(Climate c,Frame f,int tick) {
        return c!=null&&c.evaluator!=null&&c.evaluator!=f.hit.action&&c.world==f.root.world()&&c.room==f.room
            &&f.feet.equals(c.feet)&&c.sampled==tick&&c.weather!=null&&c.weather!=Weather.UNKNOWN&&c.loaded;
    }
    private static boolean sameHealth(Health a,Health b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.life==b.life&&a.actor==b.actor;
    }
    private static boolean sameClimate(Climate a,Climate b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.world==b.world&&a.room==b.room;
    }
    State pulse(long event,int tick){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return State.OFF;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-rules.cooldown)return State.INVALID;
        if(event<0||event<=sequence)return State.REPLAY;
        sequence=event;lastTick=tick;busy=true;
        try{
            var a=host.current(owner,tick);
            if(!valid(a,tick))return State.INVALID;
            if(consumed.contains(a.hit.id))return State.REPLAY;
            if(consumed.size()>=65536){stopped=true;return State.OFF;}
            consumed.add(a.hit.id); // never change eligibility later for the same old damage event
            var hp=host.readNativeHealth(a,tick);var cold=host.readNativeClimate(a,tick);
            var b=host.current(owner,tick);
            if(!valid(b,tick)||!same(a,b))return State.STALE;
            var current=host.readNativeHealth(b,tick);var climate=host.readNativeClimate(b,tick);
            if(stopped)return State.OFF;
            if(!validHealth(hp,a,tick)||!validHealth(current,b,tick)||!sameHealth(hp,current)
                ||!validClimate(cold,a,tick)||!validClimate(climate,b,tick)||!sameClimate(cold,climate)
                ||current.evaluator==climate.evaluator)return State.STALE;
            if(!climate.glacialAuthorized||climate.hazardous||current.hp==current.max)return State.NO_EFFECT;
            if(tick<ready)return State.COOLDOWN;
            float heal=Math.min(rules.pulseHP,Math.min(b.hit.lostHP,current.max-current.hp));
            if(heal<=0||current.hp+heal==current.hp||(double)current.hp+heal>current.max)return State.NO_EFFECT;
            try {
                var out=host.healOnce(new Pulse(owner,b,current,climate,heal));
                if(out==Commit.APPLIED){ready=tick+rules.cooldown;return State.HEALED;}
                if(out==Commit.REFUSED)return State.REFUSED;
            }catch(RuntimeException ambiguous){/* A possibly committed heal is never repeated. */}
            stopped=true;
            return State.UNKNOWN;
        }catch(RuntimeException unavailable){return State.STALE;}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker)stopped=true;}
}
