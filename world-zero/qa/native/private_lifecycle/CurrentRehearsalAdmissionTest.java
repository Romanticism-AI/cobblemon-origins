package origins.qa.lifecycle;
import java.util.UUID;
final class CurrentRehearsalAdmissionTest {
    private static final Object SERVER=new Object();
    private static final UUID RUN=UUID.fromString("10000000-0000-4000-a000-000000000001");
    private static final UUID WORLD=UUID.fromString("10000000-0000-4000-a000-000000000002");
    private static void need(boolean yes,String label){if(!yes)throw new AssertionError(label);}
    private static CurrentRehearsalAdmission.Review review(CurrentRehearsalAdmission.Request q,int bad){
        return new CurrentRehearsalAdmission.Review(bad==0?new CurrentRehearsalAdmission.Request(q.server(),q.run(),q.world(),q.serverTick()):q,
            bad==1?"historical":CurrentRehearsalAdmission.ARCHIVE,bad==2?"foreign":CurrentRehearsalAdmission.GEOMETRY,
            bad==3?"foreign":CurrentRehearsalAdmission.RUNTIME,bad==4?"foreign":CurrentRehearsalAdmission.PACKSET,
            bad==5?41:42,bad==6?17:18,bad!=7,bad!=8,bad!=9,bad!=10,bad!=11);
    }
    public static void main(String[] args){
        for(int i=0;i<12;i++){
            int bad=i;
            need(!CurrentRehearsalAdmission.verified(q->review(q,bad),SERVER,RUN,WORLD,1),"bad custody "+i);
        }
        need(CurrentRehearsalAdmission.verified(q->review(q,-1),SERVER,RUN,WORLD,1),"exact synthetic custody rejected");
        need(!CurrentRehearsalAdmission.verified(null,SERVER,RUN,WORLD,1),"absent authority");
        need(!CurrentRehearsalAdmission.verified(q->review(q,-1),SERVER,RUN,RUN,1),"run/world alias");
        need(!CurrentRehearsalAdmission.verified(q->review(q,-1),SERVER,RUN,WORLD,-1),"negative time");
        need(!CurrentRehearsalAdmission.verified(q->{throw new IllegalStateException();},SERVER,RUN,WORLD,1),"exception");
        System.out.println("Current rehearsal exact independent custody, stale/foreign/legacy refusal passed; no native login.");
    }
}
