package origins.nativeproof;
import java.util.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import javax.crypto.spec.SecretKeySpec;
public final class FiftySpawnReceiptWorkerTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 static UUID id(long n){return new UUID(0,n);}
 public static void main(String[] a)throws Exception{
   var h=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");var scope=new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
   var f=new TreeMap<String,Object>();f.put("slot",h.slot());f.put("generation",1L);f.put("entity",RenewableBattleReceiptSeal.hex(id(10)));f.put("pokemon",RenewableBattleReceiptSeal.hex(id(11)));f.put("now",100L);
   String sc=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(scope.fields()));
   byte[] body=FiftySpawnReceiptWorker.ackBody("SAFE_NATIVE_SPAWN_PREPARE","1773db0a72460801a6904b76715cf5bbddb44d5ba7940217695442391c1514c3","547036855b6e27d8cb4ede805570a83aa4aaa00cda27914fad41c4284ef66e41",sc,f);
   need(FiftyStage33NativeInventory.sha(body).equals("f2f2b9ef0814f8cc548146e6be0ebed85d2d73069d4ee33cea1aafd3a45d9869"));
   Path dir=Files.createTempDirectory("fifty-spawn-worker-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
   var k1=new SecretKeySpec(new byte[32],"HmacSHA256");byte[] b=new byte[32];Arrays.fill(b,(byte)2);var k2=new SecretKeySpec(b,"HmacSHA256");Arrays.fill(b,(byte)3);var k3=new SecretKeySpec(b,"HmacSHA256");
   try{
     need(FiftySpawnReceiptWorker.open(false,dir,scope,k1,k2,k3)==null);need(FiftySpawnReceiptWorker.open(true,dir,scope,k1,k1,k3)==null);
     try(var w=FiftySpawnReceiptWorker.open(true,dir,scope,k1,k2,k3)){need(w!=null);need(!w.submitPrepared(null));need(!w.submitBound(null));need(!w.durablePrepared(null));need(!w.durableBound(null));}
   }finally{Files.delete(dir);}
   System.out.println(n+" bounded spawn worker authority/refusal and cross-language ack fixture cases passed");
 }
}
