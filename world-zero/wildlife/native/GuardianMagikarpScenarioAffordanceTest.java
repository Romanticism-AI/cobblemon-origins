package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;

final class GuardianMagikarpScenarioAffordanceTest {
    static int cases;
    static void need(boolean q,String m){cases++;if(!q)throw new AssertionError(m);}
    static String id(int x){return new UUID(0,x).toString();}
    static byte[] raw(String[] v){return String.join("\n",v).getBytes(StandardCharsets.US_ASCII);}
    static GuardianMagikarpScenarioAffordance.Permit verify(byte[] k,String[] v,Instant now){
        var raw=raw(v);return GuardianMagikarpScenarioAffordance.verify(k,raw,GuardianMultiReviewReceipt.mac(k,raw),now);
    }
    public static void main(String[] args){
        byte[] k=new byte[32];Arrays.fill(k,(byte)41);var now=Instant.ofEpochSecond(10000);
        var v=new String[]{GuardianMagikarpScenarioAffordance.FORMAT,id(1),"1".repeat(32),GuardianReedglassSoloRoster.MAP,
            GuardianReedglassSoloRoster.PIN,id(2),id(3),"F003","tackle","10020","explicit-clone-only-no-native-xp-no-reward"};
        need(verify(k,v,now)!=null,"fixture-only explicit scenario");
        for(int n=0;n<v.length;n++){
            var bad=v.clone();bad[n]="bad";need(verify(k,bad,now)==null,"refuse signed wrong field "+n);
        }
        for(int n=5;n<=6;n++){
            var bad=v.clone();bad[n]=v[1];need(verify(k,bad,now)==null,"no identity alias");
        }
        var expired=v.clone();expired[9]="10000";need(verify(k,expired,now)==null,"expired");
        var longExpiry=v.clone();longExpiry[9]="11000";need(verify(k,longExpiry,now)==null,"long expiry");
        need(GuardianMagikarpScenarioAffordance.verify(k,raw(v),"0".repeat(64),now)==null,"unsigned");
        need(!GuardianMagikarpScenarioAffordance.isolatedIds(new UUID(0,1),new UUID(0,1)),"same uuid denied");
        need(GuardianMagikarpScenarioAffordance.isolatedIds(new UUID(0,1),new UUID(0,2)),"fresh clone identity");
        need(!GuardianMagikarpScenarioAffordance.isolatedIds(new UUID(0,1),new UUID(0,0)),"zero clone denied");
        var original=new UUID(0,1);var clone=new UUID(0,2);
        need(GuardianMagikarpScenarioAffordance.packedScenario("magikarp|"+clone+"|splash,tackle|40,35",original,clone),"exact hypothetical packed clone shape");
        need(!GuardianMagikarpScenarioAffordance.packedScenario("magikarp|"+original+"|splash,tackle",original,clone),"original UUID refused");
        need(!GuardianMagikarpScenarioAffordance.packedScenario("magikarp|"+clone+"|splash,tackle,flail",original,clone),"extra move refused");
        need(!GuardianMagikarpScenarioAffordance.packedScenario("magikarp|"+clone+"|splash,tackle|splash,tackle",original,clone),"ambiguous packed fields refused");
        for(int slot=0;slot<4;slot++){
            var old=List.of(new GuardianMagikarpScenarioAffordance.Stamp(slot,"splash",38,40,0));
            int s=GuardianMagikarpScenarioAffordance.emptySlot(old);
            need(s!=slot&&s>=0&&s<4,"never overwrite owner slot");
            var valid=List.of(old.getFirst(),new GuardianMagikarpScenarioAffordance.Stamp(s,"tackle",35,35,0));
            need(GuardianMagikarpScenarioAffordance.exactTemporaryShape(old,valid,s,false),"only exact clone temporary Tackle");
            var spent=List.of(new GuardianMagikarpScenarioAffordance.Stamp(slot,"splash",36,40,0),
                new GuardianMagikarpScenarioAffordance.Stamp(s,"tackle",10,35,0));
            need(GuardianMagikarpScenarioAffordance.exactTemporaryShape(old,spent,s,true),"actual clone PP decreases permitted");
            need(!GuardianMagikarpScenarioAffordance.exactTemporaryShape(old,spent,s,false),"not starting fresh");
            need(!GuardianMagikarpScenarioAffordance.exactTemporaryShape(old,List.of(old.getFirst(),
                new GuardianMagikarpScenarioAffordance.Stamp(s,"flail",15,15,0)),s,false),"no arbitrary scenario move");
            need(!GuardianMagikarpScenarioAffordance.exactTemporaryShape(old,List.of(old.getFirst(),
                new GuardianMagikarpScenarioAffordance.Stamp(s,"tackle",36,35,0)),s,true),"PP increase denied");
            need(!GuardianMagikarpScenarioAffordance.exactTemporaryShape(old,List.of(old.getFirst(),
                new GuardianMagikarpScenarioAffordance.Stamp(slot,"tackle",35,35,0)),s,false),"slot alias refused");
            need(!GuardianMagikarpScenarioAffordance.exactTemporaryShape(old,List.of(
                new GuardianMagikarpScenarioAffordance.Stamp(slot,"splash",40,40,0),
                new GuardianMagikarpScenarioAffordance.Stamp(s,"tackle",35,35,0)),s,true),"no restored original slot PP");
        }
        need(!GuardianMagikarpScenarioAffordance.splashOnly(List.of()),"empty original denied");
        need(!GuardianMagikarpScenarioAffordance.splashOnly(List.of(new GuardianMagikarpScenarioAffordance.Stamp(0,"tackle",35,35,0))),"already learned unusual original denied");
        need(GuardianMagikarpScenarioAffordance.openReviewed(false,null,null,null,k,"",raw(v),"").isEmpty(),"default OFF");
        System.out.println("F003 ephemeral battle-only native candidate "+cases+" pure permit/slot/isolation tests PASS; actual safeCopyOf not invoked");
    }
}
