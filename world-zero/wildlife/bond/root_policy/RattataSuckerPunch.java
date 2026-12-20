package origins.partybond.root;
import java.util.IdentityHashMap;
import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;

/** Private F006 mapping. No installed input, phase source, cooldown, damage or interrupt authority. */
final class RattataSuckerPunch {
    static final int MAX_CONFIRMED_WINDUPS=1024;
    enum Phase { IDLE, WINDUP, RELEASED, RECOVERY }
    enum Outcome { OFF, BUSY, INVALID, REPLAY, INELIGIBLE, NOT_IN_WINDUP, STALE, REFUSED, HIT }
    enum Effect { SUCKER_PUNCH_DARK_DIRECT_PVE }

    /** Object identities are trusted live references. Never populate them from tags, packet data or receipts. */
    record Witness(Read owner,PlayerClass role,Object activeBond,UUID bondedPokemon,Object encounter,
                   Object target,Object windup,Phase phase,boolean eligibleHostile,boolean currentAimInReach) {
        boolean same(Witness b) {
            return b!=null&&owner.same(b.owner)&&role==b.role&&activeBond==b.activeBond
                &&Objects.equals(bondedPokemon,b.bondedPokemon)&&encounter==b.encounter&&target==b.target
                &&windup==b.windup&&phase==b.phase&&eligibleHostile==b.eligibleHostile
                &&currentAimInReach==b.currentAimInReach;
        }
    }
    interface Host {
        Witness current();
        /** Apply one configured Dark direct PvE hit or do not write. Recheck the exact target,
         * bond, current authentic WINDUP and legal aim in the same server-thread transaction.
         * Relabel/interrupt/stagger must not be inferred from this effect or a HIT response.
         */
        boolean confirm(Witness exact,Effect effect);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID account;
    private final Thread thread=Thread.currentThread();
    private final IdentityHashMap<Object,Boolean> confirmed=new IdentityHashMap<>();
    private boolean disabled,committing;
    private int lastTick=-1;
    private long greatestSequence=-1;

    private RattataSuckerPunch(RootBondPolicy roots,Object server,UUID account) {
        this.roots=roots;this.server=server;this.account=account;
    }
    static RattataSuckerPunch candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID account) {
        if(!enabled)return new RattataSuckerPunch(null,null,null);
        if(roots==null||server==null||account==null||account.equals(new UUID(0,0)))
            throw new IllegalArgumentException("exact private Sucker Punch scope required");
        return new RattataSuckerPunch(roots,server,account);
    }
    private boolean eligible(Witness w,int tick,UUID pokemon) {
        if(w==null||w.owner==null||w.role!=PlayerClass.ROGUE||w.activeBond==null||w.encounter==null
            ||w.target==null||!pokemon.equals(w.bondedPokemon)||!w.eligibleHostile||!w.currentAimInReach)return false;
        var r=w.owner;
        var result=roots.assess(w.role,tick,pokemon,r,r);
        return r.server()==server&&account.equals(r.account())&&"cobblemon:rattata".equals(r.species())
            &&result.reason()==Reason.BASE_ELIGIBLE&&"F006".equals(result.family());
    }
    Outcome cast(long sequence,int tick,UUID pokemon,Host host) {
        if(disabled||roots==null||Thread.currentThread()!=thread)return Outcome.OFF;
        if(committing)return Outcome.BUSY;
        if(tick<0||tick<lastTick||pokemon==null||host==null)return Outcome.INVALID;
        if(sequence<0||sequence<=greatestSequence)return Outcome.REPLAY;
        greatestSequence=sequence;
        lastTick=tick;
        committing=true;
        try {
            var before=host.current();
            if(!eligible(before,tick,pokemon))return Outcome.INELIGIBLE;
            if(before.phase!=Phase.WINDUP||before.windup==null)return Outcome.NOT_IN_WINDUP;
            if(confirmed.containsKey(before.windup))return Outcome.REPLAY;
            if(confirmed.size()>=MAX_CONFIRMED_WINDUPS)return Outcome.OFF;
            var after=host.current();
            if(!eligible(after,tick,pokemon)||!before.same(after))return Outcome.STALE;
            if(disabled||!host.confirm(after,Effect.SUCKER_PUNCH_DARK_DIRECT_PVE))return Outcome.REFUSED;
            confirmed.put(after.windup,Boolean.TRUE);
            return Outcome.HIT;
        } catch(RuntimeException|LinkageError unknown) {
            disabled=true;
            return Outcome.OFF;
        } finally {committing=false;}
    }
    void revoke(){if(Thread.currentThread()==thread)disabled=true;}
}
