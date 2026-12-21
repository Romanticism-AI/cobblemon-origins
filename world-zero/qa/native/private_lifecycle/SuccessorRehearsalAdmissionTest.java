package origins.qa.lifecycle;
import java.util.UUID;
final class SuccessorRehearsalAdmissionTest {
    static final UUID RUN=UUID.fromString("10000000-0000-4000-a000-000000000001"),WORLD=UUID.fromString("10000000-0000-4000-a000-000000000002");
    static SuccessorRehearsalAdmission.Review result(SuccessorRehearsalAdmission.Request q,int bad){
        return new SuccessorRehearsalAdmission.Review(bad==0?new SuccessorRehearsalAdmission.Request(q.server(),q.run(),q.savedWorld(),q.tick()):q,
            bad==1?ExpandedRehearsalAdmission.ARCHIVE:SuccessorRehearsalAdmission.ARCHIVE,
            bad==2?ExpandedRehearsalAdmission.GEOMETRY:SuccessorRehearsalAdmission.GEOMETRY,
            bad==3?"wrong":CurrentRehearsalAdmission.RUNTIME,bad==4?"wrong":CurrentRehearsalAdmission.PACKSET,
            bad==5?"wrong":SuccessorRehearsalAdmission.FIXED,bad==6?"wrong":SuccessorRehearsalAdmission.RELATIVE,
            bad==7?"wrong":SuccessorRehearsalAdmission.ROUTES,bad==8?42:55,bad==9?29:18,
            bad!=10,bad!=11,bad!=12,bad!=13,bad!=14);
    }
    public static void main(String[] ignored){
        Object server=new Object();
        for(int bad=0;bad<15;bad++){
            int b=bad;
            if(SuccessorRehearsalAdmission.verified(q->result(q,b),server,RUN,WORLD,7))
                throw new AssertionError("bad independent field "+b);
        }
        if(!SuccessorRehearsalAdmission.verified(q->result(q,-1),server,RUN,WORLD,7)
            ||SuccessorRehearsalAdmission.verified(null,server,RUN,WORLD,7)
            ||SuccessorRehearsalAdmission.verified(q->result(q,-1),server,RUN,RUN,7)
            ||SuccessorRehearsalAdmission.verified(q->result(q,-1),server,RUN,WORLD,-1))
            throw new AssertionError("exact source/absent authority boundary");
        System.out.println("PASS separate three-realm V1 map, 15 rejected custody substitutions, no live authority");
    }
}
