package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.time.Instant;
import java.util.*;

final class GuardianReedglassSoloRosterTest {
    static int cases;
    static void need(boolean q,String msg){cases++;if(!q)throw new AssertionError(msg);}
    static String id(int n){return new UUID(0,n).toString();}
    static byte[] raw(String[] v){return String.join("\n",v).getBytes(StandardCharsets.US_ASCII);}
    static GuardianReedglassSoloRoster.Permit verify(byte[] k,String[] v,Instant n){
        byte[] r=raw(v);return GuardianReedglassSoloRoster.verifyPermit(k,r,GuardianMultiReviewReceipt.mac(k,r),n);
    }
    public static void main(String[] args)throws Exception{
        var geo=GuardianReedglassSoloRoster.review(Files.readAllBytes(Path.of(args[0])));
        need(geo.cells().size()==176&&GuardianReedglassSoloRoster.matches(geo,geo.cells()::get),"exact solo geometry");
        for(var c:geo.cells().keySet()){
            var missing=new HashMap<>(geo.cells());missing.remove(c);
            need(!GuardianReedglassSoloRoster.matches(geo,missing::get),"every missing witness refuses");
        }
        byte[] k=new byte[32];Arrays.fill(k,(byte)77);var now=Instant.ofEpochSecond(10000);
        var v=new String[]{GuardianReedglassSoloRoster.FORMAT,id(1),"0".repeat(32),GuardianReedglassSoloRoster.MAP,
            GuardianReedglassSoloRoster.PIN,id(2),id(3),id(4),id(5),"10020","explicit-original-solo-no-egg"};
        var permit=verify(k,v,now);
        need(permit!=null&&permit.player().toString().equals(id(2))&&permit.guardian().toString().equals(id(5)),"fixture exact solo permit");
        for(int index:new int[]{0,2,3,4,9,10}){
            var b=v.clone();b[index]="invalid";need(verify(k,b,now)==null,"wrong signed field "+index);
        }
        for(int i=5;i<=8;i++){
            var alias=v.clone();alias[i]=v[1];need(verify(k,alias,now)==null,"all identities distinct");
        }
        var expired=v.clone();expired[9]="10000";need(verify(k,expired,now)==null,"expired");
        var longExpiry=v.clone();longExpiry[9]="11000";need(verify(k,longExpiry,now)==null,"too long");
        need(GuardianReedglassSoloRoster.verifyPermit(k,raw(v),"0".repeat(64),now)==null,"fake signature");
        need(GuardianReedglassSoloRoster.openReviewed(false,null,null,null,null,k,"",raw(v),"").isEmpty(),"inert default");
        need(GuardianReedglassSoloDispatch.openReviewed(false,null,null,null,k,"").isEmpty(),"no shipment/missing authority");
        var temp=Files.createTempDirectory("origins-reedglass-solo-fixture-").toRealPath();
        try{
            Files.setPosixFilePermissions(temp,PosixFilePermissions.fromString("rwx------"));
            byte[] claim="fixture-only".getBytes(StandardCharsets.US_ASCII);
            String run="1".repeat(32);
            need(GuardianReedglassSoloDispatch.fresh(temp,run,".dispatch",claim),"fresh durable claim");
            need(!GuardianReedglassSoloDispatch.fresh(temp,run,".dispatch",new byte[]{1}),"never second dispatch across same durable run");
            need(Arrays.equals(Files.readAllBytes(temp.resolve("reedglass-solo-"+run+".dispatch")),claim),"no clobber");
            need(GuardianReedglassSoloDispatch.fresh(temp,run,".review",claim),"separate inert review");
            need(!GuardianReedglassSoloDispatch.fresh(temp,run,".review",new byte[]{2}),"no duplicate review");
            Files.setPosixFilePermissions(temp,PosixFilePermissions.fromString("rwxr-x---"));
            try{GuardianReedglassSoloDispatch.fresh(temp,"2".repeat(32),".dispatch",claim);throw new AssertionError("public path accepted");}
            catch(java.io.IOException expected){cases++;}
        }finally{
            Files.setPosixFilePermissions(temp,PosixFilePermissions.fromString("rwx------"));
            try(var paths=Files.list(temp)){for(var path:paths.toList())Files.delete(path);}
            Files.delete(temp);
        }
        System.out.println("Canonical Reedglass separate solo native roster/dispatch "+cases+" pure exact/negative/durable cases PASS; no runtime");
    }
}
