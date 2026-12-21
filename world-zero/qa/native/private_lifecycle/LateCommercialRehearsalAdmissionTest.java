package origins.qa.lifecycle;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
import static origins.qa.lifecycle.LateCommercialRehearsalAdmission.*;
final class LateCommercialRehearsalAdmissionTest{
    static int n;
    static final UUID RUN=new UUID(1,1),WORLD=new UUID(1,2);
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static Review review(Request q,int bad){
        return new Review(bad==0?new Request(q.server(),q.run(),q.savedWorld(),q.tick()):q,
            bad==1?RegionalStagedRehearsalAdmission.ARCHIVE:ARCHIVE,bad==2?RegionalStagedRehearsalAdmission.GEOMETRY:GEOMETRY,
            bad==3?"wrong":QUAL,bad==4?"wrong":COMMERCIAL,bad==5?RegionalStagedRehearsalAdmission.PACKSET:PACKSET,
            bad==6?50:55,bad==7?29:31,bad!=8,bad!=9,bad!=10,bad!=11,bad!=12,bad!=13);
    }
    public static void main(String[] args)throws Exception{
        if(args.length>0){var a=Path.of(args[0]);need(FabricPrivateLifecycle.lateCommercialArchive(a));need(!FabricPrivateLifecycle.regionalArchive(a));}
        Object s=new Object();
        for(int i=0;i<14;i++){int k=i;need(!verified(q->review(q,k),s,RUN,WORLD,3));}
        need(verified(q->review(q,-1),s,RUN,WORLD,3));need(!verified(null,s,RUN,WORLD,3));need(!verified(q->review(q,-1),s,RUN,RUN,3));
        var off=FabricPrivateLifecycle.lateCommercialCombatCandidateOnly(false,null,null,null,null,null,null,null,null,null);
        need(!off.evidence().isCurrentFactory()&&off.evidence().geometry().isEmpty());
        need(FabricPrivateLifecycle.lateHuntProgressionOnly(false,null,null).read(null,null,0).isEmpty());
        need(FabricPrivateLifecycle.lateGuardianSelectionOnly(false,null,null,null).refresh(null,null,0)==GuardianSelectionLease.Outcome.OFF);
        try{FabricPrivateLifecycle.lateHuntProgressionOnly(true,null,off.evidence());throw new AssertionError("foreign proof");}catch(IOException expected){n++;}
        try{FabricPrivateLifecycle.lateGuardianSelectionOnly(true,null,off.evidence(),null);throw new AssertionError("foreign guardian");}catch(IOException expected){n++;}
        try{FabricPrivateLifecycle.lateCommercialCombatCandidateOnly(true,null,null,null,Set.of(RUN),RUN,WORLD,new byte[32],e->{},null);throw new AssertionError("stage alone");}catch(IOException expected){n++;}
        var req=new GuardianSelectionLease.Request(null,null,null,null,null,3,4,1,0);
        var g=new GuardianSelectionLease.Review(req,GEOMETRY,GuardianSelectionLease.CLASS_PACK,2,true,true,true,true);
        need(!GuardianSelectionLease.scope(g,req));need(GuardianSelectionLease.scope(g,req,GEOMETRY));
        need(!GuardianSelectionLease.scope(g,req,"f".repeat(64)));
        System.out.println("PASS "+n+" late commercial exact source/packset/session scope, distinct old archive, absent live authority refused");
    }
}
