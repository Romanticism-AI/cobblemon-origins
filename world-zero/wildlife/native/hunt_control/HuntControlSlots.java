package origins.hunt.control;

import java.util.IdentityHashMap;
import java.util.Objects;
import java.util.UUID;

/** Shared safety exclusion only. This cannot authenticate, authorize, or produce a native effect. */
public final class HuntControlSlots {
    public enum Kind { FROSTPINE_WARNING, RUSHWATER_PURSUIT, EMBER_REFUGE, SNOWCAP_REST, ICEWASH_BRACE, BACKSWALE_CRY, FROSTPINE_CHIME, CALCITE_GLINT, HUSHSTONE_WITHDRAWAL, RECEIVER_HOOT, RUSHWATER_MELEE, ICEWASH_CHALLENGE, SLATEJAW_GIBLE, CINDERVEIN_LARVITAR, REEDGLASS_ARON, WHITEOUT_SNORUNT, ASHFORD_EKANS, MORAINE_STARLY, REEDLOCK_WEEDLE, LEEGRASS_PIDGEY,SPLITWEIR_RATTATA,QUARRY_CHARMANDER, COMMERCIAL_HABITAT_CUE }
    public record Scope(Object server,Object world,Object actor,Object connection,Object signedSession,
                        Object entity,Object specimen,UUID deployment,UUID accountId,UUID entityId,UUID specimenId) {
        boolean valid(){
            return server!=null&&world!=null&&actor!=null&&connection!=null&&signedSession!=null&&entity!=null&&specimen!=null
                &&actor!=entity&&id(deployment)&&id(accountId)&&id(entityId)&&id(specimenId)
                &&!accountId.equals(entityId)&&!accountId.equals(specimenId);
        }
        boolean collides(Scope x){
            // Deliberately wider than a world or controller: switching regions, a server
            // replacement, a live alias or an impostor UUID must not split this ownership.
            return actor==x.actor||connection==x.connection||signedSession==x.signedSession
                ||entity==x.entity||specimen==x.specimen
                ||Objects.equals(accountId,x.accountId)||Objects.equals(entityId,x.entityId)
                ||Objects.equals(specimenId,x.specimenId)||Objects.equals(entityId,x.specimenId)
                ||Objects.equals(specimenId,x.entityId);
        }
        @Override public String toString(){return "[private native hunt scope]";}
    }
    public static final class Ticket {
        private Ticket(){}
        @Override public String toString(){return "[native hunt exclusion ticket, not authority]";}
    }
    private static final class Entry {
        private final Kind kind;
        private final Scope scope;
        private boolean closing,finished;
        private Thread writer;
        Entry(Kind k,Scope s){kind=k;scope=s;}
    }
    private static final int MAX=Kind.values().length;
    private static final IdentityHashMap<Ticket,Entry> LIVE=new IdentityHashMap<>();
    private HuntControlSlots(){}

    /** Caller must already supply its asynchronously revalidated/independently authorized native scope. */
    public static synchronized Ticket reserve(Kind k,Scope s){
        if(k==null||s==null||!s.valid()||LIVE.size()>=MAX)return null;
        for(var e:LIVE.values())if(e.kind==k||e.scope.collides(s))return null;
        var t=new Ticket();
        LIVE.put(t,new Entry(k,s));
        return t;
    }
    public static synchronized boolean current(Ticket t){
        var e=LIVE.get(t);
        return e!=null&&!e.closing;
    }
    /** Authorizes synchronization only, never the effect. No untrusted game code runs under this lock. */
    public static synchronized boolean beginEffect(Ticket t){
        var e=LIVE.get(t);
        if(e==null||e.closing||e.writer!=null)return false;
        e.writer=Thread.currentThread();
        return true;
    }
    public static synchronized void endEffect(Ticket t){
        var e=LIVE.get(t);
        if(e==null||e.writer!=Thread.currentThread())return;
        e.writer=null;
        if(e.finished)LIVE.remove(t);
    }
    /** Immediate, memory-only invalidation; safe for network/terminal callback threads. */
    public static synchronized void markClosing(Ticket t){
        var e=LIVE.get(t);
        if(e!=null)e.closing=true;
    }
    /** Caller has now completed its own native cleanup (if any). A current committed writer
     * keeps the collision reservation until it unwinds; its effect is not erased retrospectively. */
    public static synchronized void finishRelease(Ticket t){
        var e=LIVE.get(t);
        if(e==null)return;
        e.closing=true;
        e.finished=true;
        if(e.writer==null)LIVE.remove(t);
    }
    private static boolean id(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
}
