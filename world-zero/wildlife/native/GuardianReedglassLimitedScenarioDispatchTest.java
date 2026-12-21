package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.time.Instant;
import java.util.*;

final class GuardianReedglassLimitedScenarioDispatchTest {
    static int cases;
    static void need(boolean x,String why){cases++;if(!x)throw new AssertionError(why);}
    static String id(int n){return new UUID(0,n).toString();}
    static byte[] raw(String[] v){return String.join("\n",v).getBytes(StandardCharsets.US_ASCII);}
    static GuardianReedglassLimitedScenarioDispatch.Approval verify(byte[] k,String[] v,Instant now,GuardianMultiLateInstalledWorldTrust.Stage stage){
        byte[] r=raw(v);return GuardianReedglassLimitedScenarioDispatch.verify(k,r,GuardianMultiReviewReceipt.mac(k,r),now,stage);
    }
    static String[] fields(GuardianMultiLateInstalledWorldTrust.Stage stage){
        var v=new ArrayList<>(List.of(stage==null?GuardianReedglassLimitedScenarioDispatch.FORMAT:GuardianReedglassLimitedScenarioDispatch.LATE_FORMAT,
            id(1),"1".repeat(32),stage==null?GuardianReedglassSoloRoster.MAP:GuardianReedglassSoloRoster.LATE_MAP,
            stage==null?GuardianReedglassSoloRoster.PIN:GuardianReedglassSoloRoster.LATE_PIN,id(2),id(3),id(4),id(5),id(6),
            "F003:tackle:5","10020","2".repeat(64),stage==null?"explicit-clone-solo-no-native-xp-no-reward":"explicit-clone-solo-exact-stage-no-native-xp-no-reward"));
        if(stage!=null)v.addAll(List.of(stage.code,stage.archive,stage.packset));
        return v.toArray(String[]::new);
    }
    public static void main(String[] args)throws Exception{
        byte[] key=new byte[32];Arrays.fill(key,(byte)81);var now=Instant.ofEpochSecond(10000);
        for(var stage:Arrays.asList(null,GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31,GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32)){
            var v=fields(stage);var a=verify(key,v,now,stage);
            need(a!=null&&a.ids().get(1).equals(UUID.fromString(id(3)))&&a.ids().get(2).equals(UUID.fromString(id(4)))&&a.stage()==stage,"exact original/clone/stage");
            for(int i=0;i<v.length;i++){if(i>=5&&i<=9)continue;var b=v.clone();b[i]="invalid";need(verify(key,b,now,stage)==null,"strict field "+i);}
            for(int i=5;i<=9;i++){var b=v.clone();b[i]=id(1);need(verify(key,b,now,stage)==null,"alias deployment");}
            var alias=v.clone();alias[7]=v[6];need(verify(key,alias,now,stage)==null,"clone cannot be original");
            var expired=v.clone();expired[11]="10000";need(verify(key,expired,now,stage)==null,"expired");
            var tooLong=v.clone();tooLong[11]="11000";need(verify(key,tooLong,now,stage)==null,"too long");
            need(GuardianReedglassLimitedScenarioDispatch.verify(key,raw(v),"0".repeat(64),now,stage)==null,"false signature");
            for(var other:Arrays.asList(null,GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31,GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32))
                if(other!=stage)need(verify(key,v,now,other)==null,"cross-stage refused");
        }
        need(!GuardianReedglassSoloRoster.Prepared.class.isAssignableFrom(GuardianReedglassSoloRoster.LimitedScenarioPlan.class),"distinct typed scenario plan");
        need(GuardianReedglassLimitedScenarioDispatch.openReviewed(false,null,null,null,null,null,null,null,null,null).isEmpty(),"inert");
        var root=Files.createTempDirectory("origins-limited-solo-fixture-").toRealPath();
        try{
            Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
            byte[] marker="fixture-only".getBytes(StandardCharsets.US_ASCII);
            String run="3".repeat(32);
            need(GuardianReedglassSoloDispatch.fresh(root,run,".dispatch",marker),"shared canonical burn");
            need(!GuardianReedglassSoloDispatch.fresh(root,run,".dispatch",new byte[]{6}),"scenario cannot reuse same claim");
            need(GuardianReedglassSoloDispatch.freshScenarioReview(root,run,marker),"separate scenario review");
            need(!Files.exists(root.resolve("reedglass-solo-"+run+".review")),"no canonical review file");
            need(!GuardianReedglassSoloDispatch.freshScenarioReview(root,run,new byte[]{6}),"no scenario review replay");
            need(Arrays.equals(Files.readAllBytes(root.resolve("reedglass-solo-limited-scenario-"+run+".review")),marker),"no clobber");
        }finally{try(var paths=Files.list(root)){for(var path:paths.toList())Files.delete(path);}Files.delete(root);}
        System.out.println("Reedglass finite solo separate native candidate "+cases+" exact/negative/durable cases PASS; no runtime");
    }
}
