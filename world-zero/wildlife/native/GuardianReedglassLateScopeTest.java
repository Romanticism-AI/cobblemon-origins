package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
final class GuardianReedglassLateScopeTest {
    static int cases;
    static void need(boolean v,String label){cases++;if(!v)throw new AssertionError(label);}
    static String id(int i){return new UUID(0,i).toString();}
    static byte[] raw(String[] v){return String.join("\n",v).getBytes(StandardCharsets.US_ASCII);}
    static GuardianReedglassSoloRoster.Permit verify(byte[] k,String[] v,GuardianMultiLateInstalledWorldTrust.Stage s,Instant n){
        var b=raw(v);return GuardianReedglassSoloRoster.verifyLatePermit(k,b,GuardianMultiReviewReceipt.mac(k,b),s,n);
    }
    public static void main(String[] args)throws Exception{
        var oldSolo=Files.readAllBytes(Path.of(args[0]));var newSolo=Files.readAllBytes(Path.of(args[1]));
        var oldPair=Files.readAllBytes(Path.of(args[2]));var newPair=Files.readAllBytes(Path.of(args[3]));
        need(GuardianReedglassSoloRoster.review(oldSolo).equals(GuardianReedglassSoloRoster.reviewLate(newSolo)),"same solo geometry independent map");
        need(GuardianReedglassOptionalPairObservation.review(oldPair).equals(GuardianReedglassOptionalPairObservation.reviewLate(newPair)),"same optional geometry no authority");
        try{GuardianReedglassSoloRoster.review(newSolo);throw new AssertionError("late as old solo");}catch(java.io.IOException expected){cases++;}
        try{GuardianReedglassSoloRoster.reviewLate(oldSolo);throw new AssertionError("old as late solo");}catch(java.io.IOException expected){cases++;}
        try{GuardianReedglassOptionalPairObservation.review(newPair);throw new AssertionError("late as old optional");}catch(java.io.IOException expected){cases++;}
        try{GuardianReedglassOptionalPairObservation.reviewLate(oldPair);throw new AssertionError("old as late optional");}catch(java.io.IOException expected){cases++;}
        byte[] k=new byte[32];Arrays.fill(k,(byte)81);var now=Instant.ofEpochSecond(10000);
        for(var s:GuardianMultiLateInstalledWorldTrust.Stage.values()){
            var other=s==GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31?GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32:GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31;
            var v=new String[]{GuardianReedglassSoloRoster.LATE_FORMAT,id(1),"f".repeat(32),GuardianReedglassSoloRoster.LATE_MAP,GuardianReedglassSoloRoster.LATE_PIN,
                s.code,s.archive,s.packset,id(2),id(3),id(4),id(5),"10020","e".repeat(64),"explicit-original-solo-exact-stage-no-egg"};
            var p=verify(k,v,s,now);need(p!=null&&p.stage()==s&&p.reviewKeyPin().equals("e".repeat(64)),"explicit same stage signed solo permit");
            need(verify(k,v,other,now)==null,"cross-stage same-map denied");
            need(GuardianReedglassSoloRoster.verifyPermit(k,raw(v),GuardianMultiReviewReceipt.mac(k,raw(v)),now)==null,"late not old solo permit");
            for(int i:new int[]{3,4,5,6,7,12,13,14}){
                var bad=v.clone();bad[i]="invalid";need(verify(k,bad,s,now)==null,"refuse wrong stage/domain field");
            }
        }
        System.out.println("Reedglass separate 31db solo/optional geometry and stage permit "+cases+" exact/refusal assertions PASS; no activation");
    }
}
