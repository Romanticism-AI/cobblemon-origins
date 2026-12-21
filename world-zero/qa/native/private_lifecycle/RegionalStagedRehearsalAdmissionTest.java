package origins.qa.lifecycle;
import java.util.UUID;
import static origins.qa.lifecycle.RegionalStagedRehearsalAdmission.*;
final class RegionalStagedRehearsalAdmissionTest {
    static final UUID RUN=UUID.fromString("10000000-0000-4000-a000-000000000011"),WORLD=UUID.fromString("10000000-0000-4000-a000-000000000012");
    static Review review(Request q,int bad){
        return new Review(bad==0?new Request(q.server(),q.run(),q.savedWorld(),q.tick()):q,
            bad==1?SuccessorRehearsalAdmission.ARCHIVE:ARCHIVE,bad==2?SuccessorRehearsalAdmission.GEOMETRY:GEOMETRY,
            bad==3?"wrong":REVIEW,bad==4?CurrentRehearsalAdmission.PACKSET:PACKSET,
            bad==5?53:55,bad==6?0:29,bad!=7,bad!=8,bad!=9,bad!=10,bad!=11,bad!=12);
    }
    public static void main(String[] ignored){
        Object s=new Object();
        for(int i=0;i<13;i++){int k=i;if(verified(q->review(q,k),s,RUN,WORLD,3))throw new AssertionError("scope substitution "+i);}
        if(!verified(q->review(q,-1),s,RUN,WORLD,3)||verified(null,s,RUN,WORLD,3)||verified(q->review(q,-1),s,RUN,RUN,3))
            throw new AssertionError("closed boot or explicit future synthetic review");
        System.out.println("PASS separate 29 regional source/admission rejects disabled or absent pack authority, 13 scope substitutions");
    }
}
