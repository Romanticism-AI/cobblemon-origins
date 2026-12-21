package origins.qa.lifecycle;
import java.util.UUID;
final class ExpandedRehearsalAdmissionTest {
    private static final UUID RUN=UUID.fromString("10000000-0000-4000-a000-000000000001");
    private static final UUID WORLD=UUID.fromString("10000000-0000-4000-a000-000000000002");
    static void need(boolean yes,String label){if(!yes)throw new AssertionError(label);}
    static ExpandedRehearsalAdmission.Review result(ExpandedRehearsalAdmission.Request q,int bad){
        return new ExpandedRehearsalAdmission.Review(bad==0?new ExpandedRehearsalAdmission.Request(q.server(),q.run(),q.savedWorld(),q.tick()):q,
            bad==1?CurrentRehearsalAdmission.ARCHIVE:ExpandedRehearsalAdmission.ARCHIVE,
            bad==2?CurrentRehearsalAdmission.GEOMETRY:ExpandedRehearsalAdmission.GEOMETRY,
            bad==3?"wrong":CurrentRehearsalAdmission.RUNTIME,bad==4?"wrong":CurrentRehearsalAdmission.PACKSET,
            bad==5?"wrong":ExpandedRehearsalAdmission.FIXED,bad==6?"wrong":ExpandedRehearsalAdmission.ROUTES,
            bad==7?42:55,bad==8?17:18,bad!=9,bad!=10,bad!=11,bad!=12,bad!=13);
    }
    public static void main(String[] args){
        Object server=new Object();
        for(int bad=0;bad<14;bad++){
            int b=bad;
            need(!ExpandedRehearsalAdmission.verified(q->result(q,b),server,RUN,WORLD,1),"bad field "+b);
        }
        need(ExpandedRehearsalAdmission.verified(q->result(q,-1),server,RUN,WORLD,1),"exact fixture rejected");
        need(!ExpandedRehearsalAdmission.verified(null,server,RUN,WORLD,1),"absent authority");
        need(!ExpandedRehearsalAdmission.verified(q->result(q,-1),server,RUN,RUN,1),"run/world alias");
        need(!ExpandedRehearsalAdmission.verified(q->result(q,-1),server,RUN,WORLD,-1),"negative tick");
        System.out.println("Expanded 55-region independent custody rejects base alias and missing route/block evidence; no native login.");
    }
}
