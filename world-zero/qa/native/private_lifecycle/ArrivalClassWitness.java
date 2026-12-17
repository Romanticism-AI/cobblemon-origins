package origins.qa.lifecycle;

import java.util.Objects;
import static origins.qa.lifecycle.ArrivalClassSnapshot.*;
import static origins.qa.lifecycle.PlainTriggerIntent.*;

/** Entirely offline composition contract, never activated or accepted by the journal writer. */
final class ArrivalClassWitness {
    enum Operation { ARRIVAL_CHOICE, CLASS_ADOPT, CLASS_RESELECT, RESERVED_CLASS_DENIAL }
    enum Source { CANONICAL_ARRIVAL_TRANSFER, CANONICAL_CLASS_ADOPT,
                  CANONICAL_CLASS_ALREADY_BOUND_DENY, CANONICAL_CLASS_RESERVED_DENY }
    enum Status { PENDING, INTENT_BOUND, SOURCE_BOUND, CORRELATED_ARRIVAL, CORRELATED_ADOPTION,
        CORRELATED_RESELECT_NOOP, CORRELATED_RESERVED_NOOP, REFUSED, EXPIRED, REJOINED, INTERVENED, USED }
    /** Native instance objects retained only inside the restricted collector, not printed or exported. */
    record ActorFrame(Object server,Object world,Object actor,Object handler) {
        boolean valid() { return server!=null && world!=null && actor!=null && handler!=null; }
        boolean same(ActorFrame other) {
            return valid() && other!=null && server==other.server && world==other.world
                && actor==other.actor && handler==other.handler;
        }
        @Override public String toString() { return "[private native actor frame]"; }
    }
    record Request(Operation operation,Realm home,Action command,Session admitted,
                   ActorFrame actor,int issuedTick,int expiresTick) {}
    record Before(ActorFrame actor,Object executor,Object packet,long ordinal,Snapshot snapshot) {
        @Override public String toString() { return "[private before observation]"; }
    }
    /** Future trusted observer of an actual canonical datapack operation/rejection. Merely
     * sampling a changed score, failure text or player statement cannot mint this source. */
    record ActualInitialization(Lineage causedBy,int tick,int role,int home,int slot1) {}
    record NativeOutcome(Source source,Operation operation,ActorFrame actor,Session session,Lineage causedBy,
                         int elapsedTick,long worldTime,long ordinal,ActualInitialization initialization) {}
    record After(ActorFrame actor,Lineage causedBy,long ordinal,Snapshot snapshot) {}

    private final Request request;
    private Status state=Status.PENDING;
    private Before pre;
    private Intent input;
    private NativeOutcome source;
    private int previousTick;
    private ArrivalClassWitness(Request request) { this.request=request; this.previousTick=request.issuedTick; }
    /** One instance per explicitly issued operation challenge. No automatic replacement/rearming. */
    static ArrivalClassWitness issue(Request r) {
        Objects.requireNonNull(r);
        if(r.operation==null || r.home==null || r.home==Realm.ARCHIVE || r.command==null || r.admitted==null
                || r.actor==null || !r.actor.valid() || r.issuedTick<0 || r.expiresTick<=r.issuedTick
                || (long)r.expiresTick-r.issuedTick>600 || !expectedCommand(r))
            throw new IllegalArgumentException("invalid exact operation challenge");
        return new ArrivalClassWitness(r);
    }

    synchronized Status observeIntent(Before before,Intent intent,long intentOrdinal) {
        if(!active()) return Status.USED;
        if(state!=Status.PENDING) return end(Status.INTERVENED);
        if(before==null || before.snapshot==null || intent==null || intent.lineage()==null)
            return end(Status.REFUSED);
        var snapshot=before.snapshot;
        var life=stateOf(before.actor,snapshot.session(),snapshot.elapsedTick());
        if(life!=null) return end(life);
        life=stateOf(before.actor,intent.session(),intent.elapsedTick());
        if(life!=null) return end(life);
        var id=intent.lineage();
        if(!id.context(before.actor.server,before.actor.world,before.actor.actor,before.actor.handler)
                || !id.frame(before.executor,before.packet,snapshot.worldTime())
                || !adjacent(before.ordinal,intentOrdinal)
                || intent.elapsedTick()!=snapshot.elapsedTick() || intent.action()!=request.command
                || !Objects.equals(intent.scope(),snapshot.scope()) || !validBefore(request,snapshot) || !id.claimOnce())
            return end(Status.REFUSED);
        pre=before; input=intent; previousTick=intent.elapsedTick();
        state=Status.INTENT_BOUND;
        return state;
    }

    synchronized Status observeSource(NativeOutcome outcome) {
        if(!active()) return Status.USED;
        if(state!=Status.INTENT_BOUND || outcome==null) return end(Status.REFUSED);
        var life=stateOf(outcome.actor,outcome.session,outcome.elapsedTick);
        if(life!=null) return end(life);
        if(outcome.operation!=request.operation || outcome.source!=expectedSource(request.operation)
                || outcome.causedBy!=input.lineage() || !adjacent(pre.ordinal+1,outcome.ordinal)
                || outcome.worldTime<pre.snapshot.worldTime()) return end(Status.INTERVENED);
        var initialized=outcome.initialization;
        var old=pre.snapshot.scores();
        boolean missing=old.role().isEmpty() || old.classHome().isEmpty() || old.slot1().isEmpty();
        if((request.operation==Operation.CLASS_ADOPT && missing && initialized==null)
                || (initialized!=null && (request.operation!=Operation.CLASS_ADOPT || initialized.causedBy!=input.lineage()
                      || initialized.tick!=outcome.elapsedTick || initialized.role!=0 || initialized.home!=0 || initialized.slot1!=0)))
            return end(Status.REFUSED);
        source=outcome;
        previousTick=outcome.elapsedTick;
        state=Status.SOURCE_BOUND;
        return state;
    }

    synchronized Status finish(After after) {
        if(!active()) return Status.USED;
        if(state!=Status.SOURCE_BOUND || after==null || after.snapshot==null) return end(Status.REFUSED);
        var snapshot=after.snapshot;
        var life=stateOf(after.actor,snapshot.session(),snapshot.elapsedTick());
        if(life!=null) return end(life);
        if(after.causedBy!=input.lineage() || !adjacent(source.ordinal,after.ordinal)
                || snapshot.elapsedTick()<=input.elapsedTick() || snapshot.worldTime()<=pre.snapshot.worldTime()
                || snapshot.worldTime()<source.worldTime) return end(Status.INTERVENED);
        if(!validAfter(request,pre.snapshot,snapshot)) return end(Status.REFUSED);
        return end(switch(request.operation) {
            case ARRIVAL_CHOICE -> Status.CORRELATED_ARRIVAL;
            case CLASS_ADOPT -> Status.CORRELATED_ADOPTION;
            case CLASS_RESELECT -> Status.CORRELATED_RESELECT_NOOP;
            case RESERVED_CLASS_DENIAL -> Status.CORRELATED_RESERVED_NOOP;
        });
    }
    /** Trusted per-actor stream calls this for any unclassified competing command/mutation or disconnect. */
    synchronized Status interrupt(ActorFrame actor,Session still,int now) {
        if(!active()) return Status.USED;
        var life=stateOf(actor,still,now);
        return end(life==null?Status.INTERVENED:life);
    }
    synchronized Status expireAt(int now) {
        if(!active()) return Status.USED;
        return now>request.expiresTick?end(Status.EXPIRED):state;
    }
    private Status stateOf(ActorFrame actor,Session session,int tick) {
        if(tick>request.expiresTick) return Status.EXPIRED;
        if(tick<previousTick) return Status.INTERVENED;
        if(session==null || !request.admitted.actor().equals(session.actor())) return Status.REFUSED;
        if(!request.admitted.equals(session)) return Status.REJOINED;
        if(!request.actor.same(actor)) return Status.REFUSED;
        return null;
    }
    private boolean active() { return state==Status.PENDING || state==Status.INTENT_BOUND || state==Status.SOURCE_BOUND; }
    private Status end(Status terminal) {
        state=terminal; pre=null; input=null; source=null;
        return terminal;
    }
    private static boolean adjacent(long a,long b) { return a>=0 && a<Long.MAX_VALUE && b==a+1; }
    private static Source expectedSource(Operation kind) {
        return switch(kind) {
            case ARRIVAL_CHOICE -> Source.CANONICAL_ARRIVAL_TRANSFER;
            case CLASS_ADOPT -> Source.CANONICAL_CLASS_ADOPT;
            case CLASS_RESELECT -> Source.CANONICAL_CLASS_ALREADY_BOUND_DENY;
            case RESERVED_CLASS_DENIAL -> Source.CANONICAL_CLASS_RESERVED_DENY;
        };
    }
    private static boolean expectedCommand(Request r) {
        var n=playableClass(r.command);
        return switch(r.operation) {
            case ARRIVAL_CHOICE -> switch(r.home) {
                case ARTICUNO -> r.command==Action.ARRIVAL_ARTICUNO;
                case ZAPDOS -> r.command==Action.ARRIVAL_ZAPDOS;
                case MOLTRES -> r.command==Action.ARRIVAL_MOLTRES;
                default -> false;
            };
            case CLASS_ADOPT, CLASS_RESELECT -> n>0;
            case RESERVED_CLASS_DENIAL -> r.command==Action.RESERVED_GUARDIAN_ATTEMPT;
        };
    }
    private static int playableClass(Action a) {
        return switch(a) {
            case CLASS_WARRIOR -> 1;
            case CLASS_ROGUE -> 2;
            case CLASS_HUNTER -> 3;
            case CLASS_MAGE -> 4;
            case CLASS_PRIEST -> 5;
            default -> -1;
        };
    }
    private static boolean validBefore(Request r,Snapshot s) {
        if(s.scope()==null || s.scores()==null || s.feet()==null || s.worldTime()<0) return false;
        var v=s.scores();
        if(r.operation==Operation.ARRIVAL_CHOICE) return s.scope().equals(new Scope(Window.ARCHIVE_UNBOUND,Realm.ARCHIVE))
                && s.feet().near(Realm.ARCHIVE,6.1) && v.realm().orElse(-1)==0 && v.protection().orElse(-1)==0
                && v.arrivalArmed().orElse(-1)==1;
        if(!classCourt(r,s)) return false;
        int role=v.role().orElse(-1), home=v.classHome().orElse(-1), slot=v.slot1().orElse(-1);
        return switch(r.operation) {
            case CLASS_ADOPT -> v.role().orElse(0)==0 && v.classHome().orElse(0)==0 && v.slot1().orElse(0)==0 && v.level().orElse(0)==0;
            case CLASS_RESELECT -> role>=1 && role<=5 && role!=playableClass(r.command) && home==r.home.code && slot==1;
            case RESERVED_CLASS_DENIAL -> (v.role().orElse(0)==0 && v.classHome().orElse(0)==0 && v.slot1().orElse(0)==0)
                || (role>=1 && role<=5 && home==r.home.code && slot==1);
            default -> false;
        };
    }
    private static boolean validAfter(Request r,Snapshot before,Snapshot after) {
        if(after.scope()==null || after.scores()==null || after.feet()==null) return false;
        var v=after.scores();
        if(r.operation==Operation.ARRIVAL_CHOICE) return after.scope().equals(new Scope(Window.HOME_ARRIVAL_PROTECTED,r.home))
                && after.feet().near(r.home,1.65) && v.realm().orElse(-1)==r.home.code
                && v.arrivalArmed().orElse(-1)==1 && v.protection().orElse(-1)>=1 && v.protection().orElse(-1)<=80
                && before.scores().role().equals(v.role()) && before.scores().classHome().equals(v.classHome())
                && before.scores().slot1().equals(v.slot1()) && before.scores().level().equals(v.level());
        if(!classCourt(r,after)) return false;
        return r.operation==Operation.CLASS_ADOPT
            ? v.role().orElse(-1)==playableClass(r.command) && v.classHome().orElse(-1)==r.home.code
                && v.slot1().orElse(-1)==1 && v.level().orElse(-1)==1
            : v.equals(before.scores()) && before.feet().equals(after.feet());
    }
    private static boolean classCourt(Request r,Snapshot s) {
        var v=s.scores();
        return s.scope().equals(new Scope(Window.HOME_CLASS_COURT,r.home)) && s.feet().near(r.home,2.1)
            && v.realm().orElse(-1)==r.home.code && v.protection().orElse(-1)==0 && v.arrivalArmed().orElse(-1)==1 && v.classArmed().orElse(-1)==1;
    }
}
