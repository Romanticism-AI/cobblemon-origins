package origins.qa.lifecycle;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import static origins.qa.lifecycle.ArrivalClassWitness.*;
import static origins.qa.lifecycle.ArrivalClassWitnessTest.*;
import static origins.qa.lifecycle.PrivateJournalWriter.*;

final class PrivateArrivalPilotTest {
    private static final String PREFLIGHT="6".repeat(64), TOKEN="9".repeat(32);
    private static final byte[] KEY="0123456789abcdef0123456789abcdef".getBytes(java.nio.charset.StandardCharsets.US_ASCII);
    private static final Run SCOPE=new Run("1".repeat(32),"2".repeat(40),"3".repeat(64),"4".repeat(64),"5".repeat(32),"fixture");
    private static final OpenEvidence OPEN=new OpenEvidence(SCOPE,true,true,true,false,true);
    private static final Map<String,Object> SEAT=Map.of("actor",SESSION.actor(),"session",SESSION.session());
    private static final PrivateLifecycle.Event JOIN=new PrivateLifecycle.Event(95,"join",
        Map.of("actor",SESSION.actor(),"session",SESSION.session(),"operator",false,"transport","network","mojang_verified",true));
    private static final PrivateLifecycle.Event LEAVE=new PrivateLifecycle.Event(109,"leave",SEAT);

    private static ArrivalPilot open(Path path) throws java.io.IOException {
        return ArrivalPilot.candidateOnly(true,path,SCOPE,OPEN,PREFLIGHT,PREFLIGHT,90,KEY).orElseThrow();
    }
    private static Work start(ArrivalPilot pilot) {
        pilot.observe(JOIN);
        pilot.challenge(new Request(Operation.ARRIVAL_CHOICE,ArrivalClassSnapshot.Realm.ARTICUNO,
                        PlainTriggerIntent.Action.ARRIVAL_ARTICUNO,SESSION,ACTOR,100,125),TOKEN);
        var work=work(Operation.ARRIVAL_CHOICE,PlainTriggerIntent.Action.ARRIVAL_ARTICUNO,ENTRY);
        pilot.intent(work.before(),work.input(),ORD+1);
        return work;
    }
    private static NativeOutcome transfer(Work w) {
        return w.outcome(Source.CANONICAL_ARRIVAL_TRANSFER,Operation.ARRIVAL_CHOICE);
    }
    private static void reject(Runnable action) {
        try { action.run(); }
        catch(IllegalStateException expected) { return; }
        throw new AssertionError("pilot unexpectedly continued");
    }

    public static void main(String[] args) throws Exception {
        var parent=Path.of(args[0]);
        var disabled=parent.resolve("disabled.jsonl");
        if(ArrivalPilot.candidateOnly(false,disabled,null,null,null,null,-1,null).isPresent() || Files.exists(disabled))
            throw new AssertionError("disabled activation");
        try {
            ArrivalPilot.candidateOnly(true,disabled,SCOPE,OPEN,PREFLIGHT,"7".repeat(64),90,KEY);
            throw new AssertionError("mismatched measured preflight accepted");
        } catch(java.io.IOException expected) {
            if(Files.exists(disabled)) throw new AssertionError("rejected preflight wrote journal");
        }
        var path=parent.resolve("arrived.jsonl");
        String digest;
        try(var pilot=open(path)) {
            var w=start(pilot);
            pilot.dispatch(transfer(w));
            pilot.readback(w.after(ARRIVED,ARRIVAL));
            pilot.observe(LEAVE);
            digest=pilot.seal(110);
            reject(()->pilot.seal(110));
        }
        byte[] original=Files.readAllBytes(path);
        try {
            open(path);
            throw new AssertionError("existing journal overwritten");
        } catch(java.io.IOException expected) {
            if(!java.util.Arrays.equals(original,Files.readAllBytes(path))) throw new AssertionError("changed sealed bytes");
        }
        for(String name:java.util.List.of("no-dispatch","wrong-lineage","wrong-session","same-tick",
                                        "second-join","early-logout","no-logout","interruption")) {
            var bad=parent.resolve(name+".jsonl");
            try(var pilot=open(bad)) {
                var w=start(pilot);
                switch(name) {
                    case "no-dispatch" -> reject(()->pilot.readback(w.after(ARRIVED,ARRIVAL)));
                    case "wrong-lineage" -> reject(()->pilot.dispatch(transfer(
                        work(Operation.ARRIVAL_CHOICE,PlainTriggerIntent.Action.ARRIVAL_ARTICUNO,ENTRY))));
                    case "wrong-session" -> {
                        pilot.dispatch(transfer(w));
                        reject(()->pilot.readback(new After(ACTOR,w.input().lineage(),ORD+3,
                                                      snap(ARRIVED,ARRIVAL,REJOIN,POST,WORLD+2))));
                    }
                    case "same-tick" -> {
                        var nativeAtInput=new NativeOutcome(Source.CANONICAL_ARRIVAL_TRANSFER,Operation.ARRIVAL_CHOICE,
                                                        ACTOR,SESSION,w.input().lineage(),IN,WORLD,ORD+2,null);
                        pilot.dispatch(nativeAtInput);
                        reject(()->pilot.readback(new After(ACTOR,w.input().lineage(),ORD+3,
                                                      snap(ARRIVED,ARRIVAL,SESSION,IN,WORLD+2))));
                    }
                    case "second-join" -> reject(()->pilot.observe(JOIN));
                    case "early-logout" -> reject(()->pilot.observe(LEAVE));
                    case "no-logout" -> {
                        pilot.dispatch(transfer(w));
                        pilot.readback(w.after(ARRIVED,ARRIVAL));
                        reject(()->pilot.seal(110));
                    }
                    case "interruption" -> reject(pilot::interrupt);
                    default -> throw new AssertionError("unknown negative control");
                }
                reject(()->pilot.seal(110));
            }
            if(Files.readString(bad).contains("server-run-seal")) throw new AssertionError("sealed invalid pilot");
        }
        Files.writeString(parent.resolve("expected.txt"),digest+"\n");
    }
}
