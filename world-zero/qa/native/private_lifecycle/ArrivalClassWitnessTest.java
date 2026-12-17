package origins.qa.lifecycle;

import java.util.OptionalInt;
import static origins.qa.lifecycle.ArrivalClassSnapshot.*;
import static origins.qa.lifecycle.ArrivalClassWitness.*;
import static origins.qa.lifecycle.ArrivalClassWitness.Operation.*;
import static origins.qa.lifecycle.ArrivalClassWitness.Status.*;
import static origins.qa.lifecycle.ArrivalClassWitness.Source.*;
import static origins.qa.lifecycle.PlainTriggerIntent.*;

final class ArrivalClassWitnessTest {
    static final Session SESSION=new Session("a".repeat(32),"b".repeat(32));
    static final Session REJOIN=new Session("a".repeat(32),"c".repeat(32));
    static final ActorFrame ACTOR=new ActorFrame(new Object(),new Object(),new Object(),new Object());
    static final Scope ARCH=new Scope(Window.ARCHIVE_UNBOUND,Realm.ARCHIVE),
        COURT=new Scope(Window.HOME_CLASS_COURT,Realm.ARTICUNO),
        ARRIVED=new Scope(Window.HOME_ARRIVAL_PROTECTED,Realm.ARTICUNO);
    static final Feet ARCH_FEET=new Feet(-89.5,76,-100.5),HOME_FEET=new Feet(-1175.5,116,-501.5);
    static final OptionalInt NONE=OptionalInt.empty();
    static OptionalInt i(int n) { return OptionalInt.of(n); }
    static Scores scores(int realm,int protect,int home,int role,int level,int slot) {
        return new Scores(i(realm),i(protect),i(home),i(role),i(level),i(slot),i(1),i(1));
    }
    static final Scores ENTRY=scores(0,0,0,0,0,0), ARRIVAL=scores(1,79,0,0,0,0),
        EMPTY=scores(1,0,0,0,0,0), MAGE=scores(1,0,1,4,1,1),
        ABSENT=new Scores(i(1),i(0),NONE,NONE,NONE,NONE,i(1),i(1));
    static final int IN=105, SOURCE=106, POST=107;
    static final long ORD=50,WORLD=805;
    static void expect(Status actual,Status expected) { if(actual!=expected) throw new AssertionError(actual+" != "+expected); }
    record Work(ArrivalClassWitness witness,Before before,Intent input) {
        NativeOutcome outcome(ArrivalClassWitness.Source source,Operation operation) {
            return new NativeOutcome(source,operation,ACTOR,SESSION,input.lineage(),SOURCE,WORLD+1,ORD+2,null);
        }
        After after(Scope scope,Scores score) {
            return new After(ACTOR,input.lineage(),ORD+3,snap(scope,score,SESSION,POST,WORLD+2));
        }
        void bind() { expect(witness.observeIntent(before,input,ORD+1),INTENT_BOUND); }
    }
    static Snapshot snap(Scope scope,Scores scores,Session session,int tick,long time) {
        return new Snapshot(scope,session,tick,time,scope==ARCH?ARCH_FEET:HOME_FEET,scores);
    }
    static Work work(Operation op,Action act,Scores before) {
        Scope scope=op==ARRIVAL_CHOICE?ARCH:COURT;
        Object executor=new Object(),packet=new Object();
        var frame=new Dispatch(executor,ACTOR.server(),ACTOR.world(),ACTOR.actor(),ACTOR.handler(),packet,IN,WORLD,SESSION,scope,true);
        var input=new PlainTriggerIntent().accept(act,IN,frame,frame).orElseThrow();
        var w=ArrivalClassWitness.issue(new Request(op,Realm.ARTICUNO,act,SESSION,ACTOR,100,125));
        return new Work(w,new Before(ACTOR,executor,packet,ORD,snap(scope,before,SESSION,IN,WORLD)),input);
    }
    public static void main(String[] args) {
        var w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_ARRIVAL_TRANSFER,ARRIVAL_CHOICE)),SOURCE_BOUND);
        expect(w.witness.finish(w.after(ARRIVED,ARRIVAL)),CORRELATED_ARRIVAL);
        expect(w.witness.finish(w.after(ARRIVED,ARRIVAL)),USED);
        var second=ArrivalClassWitness.issue(new Request(ARRIVAL_CHOICE,Realm.ARTICUNO,Action.ARRIVAL_ARTICUNO,
                                                         SESSION,ACTOR,100,125));
        expect(second.observeIntent(w.before,w.input,ORD+1),REFUSED);
        w=work(CLASS_ADOPT,Action.CLASS_MAGE,EMPTY); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_CLASS_ADOPT,CLASS_ADOPT)),SOURCE_BOUND);
        expect(w.witness.finish(w.after(COURT,MAGE)),CORRELATED_ADOPTION);
        w=work(CLASS_RESELECT,Action.CLASS_PRIEST,MAGE); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_CLASS_ALREADY_BOUND_DENY,CLASS_RESELECT)),SOURCE_BOUND);
        expect(w.witness.finish(w.after(COURT,MAGE)),CORRELATED_RESELECT_NOOP);
        w=work(RESERVED_CLASS_DENIAL,Action.RESERVED_GUARDIAN_ATTEMPT,ABSENT); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_CLASS_RESERVED_DENY,RESERVED_CLASS_DENIAL)),SOURCE_BOUND);
        expect(w.witness.finish(w.after(COURT,ABSENT)),CORRELATED_RESERVED_NOOP);
        w=work(CLASS_ADOPT,Action.CLASS_MAGE,ABSENT); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_CLASS_ADOPT,CLASS_ADOPT)),REFUSED);
        w=work(CLASS_ADOPT,Action.CLASS_MAGE,ABSENT); w.bind();
        expect(w.witness.observeSource(new NativeOutcome(CANONICAL_CLASS_ADOPT,CLASS_ADOPT,ACTOR,SESSION,
                    w.input.lineage(),SOURCE,WORLD+1,ORD+2,new ActualInitialization(w.input.lineage(),SOURCE,0,0,0))),SOURCE_BOUND);
        expect(w.witness.finish(w.after(COURT,MAGE)),CORRELATED_ADOPTION);
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.finish(w.after(ARRIVED,ARRIVAL)),REFUSED); // perfect telemetry is not a causal event
        w=work(CLASS_ADOPT,Action.CLASS_MAGE,EMPTY); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_CLASS_RESERVED_DENY,CLASS_ADOPT)),INTERVENED);
        w=work(CLASS_ADOPT,Action.CLASS_MAGE,EMPTY); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_CLASS_ADOPT,CLASS_RESELECT)),INTERVENED);
        w=work(CLASS_ADOPT,Action.CLASS_MAGE,EMPTY); w.bind();
        expect(w.witness.observeSource(new NativeOutcome(CANONICAL_CLASS_ADOPT,CLASS_ADOPT,ACTOR,SESSION,
                    w.input.lineage(),SOURCE,WORLD+1,ORD+3,null)),INTERVENED); // omitted mutation in feed
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY);
        expect(w.witness.observeIntent(new Before(ACTOR,new Object(),w.before.packet(),ORD,w.before.snapshot()),w.input,ORD+1),REFUSED);
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.observeIntent(w.before,w.input,ORD+2),INTERVENED);
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.expireAt(126),EXPIRED);
        expect(w.witness.observeSource(w.outcome(CANONICAL_ARRIVAL_TRANSFER,ARRIVAL_CHOICE)),USED);
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.observeSource(new NativeOutcome(CANONICAL_ARRIVAL_TRANSFER,ARRIVAL_CHOICE,ACTOR,SESSION,
                    w.input.lineage(),104,WORLD+1,ORD+2,null)),INTERVENED);
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_ARRIVAL_TRANSFER,ARRIVAL_CHOICE)),SOURCE_BOUND);
        expect(w.witness.finish(new After(ACTOR,w.input.lineage(),ORD+3,snap(ARRIVED,ARRIVAL,REJOIN,POST,WORLD+2))),REJOINED);
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_ARRIVAL_TRANSFER,ARRIVAL_CHOICE)),SOURCE_BOUND);
        expect(w.witness.finish(new After(ACTOR,w.input.lineage(),ORD+3,snap(ARRIVED,ARRIVAL,SESSION,126,WORLD+22))),EXPIRED);
        w=work(ARRIVAL_CHOICE,Action.ARRIVAL_ARTICUNO,ENTRY); w.bind();
        expect(w.witness.interrupt(ACTOR,SESSION,106),INTERVENED);
        expect(w.witness.interrupt(ACTOR,SESSION,107),USED);
        w=work(CLASS_RESELECT,Action.CLASS_HUNTER,MAGE); w.bind();
        expect(w.witness.observeSource(w.outcome(CANONICAL_CLASS_ALREADY_BOUND_DENY,CLASS_RESELECT)),SOURCE_BOUND);
        expect(w.witness.finish(w.after(COURT,scores(1,0,1,3,1,1))),REFUSED);
        w=work(CLASS_RESELECT,Action.CLASS_MAGE,MAGE);
        expect(w.witness.observeIntent(w.before,w.input,ORD+1),REFUSED);
        System.out.println("PASS: transfer, adoption with actual initialization, reserved and reselect no-op; telemetry-only, foreign source/operation/frame, causal gaps, competing input, expiry/rejoin, same-role and mutated denial refused; no journal events");
    }
}
