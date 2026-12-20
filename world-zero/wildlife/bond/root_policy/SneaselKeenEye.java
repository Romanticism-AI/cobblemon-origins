package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F022 Sneasel Keen Eye. Isolation/settled Shadow Out alternative only; no stealth or threat change. */
final class SneaselKeenEye {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int COOLDOWN=180,AFTER_EXIT=50;
    enum Affinity { DARK, ICE, OTHER }
    enum Mode { ISOLATED, SHADOW_OUT }
    enum Status { OFF, INVALID, REPLAY, STALE, BASE, COOLDOWN, QUALIFIED, REFUSED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    enum Kind { HOSTILE_ELIGIBLE, HOSTILE_INELIGIBLE, PLAYER, ALLY, OTHER }
    record Strike(UUID id,Object action,Object caster,Object target,UUID targetId,Object room,int tick,
                  boolean pendingDirectClaw,boolean isFirstClawImpact,boolean visibleContact) {}
    record Rival(UUID id,Object actor,Object room,V at,Kind kind,boolean living) {}
    record Population(Object evaluator,Object room,Object target,V center,int tick,
                      boolean boundedAndLoadedComplete,boolean anotherIsolatedCandidate,List<Rival> rivals) {}
    record Escape(UUID id,Object evaluator,Object session,Object life,Object owner,Object bond,Object room,int tick,
                  boolean exactSuccessfulShadowOut,boolean legalSweptRoute) {}
    record Frame(Read root,PlayerClass role,Affinity affinity,UUID sneasel,Object bond,Object life,Object profile,
                 Object room,Strike strike,Rival selected) {}
    record Plan(UUID owner,Frame frame,Mode mode,Escape escape) {}
    record Result(Status state,Mode mode) {}
    interface Host {
        Frame current(UUID owner,int tick);
        Population exactIsolationSurvey(Frame exact,int tick);
        Escape mostRecentSettledShadowOut(Frame exact,int tick);
        /** Atomic tier claim for exact pending attack, with global effect dedupe. No additional hit or stealth. */
        Commit settleOnce(Plan exact);
    }
    private record Survey(Object evaluator,boolean anotherIsolatedCandidate,TreeMap<UUID,Rival> nearby) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> terminal=new HashSet<>(),usedExits=new HashSet<>();
    private long sequence=-1;
    private int lastTick=-1,ready;
    private boolean busy,stopped;

    private SneaselKeenEye(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static SneaselKeenEye candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                      Path catalog)throws IOException {
        if(!on)return new SneaselKeenEye(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F022 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F022");
        return new SneaselKeenEye(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())||f.role!=PlayerClass.ROGUE
            ||(f.affinity!=Affinity.ICE&&f.affinity!=Affinity.DARK)||!id(f.sneasel)||f.bond==null||f.life==null
            ||f.profile==null||f.room==null||!"cobblemon:sneasel".equals(f.root.species()))return false;
        var h=f.strike;var t=f.selected;
        if(h==null||!id(h.id)||h.action==null||h.caster!=f.root.player()||h.target==null||!id(h.targetId)
            ||h.target==h.caster||h.target==f.root.pokemon()||owner.equals(h.targetId)||f.sneasel.equals(h.targetId)
            ||h.room!=f.room||h.tick!=tick||!h.pendingDirectClaw||!h.isFirstClawImpact||!h.visibleContact
            ||t==null||t.actor!=h.target||!h.targetId.equals(t.id)||t.room!=h.room||t.at==null||!t.at.valid()
            ||t.kind!=Kind.HOSTILE_ELIGIBLE||!t.living)return false;
        var d=roots.assess(f.role,tick,f.sneasel,f.root,f.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F022".equals(d.family());
    }
    private static boolean sameRival(Rival a,Rival b){return a.equals(b)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean same(Frame a,Frame b){
        return a.root.same(b.root)&&a.role==b.role&&a.affinity==b.affinity&&a.sneasel.equals(b.sneasel)
            &&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room
            &&a.strike.equals(b.strike)&&a.strike.action==b.strike.action&&a.strike.target==b.strike.target
            &&sameRival(a.selected,b.selected);
    }
    private static Survey survey(Population p,Frame f,int tick){
        if(p==null||p.evaluator==null||p.evaluator==f.strike.action||p.room!=f.room||p.target!=f.selected.actor
            ||!f.selected.at.equals(p.center)||p.tick!=tick||!p.boundedAndLoadedComplete||p.rivals==null)return null;
        var all=new TreeMap<UUID,Rival>();var actors=new IdentityHashMap<Object,UUID>();
        for(var r:List.copyOf(p.rivals)){
            if(!id(r.id)||r.actor==null||r.at==null||!r.at.valid()||r.kind==null)return null;
            if(r.room!=f.room||p.center.distance2(r.at)>9)continue;
            var previous=all.putIfAbsent(r.id,r);var priorActor=actors.putIfAbsent(r.actor,r.id);
            if((previous!=null&&!sameRival(previous,r))||(priorActor!=null&&!priorActor.equals(r.id)))return null;
            if(r.id.equals(f.selected.id)&&!sameRival(r,f.selected))return null;
        }
        // A complete census must independently contain the selected exact creature.
        if(!all.containsKey(f.selected.id))return null;
        all.values().removeIf(r->r.id.equals(f.selected.id)||r.kind!=Kind.HOSTILE_ELIGIBLE||!r.living
            ||r.actor==f.root.player()||r.actor==f.root.pokemon());
        return new Survey(p.evaluator,p.anotherIsolatedCandidate,all);
    }
    private static boolean sameSurvey(Survey a,Survey b){
        if(a==null||b==null||a.evaluator!=b.evaluator||a.anotherIsolatedCandidate!=b.anotherIsolatedCandidate||!a.nearby.keySet().equals(b.nearby.keySet()))return false;
        for(var e:a.nearby.entrySet())if(!sameRival(e.getValue(),b.nearby.get(e.getKey())))return false;
        return true;
    }
    private static boolean sameEscape(Escape a,Escape b){
        return a==null||b==null?a==b:a.equals(b)&&a.evaluator==b.evaluator&&a.session==b.session&&a.life==b.life
            &&a.owner==b.owner&&a.bond==b.bond&&a.room==b.room;
    }
    private boolean exit(Escape e,Frame f,int tick){
        return e!=null&&id(e.id)&&!usedExits.contains(e.id)&&e.evaluator!=null&&e.evaluator!=f.strike.action
            &&e.session==f.root.session()&&e.life==f.life&&e.owner==f.root.player()&&e.bond==f.bond
            &&e.room==f.room&&e.tick>=0&&e.tick<=tick&&tick-e.tick<AFTER_EXIT&&e.exactSuccessfulShadowOut&&e.legalSweptRoute;
    }
    private static Result no(Status s){return new Result(s,null);}
    Result claw(long id,int tick){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN)return no(Status.INVALID);
        if(id<0||id<=sequence)return no(Status.REPLAY);
        sequence=id;lastTick=tick;busy=true;
        try{
            var a=host.current(owner,tick);
            if(!valid(a,tick))return no(Status.INVALID);
            if(terminal.contains(a.strike.id))return no(Status.REPLAY);
            if(terminal.size()>=65536){stopped=true;return no(Status.OFF);}
            terminal.add(a.strike.id);
            if(tick<ready)return no(Status.COOLDOWN);
            var first=survey(host.exactIsolationSurvey(a,tick),a,tick);
            if(first==null)return no(Status.STALE);
            var ea=first.nearby.isEmpty()?null:host.mostRecentSettledShadowOut(a,tick);
            var b=host.current(owner,tick);
            if(!valid(b,tick)||!same(a,b))return no(Status.STALE);
            var second=survey(host.exactIsolationSurvey(b,tick),b,tick);
            if(!sameSurvey(first,second))return no(Status.STALE);
            var eb=second.nearby.isEmpty()?null:host.mostRecentSettledShadowOut(b,tick);
            if(stopped)return no(Status.OFF);
            if(!sameEscape(ea,eb))return no(Status.STALE);
            var mode=second.nearby.isEmpty()?Mode.ISOLATED:
                !second.anotherIsolatedCandidate&&exit(eb,b,tick)&&eb.evaluator!=second.evaluator?Mode.SHADOW_OUT:null;
            if(mode==null)return no(Status.BASE);
            try{
                var settle=host.settleOnce(new Plan(owner,b,mode,mode==Mode.SHADOW_OUT?eb:null));
                if(settle==Commit.REFUSED)return no(Status.REFUSED);
                if(settle==Commit.APPLIED){
                    if(mode==Mode.SHADOW_OUT)usedExits.add(eb.id);
                    ready=tick+COOLDOWN;return new Result(Status.QUALIFIED,mode);
                }
            }catch(RuntimeException unknown){/* No retry of an uncertain attack mutation. */}
            stopped=true;
            return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){return no(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker)stopped=true;}
}
