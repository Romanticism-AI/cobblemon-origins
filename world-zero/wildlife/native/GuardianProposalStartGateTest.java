package origins.nativeproof;

import java.time.Instant;
import java.util.*;
import static origins.nativeproof.GuardianLoadoutObservation.Result.*;

/** Pure binding state transitions; native typed adapter compiled but not invoked. */
final class GuardianProposalStartGateTest {
    static final Instant NOW=Instant.ofEpochSecond(100);
    static UUID u(long n){return new UUID(0,n);}
    static void need(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    static GuardianEvidence.Binding binding(String run,UUID entity,UUID mon,Set<UUID> owners){
        return new GuardianEvidence.Binding(run,"minecraft:overworld",entity,mon,owners,NOW.plusSeconds(60));
    }
    static GuardianLoadoutObservation.Result shape(String site,boolean exact){
        var target=GuardianLoadoutSpec.target(site);
        var moves=new ArrayList<GuardianLoadoutObservation.MoveRead>();
        for(var move:target.moves())moves.add(new GuardianLoadoutObservation.MoveRead(move.id(),move.pp(),move.pp()));
        while(moves.size()<4)moves.add(null);
        return GuardianLoadoutObservation.compare(target,target.species(),exact,target.nativeLevel(),
            new GuardianLoadoutObservation.Readiness(30,30,false,false),moves);
    }
    public static void main(String[] args){
        for(String site:List.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass",
                                "whiteout","thunderhead","ashencrown")){
            var fence=new GuardianProposalStartGate.StartFence();
            var entity=new Object();var mon=new Object();var world=new Object();
            var owners=site.equals("reedglass")?Set.of(u(1)):Set.of(u(1),u(2));
            var binding=binding("1".repeat(32),u(10),u(11),owners);
            var reserve=new GuardianProposalStartGate.Reservation(site,binding,entity,mon,world);
            var start=new GuardianEvidence.NativeStart(u(10),u(11),entity,world,owners);
            need(fence.available(reserve,start,NOW,shape(site,true)),"exact "+site);
            need(!fence.available(reserve,start,NOW,shape(site,false)),"wrong form");
            for(var wrong:List.of(
                new GuardianEvidence.NativeStart(u(12),u(11),entity,world,owners),
                new GuardianEvidence.NativeStart(u(10),u(12),entity,world,owners),
                new GuardianEvidence.NativeStart(u(10),u(11),new Object(),world,owners),
                new GuardianEvidence.NativeStart(u(10),u(11),entity,new Object(),owners),
                new GuardianEvidence.NativeStart(u(10),u(11),entity,world,Set.of(u(3))))){
                need(!fence.available(reserve,wrong,NOW,MATCH),"foreign identity or cohort");
            }
            need(!fence.available(reserve,start,NOW.plusSeconds(60),MATCH),"expired seat");
            need(fence.pin(reserve,start,NOW,MATCH),"once at actual start");
            need(fence.current(reserve,NOW.plusSeconds(1)),"terminal identity stable, no HP recheck");
            need(!fence.pin(reserve,start,NOW,MATCH),"duplicate battle");
            var moved=new GuardianProposalStartGate.Reservation(site,binding,entity,new Object(),world);
            need(!fence.current(moved,NOW),"same UUID cannot replace original specimen");
            var sameRun=new GuardianProposalStartGate.Reservation(site,
                binding("1".repeat(32),u(20),u(21),owners),new Object(),new Object(),world);
            var another=new GuardianEvidence.NativeStart(u(20),u(21),sameRun.entity(),world,owners);
            need(!fence.pin(sameRun,another,NOW,MATCH),"same run cannot bind a second opponent");
            need(!fence.current(reserve,NOW.plusSeconds(60)),"expired terminal");
            if(site.equals("reedglass")||Set.of("whiteout","thunderhead","ashencrown").contains(site)){
                var wrongOwners=site.equals("reedglass")?Set.of(u(1),u(2)):Set.of(u(1));
                var bad=new GuardianProposalStartGate.Reservation(site,
                    binding("2".repeat(32),u(10),u(11),wrongOwners),entity,mon,world);
                need(!fence.available(bad,new GuardianEvidence.NativeStart(u(10),u(11),entity,world,wrongOwners),
                    NOW,MATCH),"wrong solo/capstone minimum");
            }
        }
        System.out.println("PASS: nine candidate baseline + exact original start/terminal binding; cohort, identity, duplicate and expiry refusal");
    }
}
