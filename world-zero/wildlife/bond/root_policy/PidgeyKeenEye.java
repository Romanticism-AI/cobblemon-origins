package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;

/** Private F004 personal mark. Neither a native callback nor damage, tags, input or reward authority. */
final class PidgeyKeenEye {
    private static final String STAGE_II="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    private static final double POSITION_LIMIT=30_000_000;
    enum Affinity { NORMAL, FLYING, OTHER }
    enum Source { HUNTER_DIRECT, QUICK_ATTACK, DAMAGE_OVER_TIME, OTHER }
    enum Outcome { OFF, INVALID, REPLAY, INELIGIBLE, STALE, COOLDOWN, MARKED, NO_MATCH, CONSUMED }

    /** Private values, not approved campaign balance. Cooldown belongs to this account, not to gear. */
    record Rules(int lifetime,int cooldown,double directRange,double quickRange) {
        boolean valid(){
            return lifetime>=1&&lifetime<=200&&cooldown>=1&&cooldown<=400
                &&Double.isFinite(directRange)&&directRange>=1&&directRange<=24
                &&Double.isFinite(quickRange)&&quickRange>=1&&quickRange<=8;
        }
    }
    record V(double x,double y,double z) {
        boolean valid(){
            return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)
                &&Math.abs(x)<=POSITION_LIMIT&&Math.abs(z)<=POSITION_LIMIT&&y>=-64&&y<=320;
        }
        double distance2(V v){double dx=x-v.x,dy=y-v.y,dz=z-v.z;return dx*dx+dy*dy+dz*dz;}
    }
    record Body(V min,V max) {
        boolean includes(V at){
            return min!=null&&max!=null&&at!=null&&min.valid()&&max.valid()&&at.valid()
                &&min.x<max.x&&min.y<max.y&&min.z<max.z
                &&max.x-min.x<=8&&max.y-min.y<=8&&max.z-min.z<=8
                &&at.x>=min.x&&at.x<=max.x&&at.y>=min.y&&at.y<=max.y&&at.z>=min.z&&at.z<=max.z;
        }
    }
    /** Independently sampled native identities; loaded/visible must derive from live collider reads.
     * Effective direct-hit status must be handed in by the authoritative attack evaluator, never input packets.
     */
    record Witness(Read read,PlayerClass role,Affinity affinity,UUID bondedPokemon,Object activeBond,
                   Object encounter,Object target,UUID targetId,Body box,V eye,V impact,Source source,
                   boolean controlledHostile,boolean geometryLoaded,boolean clearRay,boolean effectiveHit) {
        boolean same(Witness w){
            return w!=null&&read.same(w.read)&&role==w.role&&affinity==w.affinity&&Objects.equals(bondedPokemon,w.bondedPokemon)
                &&activeBond==w.activeBond&&encounter==w.encounter&&target==w.target&&Objects.equals(targetId,w.targetId)
                &&Objects.equals(box,w.box)&&Objects.equals(eye,w.eye)&&Objects.equals(impact,w.impact)
                &&source==w.source&&controlledHostile==w.controlledHostile&&geometryLoaded==w.geometryLoaded
                &&clearRay==w.clearRay&&effectiveHit==w.effectiveHit;
        }
    }
    private record Mark(Witness who,int expiry) {
        boolean scope(Witness w){
            return w!=null&&w.read!=null&&w.read.server()==who.read.server()&&w.read.world()==who.read.world()
                &&w.read.player()==who.read.player()&&w.read.session()==who.read.session()
                &&w.read.party()==who.read.party()&&w.read.pokemon()==who.read.pokemon()
                &&w.role==who.role&&w.activeBond==who.activeBond&&Objects.equals(w.bondedPokemon,who.bondedPokemon)
                &&w.affinity==who.affinity&&w.encounter==who.encounter;
        }
        boolean exactTarget(Witness w){return scope(w)&&w.target==who.target&&who.targetId.equals(w.targetId);}
    }

    private final RootBondPolicy roots;
    private final Object server;
    private final UUID account;
    private final Rules rules;
    private final Thread thread=Thread.currentThread();
    private Mark mark;
    private boolean revoked;
    private int lastTick=-1,readyAt;
    private long sequence=-1;

    private PidgeyKeenEye(RootBondPolicy roots,Object server,UUID account,Rules rules){
        this.roots=roots;this.server=server;this.account=account;this.rules=rules;
    }
    static PidgeyKeenEye candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID account,Rules rules,
                                        Path stageII)throws IOException {
        if(!enabled)return new PidgeyKeenEye(null,null,null,null);
        if(roots==null||server==null||!real(account)||rules==null||!rules.valid()||stageII==null)
            throw new IllegalArgumentException("exact private F004 scope required");
        if(!STAGE_II.equals(RootBondPolicy.digest(stageII)))throw new IOException("unreviewed F004 source");
        return new PidgeyKeenEye(roots,server,account,rules);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private boolean linked(Witness w){
        return w!=null&&w.read!=null&&w.read.server()==server&&account.equals(w.read.account());
    }
    private boolean valid(Witness w,int tick){
        if(!linked(w)||w.role!=PlayerClass.HUNTER||(w.affinity!=Affinity.NORMAL&&w.affinity!=Affinity.FLYING)
            ||!real(w.bondedPokemon)||w.activeBond==null||w.encounter==null||w.target==null
            ||!real(w.targetId)||w.target==w.read.player()||w.target==w.read.pokemon()||w.targetId.equals(account)
            ||w.targetId.equals(w.bondedPokemon)||w.eye==null||!w.eye.valid()||w.box==null||!w.box.includes(w.impact)
            ||!w.controlledHostile||!w.geometryLoaded||!w.clearRay||!w.effectiveHit)return false;
        if(w.source!=Source.HUNTER_DIRECT&&w.source!=Source.QUICK_ATTACK)return false;
        double radius=w.source==Source.HUNTER_DIRECT?rules.directRange:rules.quickRange;
        if(w.eye.distance2(w.impact)>radius*radius||!"cobblemon:pidgey".equals(w.read.species()))return false;
        var root=roots.assess(w.role,tick,w.bondedPokemon,w.read,w.read);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F004".equals(root.family());
    }

    Outcome observeConfirmedHit(long id,int tick,Witness before,Witness after){
        if(revoked||roots==null||Thread.currentThread()!=thread)return Outcome.OFF;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-Math.max(rules.lifetime,rules.cooldown))return Outcome.INVALID;
        if(id<0||id<=sequence)return Outcome.REPLAY;
        sequence=id;lastTick=tick;
        if(mark!=null&&(tick>=mark.expiry||(linked(before)&&!mark.scope(before))||(linked(after)&&!mark.scope(after))))
            mark=null;
        if(!valid(before,tick))return Outcome.INELIGIBLE;
        if(!valid(after,tick)||!before.same(after))return Outcome.STALE;
        if(after.source==Source.HUNTER_DIRECT){
            if(tick<readyAt)return Outcome.COOLDOWN;
            mark=new Mark(after,tick+rules.lifetime);
            readyAt=tick+rules.cooldown;
            return Outcome.MARKED;
        }
        if(mark==null||!mark.exactTarget(after))return Outcome.NO_MATCH;
        mark=null;
        return Outcome.CONSUMED;
    }
    /** Host lifecycle must retire marks on logout, room exit or binding loss; cooldown stays. */
    void clearMark(){if(Thread.currentThread()==thread)mark=null;}
    void revoke(){if(Thread.currentThread()==thread){mark=null;revoked=true;}}
}
