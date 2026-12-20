package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF Moltres F070 timed dose and Venom Turn. No native poison/status callbacks or proc generation. */
final class EkansCoilvenom {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int BEAT=20,PULSES=4,MATURE=20;
    enum Skill { NEEDLE(4,80,3), TURN(5,200,5);
        final int cast,cd;final double range;
        Skill(int a,int b,double c){cast=a;cd=b;range=c;}
    }
    enum Step { AIM, FINISH, TICK_DOSE }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, HIT, MISS, PULSE, MATURED, UNKNOWN }
    enum Commit { HIT, MISS, REFUSED }
    record Rogue(Read root,PlayerClass role,boolean poison,UUID ekans,Object bond,Object profile,Object life,Object room,V eye) {}
    record Target(UUID id,Object actor,Object room,V at,boolean alive,boolean controlledHostile,
                  boolean doseAdmitted,boolean visible,boolean loaded) {}
    record Frame(Rogue rogue,Target target,Object eventAuthority,int basePower) {}
    /** Immutable proposed B % for this action; pulse explicitly cannot generate another attack or status. */
    record Plan(UUID owner,Target target,long generation,int ordinal,int basisPercent,int basePower,
                boolean allowExternalProcs,int priorApplied) {}
    record Result(State state,int applied,int matureUntil,boolean consumed) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step,Skill skill);
        /** Exact private status/run generation, ordinary eligible pending effect. False if independently cleansed. */
        boolean doseStillEligible(Frame exact,long generation,int tick);
        Commit mainAttackOnce(Frame exact,Plan plan,Skill skill);
        Commit dosePulseOnce(Frame exact,Plan pulse);
    }
    private record Pending(Frame start,Skill skill,long id,int due) {}
    private record Dose(Target target,long id,int began,int next,int applied,int strongest){
        int expires(){return began+BEAT*PULSES+MATURE;}
        int due(){return began+(next+1)*BEAT;}
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashMap<UUID,Dose> doses=new HashMap<>();
    private Rogue active;
    private Pending pending;
    private int lastTick=-1,needleReady,turnReady;
    private long sequence=-1;
    private boolean stopped,busy;

    private EkansCoilvenom(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static EkansCoilvenom candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                      Path catalog)throws IOException{
        if(!on)return new EkansCoilvenom(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F070 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F070");
        return new EkansCoilvenom(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Frame f,int tick,Step step,Skill skill){
        if(f==null||f.rogue==null||f.rogue.root==null||f.rogue.root.server()!=server||!owner.equals(f.rogue.root.account())
            ||f.eventAuthority==null||f.basePower<=0)return false;
        var r=f.rogue;var t=f.target;
        if(r.role!=PlayerClass.ROGUE||!r.poison||!id(r.ekans)||r.bond==null||r.profile==null||r.life==null||r.room==null
            ||r.eye==null||!r.eye.valid()||!"cobblemon:ekans".equals(r.root.species())
            ||t==null||!id(t.id)||t.actor==null||t.actor==r.root.player()||t.actor==r.root.pokemon()||owner.equals(t.id)
            ||r.ekans.equals(t.id)||t.room!=r.room||t.at==null||!t.at.valid()||!t.alive||!t.controlledHostile||!t.loaded)return false;
        if(step!=Step.TICK_DOSE&&(!t.visible||r.eye.distance2(t.at)>skill.range*skill.range))return false;
        var d=roots.assess(r.role,tick,r.ekans,r.root,r.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F070".equals(d.family());
    }
    private static boolean scope(Rogue a,Rogue b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.ekans.equals(b.ekans)
            &&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean sameTarget(Target a,Target b){return a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean exact(Frame a,Frame b){
        return a.rogue.root.same(b.rogue.root)&&scope(a.rogue,b.rogue)&&a.rogue.eye.equals(b.rogue.eye)
            &&sameTarget(a.target,b.target)&&a.target.equals(b.target)&&a.eventAuthority==b.eventAuthority&&a.basePower==b.basePower;
    }
    private void clear(){doses.clear();active=null;pending=null;}
    private static Result no(State s){return new Result(s,0,-1,false);}
    Result update(long event,int tick,Step step,Skill skill){
        if(roots==null||busy||stopped||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-200||step==null||(step!=Step.TICK_DOSE&&skill==null))return no(State.INVALID);
        if(event<0||event<=sequence)return no(State.REPLAY);
        sequence=event;lastTick=tick;
        doses.values().removeIf(d->tick>=d.expires());
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<(skill==Skill.NEEDLE?needleReady:turnReady)))return no(State.NOT_READY);
        var saved=pending;
        if(step==Step.FINISH&&(saved==null||saved.skill!=skill||saved.due!=tick))return no(State.NOT_READY);
        if(step==Step.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step,skill);
            if(!valid(a,tick,step,skill))return no(State.STALE);
            if(active!=null&&!scope(active,a.rogue))clear();
            active=a.rogue;
            if(saved!=null&&step==Step.FINISH&&(!scope(saved.start.rogue,a.rogue)||!sameTarget(saved.start.target,a.target)))
                return no(State.STALE);
            var d=doses.get(a.target.id);
            if(d!=null&&!sameTarget(d.target,a.target)){doses.remove(a.target.id);d=null;}
            if(d!=null){
                boolean liveA=a.target.doseAdmitted&&host.doseStillEligible(a,d.id,tick);
                if(!liveA){doses.remove(a.target.id);d=null;}
            }
            var b=host.current(owner,tick,step,skill);
            if(!valid(b,tick,step,skill)||!exact(a,b)){clear();return no(State.STALE);}
            if(stopped)return no(State.OFF);
            if(d!=null&&(!b.target.doseAdmitted||!host.doseStillEligible(b,d.id,tick))){doses.remove(a.target.id);return no(State.STALE);}
            if(step==Step.AIM){pending=new Pending(b,skill,event,tick+skill.cast);return no(State.WINDUP);}
            if(step==Step.TICK_DOSE)return pulse(b,d,tick);
            int completed=d==null?0:d.applied;
            int scale=skill==Skill.NEEDLE?90:d==null?80:100+10*completed;
            try{
                var result=host.mainAttackOnce(b,new Plan(owner,b.target,saved.id,-1,scale,b.basePower,true,completed),skill);
                if(result==Commit.REFUSED)return no(State.STALE);
                if(result==Commit.HIT||result==Commit.MISS){
                    if(skill==Skill.NEEDLE)needleReady=tick+skill.cd;else turnReady=tick+skill.cd;
                    if(result==Commit.MISS)return no(State.MISS);
                    if(skill==Skill.TURN){
                        if(d!=null)doses.remove(b.target.id);
                        return new Result(State.HIT,completed,-1,d!=null);
                    }
                    if(b.target.doseAdmitted){
                        int maximum=d==null?b.basePower:Math.max(d.strongest,b.basePower);
                        doses.put(b.target.id,new Dose(b.target,saved.id,tick,0,0,maximum));
                    }
                    return new Result(State.HIT,0,-1,false);
                }
            }catch(RuntimeException ambiguous){/* no repeated damage after unknown commit */}
            clear();stopped=true;return no(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return no(State.STALE);}
        finally{busy=false;}
    }
    private Result pulse(Frame f,Dose d,int tick){
        if(d==null)return no(State.NOT_READY);
        // Skip missed ordinals; no catch-up pulses. One extra second is a marker only.
        while(d.next<PULSES&&tick>d.due())d=new Dose(d.target,d.id,d.began,d.next+1,d.applied,d.strongest);
        doses.put(f.target.id,d);
        if(d.next>=PULSES)return new Result(State.MATURED,d.applied,d.expires(),false);
        if(tick!=d.due())return no(State.NOT_READY);
        var next=new Dose(d.target,d.id,d.began,d.next+1,d.applied,d.strongest);
        doses.put(f.target.id,next); // terminal ordinal before callback
        try {
            var result=host.dosePulseOnce(f,new Plan(owner,f.target,d.id,d.next,15,d.strongest,false,d.applied));
            if(result==Commit.HIT){
                next=new Dose(d.target,d.id,d.began,d.next+1,d.applied+1,d.strongest);
                doses.put(f.target.id,next);
                return new Result(State.PULSE,next.applied,next.expires(),false);
            }
            if(result==Commit.MISS||result==Commit.REFUSED)return no(State.MISS);
        }catch(RuntimeException ambiguous){/* poison never recursively retries */}
        clear();stopped=true;return no(State.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
