package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF-only F033 proposal: reserved private Guardian; no native hook, item grant or live class alias. */
final class AronIronBrace {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String OREGUARD="origins_signature:f033/riveted_oreguard";
    static final int MAX_HITS=65536;
    enum Affinity { STEEL, ROCK, OTHER }
    enum Step { START, FINISH, DAMAGE_PLAN, RECEIVED }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, ARMED, NO_EFFECT, APPLIED, OBSERVED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Guardian(Object session,Object profileRevision,Object roleGrant,UUID owner) {}
    record Chest(String key,UUID instance,UUID generation,UUID owner,int quality,Object nativeStack) {}
    /** settled and actual loss must arise from an independent real damage observation, not from plan units. */
    record Hit(UUID id,Object nativeAction,Object victim,Object room,int tick,int units,boolean hostile,
               boolean direct,boolean unavoidable,boolean settled,int actualLoss) {}
    record Frame(Read root,Guardian guardian,Affinity affinity,boolean familyAuthorized,UUID aron,Object bond,Object room,
                 boolean chestKnown,Chest chest,boolean chestAuthorized,Hit hit) {}
    record Plan(UUID owner,Hit hit,int percent,int reduction,int remaining) {}
    record Result(State state,int plates,int percent,int until,Plan plan) {}
    interface PrivateHost {
        Frame current(UUID owner,int tick,Step step);
        boolean reservedGuardian(Guardian guardian);
        /** Atomically set the pending real damage for this exact hit, once; REFUSED promises no mutation. */
        Commit applyOnce(Frame current,Plan plan);
    }
    private record Track(Hit hit,boolean applied,boolean observed) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID account;
    private final PrivateHost host;
    private final Thread worker=Thread.currentThread();
    private final int[] expiry=new int[2];
    private final HashMap<UUID,Track> hits=new HashMap<>();
    private Frame active,start,guard;
    private Chest stanceChest;
    private boolean stopped,busy;
    private long sequence=-1;
    private int lastTick=-1,plates,half,nextGain,finishAt,nextCast,until,percent;

    private AronIronBrace(RootBondPolicy roots,Object server,UUID account,PrivateHost host){
        this.roots=roots;this.server=server;this.account=account;this.host=host;
    }
    static AronIronBrace candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID account,
                                      PrivateHost host,Path catalog)throws IOException {
        if(!on)return new AronIronBrace(null,null,null,null);
        if(roots==null||server==null||!id(account)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F033 authority");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F033 source");
        return new AronIronBrace(roots,server,account,host);
    }
    private static boolean id(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private boolean eligible(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!account.equals(f.root.account())
            ||f.guardian==null||f.guardian.session!=f.root.session()||f.guardian.profileRevision==null
            ||f.guardian.roleGrant==null||!account.equals(f.guardian.owner)||!host.reservedGuardian(f.guardian)
            ||(f.affinity!=Affinity.ROCK&&f.affinity!=Affinity.STEEL)||!f.familyAuthorized||!id(f.aron)
            ||f.bond==null||f.room==null||!f.chestKnown||!"cobblemon:aron".equals(f.root.species()))return false;
        var d=roots.assess(null,tick,f.aron,f.root,f.root); // custody only, not reserved-role authorization
        var c=f.chest;
        return d.reason()==Reason.BASE_ELIGIBLE&&"F033".equals(d.family())&&(c==null||!OREGUARD.equals(c.key)
            ||(f.chestAuthorized&&id(c.instance)&&id(c.generation)&&account.equals(c.owner)
                &&c.quality==2&&c.nativeStack!=null));
    }
    private static boolean sameChest(Chest a,Chest b){
        return a==null||b==null?a==b:a.equals(b)&&a.nativeStack==b.nativeStack;
    }
    private static boolean sameEvent(Hit a,Hit b){
        return a!=null&&b!=null&&a.id.equals(b.id)&&a.nativeAction==b.nativeAction
            &&a.victim==b.victim&&a.room==b.room&&a.tick==b.tick&&a.hostile==b.hostile
            &&a.direct==b.direct&&a.unavoidable==b.unavoidable;
    }
    private static boolean sameHit(Hit a,Hit b){
        return a==null||b==null?a==b:a.id!=null&&a.equals(b)&&sameEvent(a,b);
    }
    private static boolean scope(Frame a,Frame b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.aron.equals(b.aron)
            &&a.guardian.profileRevision==b.guardian.profileRevision&&a.guardian.roleGrant==b.guardian.roleGrant
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.room==b.room;
    }
    private Result result(State s){return new Result(s,plates,percent,until,null);}
    private void reset(){
        active=null;start=null;guard=null;stanceChest=null;plates=0;half=0;nextGain=0;percent=0;until=0;
        // Retain event replay fences and account cooldown across encounter/rebind.
    }
    Result observe(long serial,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,0,0,0,null);
        if(step==null||tick<0||tick<lastTick||tick>Integer.MAX_VALUE-240)return result(State.INVALID);
        if(serial<0||serial<=sequence)return result(State.REPLAY);
        sequence=serial;lastTick=tick;
        busy=true;
        try {
            var a=host.current(account,tick,step);boolean before=eligible(a,tick);
            var b=host.current(account,tick,step);
            if(!before||!eligible(b,tick)||!a.root.same(b.root)||!scope(a,b)||!sameChest(a.chest,b.chest)
                ||a.chestAuthorized!=b.chestAuthorized||!sameHit(a.hit,b.hit)){
                reset();return result(State.STALE);
            }
            if(stopped)return result(State.OFF);
            if(active!=null&&!scope(active,b))reset();
            active=b;
            while(plates>0&&tick>=expiry[0])discardOldest();
            if(guard!=null&&(tick>=until||(stanceChest!=null&&!sameChest(stanceChest,b.chest)))){
                guard=null;stanceChest=null;percent=0;until=0;
            }
            if(start!=null&&tick>finishAt)start=null;
            return switch(step) {
                case START -> begin(b,tick);
                case FINISH -> finish(b,tick);
                case DAMAGE_PLAN,RECEIVED -> hit(b,tick,step);
            };
        }catch(RuntimeException unavailable){reset();return result(State.STALE);}
        finally{busy=false;}
    }
    private void discardOldest(){expiry[0]=expiry[1];expiry[1]=0;plates--;}
    private Result begin(Frame b,int tick){
        if(b.hit!=null)return result(State.INVALID);
        if(start!=null||tick<nextCast)return result(State.NOT_READY);
        start=b;finishAt=tick+3;
        return result(State.WINDUP);
    }
    private Result finish(Frame b,int tick){
        if(b.hit!=null)return result(State.INVALID);
        if(start==null||tick!=finishAt)return result(State.NOT_READY);
        var origin=start;start=null;
        if(!sameChest(origin.chest,b.chest))return result(State.STALE);
        boolean consumed=plates>0;
        if(consumed)discardOldest();
        boolean riveted=consumed&&b.chest!=null&&OREGUARD.equals(b.chest.key);
        stanceChest=riveted?b.chest:null;
        guard=b;percent=riveted?25:consumed?32:20;
        until=tick+(riveted?70:50);nextCast=tick+240;
        return result(State.ARMED);
    }
    private Result hit(Frame b,int tick,Step step){
        var h=b.hit;
        boolean receipt=step==Step.RECEIVED;
        if(h==null||!id(h.id)||h.nativeAction==null||h.victim!=b.root.player()||h.room!=b.room||h.tick!=tick
            ||h.units<=0||h.settled!=receipt||h.actualLoss<0||h.actualLoss>h.units||(!receipt&&h.actualLoss!=0))
            return result(State.INVALID);
        var prior=hits.get(h.id);
        if(prior!=null&&(!sameEvent(prior.hit,h)||prior.observed||(!receipt&&prior.applied)))return result(State.REPLAY);
        if(prior==null&&hits.size()>=MAX_HITS){reset();stopped=true;return result(State.OFF);}
        if(receipt){
            hits.put(h.id,new Track(h,prior!=null&&prior.applied,true));
            if(h.hostile&&h.direct&&h.actualLoss>0){
                // Hit pairs accrue toward a gain only while eligible to gain; no banking a burst across the throttle.
                if(plates<2&&tick>=nextGain){
                    if(++half==2){expiry[plates++]=tick+200;half=0;nextGain=tick+80;}
                }else half=0;
            }
            return result(State.OBSERVED);
        }
        if(guard==null||!h.hostile||h.unavoidable){
            hits.put(h.id,new Track(h,true,false));
            return result(State.NO_EFFECT);
        }
        int reduction=(int)((long)h.units*percent/100);
        if(reduction==0){hits.put(h.id,new Track(h,true,false));return result(State.NO_EFFECT);}
        var plan=new Plan(account,h,percent,reduction,h.units-reduction);
        hits.put(h.id,new Track(h,true,false)); // fence before entering mutation callback
        try {
            var state=host.applyOnce(b,plan);
            if(state==Commit.APPLIED)return new Result(State.APPLIED,plates,percent,until,plan);
            if(state==Commit.REFUSED)return result(State.NO_EFFECT);
        }catch(RuntimeException ambiguous){/* Never replay an uncertain damage write. */}
        reset();stopped=true;
        return result(State.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){reset();stopped=true;}}
}
