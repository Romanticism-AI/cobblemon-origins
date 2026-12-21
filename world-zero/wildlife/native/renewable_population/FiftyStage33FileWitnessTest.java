package origins.nativeproof;
import java.nio.file.*;
public final class FiftyStage33FileWitnessTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 public static void main(String[] a)throws Exception{
   need(FiftyStage33NativeInventory.fresh(100,100));need(FiftyStage33NativeInventory.fresh(100,100+FiftyStage33NativeInventory.FRESH_NANOS));need(!FiftyStage33NativeInventory.fresh(100,99));need(!FiftyStage33NativeInventory.fresh(100,101+FiftyStage33NativeInventory.FRESH_NANOS));
   if(a.length==1){
     Path p=Path.of(a[0]);var w=FiftyStage33NativeInventory.scanOffThread(p);w.refreshOffThread();need(w!=null);
     Path change=p.resolve(FiftyStage33Roster.FILES.getFirst().substring(5));byte[] raw=Files.readAllBytes(change);
     try{byte[] mod=raw.clone();mod[mod.length-1]^=1;Files.write(change,mod);try{w.refreshOffThread();throw new AssertionError("changed exact bytes");}catch(java.io.IOException expected){n++;}}
     finally{Files.write(change,raw);}
     try{w.refreshOffThread();throw new AssertionError("invalidated witness reused");}catch(java.io.IOException expected){n++;}
     need(FiftyStage33NativeInventory.scanOffThread(p)!=null);
   }
   System.out.println(n+" exact file-witness freshness, independent disk scan and invalidation cases passed");
 }
}
