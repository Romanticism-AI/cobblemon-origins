package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;

final class GuardianLimitedScenarioPairDispatchTest {
    static int cases;
    static void need(boolean q,String m){cases++;if(!q)throw new AssertionError(m);}
    static String id(int n){return new UUID(0,n).toString();}
    static byte[] raw(String[] v){return String.join("\n",v).getBytes(StandardCharsets.US_ASCII);}
    static GuardianLimitedScenarioPairDispatch.Approval verify(byte[] k,String[] v,Instant n){
        var b=raw(v);return GuardianLimitedScenarioPairDispatch.verify(k,b,GuardianMultiReviewReceipt.mac(k,b),n);
    }
    public static void main(String[] args)throws Exception{
        var scope=GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope;
        var now=Instant.ofEpochSecond(10000);byte[] key=new byte[32];Arrays.fill(key,(byte)78);
        var v=new String[]{GuardianLimitedScenarioPairDispatch.FORMAT,id(1),"a".repeat(32),"moraine",
            scope.mapGeometry(),scope.manifest(),id(2),id(3),id(4),id(5),id(6),id(7),id(8),id(9),id(10),id(11),
            "F007:confusion:2","unchanged-stock-copy","10020","explicit-scenario-only-no-native-xp-no-reward"};
        var ok=verify(key,v,now);need(ok!=null&&ok.ids().size()==10,"explicit signed exact original and clone IDs");
        for(int i=0;i<v.length;i++){
            var bad=v.clone();bad[i]="invalid";need(verify(key,bad,now)==null,"reject signed wrong field "+i);
        }
        for(int i=6;i<16;i++){
            var bad=v.clone();bad[i]=v[1];need(verify(key,bad,now)==null,"no alias to deployment");
        }
        var bad=v.clone();bad[10]=v[8];need(verify(key,bad,now)==null,"copy cannot alias original");
        bad=v.clone();bad[16]="unchanged-stock-copy";need(verify(key,bad,now)==null,"at least one genuine limited root");
        bad=v.clone();bad[3]="fulgar";need(verify(key,bad,now)==null,"Abra only in exact reviewed Moraine scope");
        bad=v.clone();bad[18]="10000";need(verify(key,bad,now)==null,"expiry");
        bad=v.clone();bad[4]="31db"+"0".repeat(60);need(verify(key,bad,now)==null,"no silent current-map transfer");
        for(var stage:GuardianMultiLateInstalledWorldTrust.Stage.values()){
            var other=stage==GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31?GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32:GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31;
            var late=Arrays.copyOf(v,23);late[0]=GuardianLimitedScenarioPairDispatch.LATE_FORMAT;
            late[4]=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.mapGeometry();late[5]=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.manifest();
            late[19]="explicit-scenario-only-exact-stage-no-native-xp-no-reward";late[20]=stage.code;late[21]=stage.archive;late[22]=stage.packset;
            var data=raw(late);var signature=GuardianMultiReviewReceipt.mac(key,data);
            need(GuardianLimitedScenarioPairDispatch.verifyLate(key,data,signature,now,stage)!=null,"explicit stage pair dispatch");
            need(GuardianLimitedScenarioPairDispatch.verifyLate(key,data,signature,now,other)==null,"same map sibling packset refused");
            need(GuardianLimitedScenarioPairDispatch.verify(key,data,signature,now)==null,"late cannot use old dispatch approval");
            need(GuardianLimitedScenarioPairDispatch.verifyLate(key,raw(v),GuardianMultiReviewReceipt.mac(key,raw(v)),now,stage)==null,"old cannot transfer");
        }
        need(GuardianLimitedScenarioPairDispatch.openReviewed(false,null,null,null,key,"",raw(v),"",key,"").isEmpty(),"default OFF");
        Path d=Files.createTempDirectory("limited-scenario-pair-spool-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))).toRealPath();
        try{
            String pin=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key));
            var shared=GuardianMultiReviewSpool.reviewedCandidateOnly(true,d,scope,key,pin);
            byte[] payload="ORIGINS-LIMITED-SCENARIO-FIXTURE-ONLY".getBytes(StandardCharsets.US_ASCII);
            byte[] envelope=GuardianMultiReviewSpool.envelope(payload,GuardianMultiReviewReceipt.mac(key,payload));
            String run="a".repeat(32);
            need(shared.claimScenario(scope,run,envelope),"scenario burns shared canonical run");
            need(!GuardianMultiReviewSpool.claimExact(d,run,new byte[]{1}),"canonical cannot consume scenario run");
            need(!shared.claimScenario(scope,run,envelope),"scenario cannot replay");
            shared.publishScenario(scope,run,envelope);shared.publishScenario(scope,run,envelope);
            var review=d.resolve("limited-scenario-"+run+".review");
            need(Arrays.equals(Files.readAllBytes(review),envelope)&&!Files.exists(d.resolve("guardian-multi-"+run+".review")),"no canonical receipt path");
            try{shared.publishScenario(scope,run,new byte[]{2});throw new AssertionError("conflict accepted");}catch(java.io.IOException expected){cases++;}
            // Conversely, a previous canonical attempt prevents scenario dispatch.
            String second="b".repeat(32);
            need(GuardianMultiReviewSpool.claimExact(d,second,new byte[]{1})&&!shared.claimScenario(scope,second,envelope),"canonical burns same shared run");
        }finally{try(var list=Files.list(d)){for(var p:list.toList())Files.delete(p);}Files.delete(d);}
        System.out.println("Separate limited pair native dispatch "+cases+" exact permit/shared durable burn/no canonical receipt assertions PASS; no actual dispatch");
    }
}
