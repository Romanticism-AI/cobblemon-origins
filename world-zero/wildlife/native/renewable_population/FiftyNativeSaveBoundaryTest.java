package origins.nativeproof;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
public final class FiftyNativeSaveBoundaryTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 static UUID id(long n){return new UUID(0,n);}
 public static void main(String[] a)throws Exception{
   var w=new FiftyNativeSaveBoundary.Frame(class_3218.class,"method_14176","(Lnet/minecraft/class_3536;ZZ)V");var s=new FiftyNativeSaveBoundary.Frame(MinecraftServer.class,"method_3723","(ZZZ)Z");
   need(FiftyNativeSaveBoundary.exactPath(List.of(w,s)));need(!FiftyNativeSaveBoundary.exactPath(List.of(s,w,s)));need(!FiftyNativeSaveBoundary.exactPath(List.of(w)));
   String slot="needlewind-tarns-sneasel/bed-01";var p=new FiftyNativeSaveBoundary.Pending(slot,1,id(10),id(11),"a".repeat(64),113,"NATIVE_PVW_DEFEAT");need(p.exact());
   need(!new FiftyNativeSaveBoundary.Pending(slot,1,id(10),id(11),"a".repeat(64),113,"NATIVE_CAPTURE").exact());
   need(!new FiftyNativeSaveBoundary.Pending("unknown",1,id(10),id(11),"a".repeat(64),113,"NATIVE_PVW_DEFEAT").exact());
   need(FiftyNativeSaveBoundary.FlushToken.class.getConstructors().length==0);
   need(FiftyNativeSaveBoundary.armPrivate(true,null,null,null,null,null,null,null)==null);
   try{FiftyNativeSaveBoundary.seal(null,new SecretKeySpec(new byte[32],"HmacSHA256"));throw new AssertionError("fabricated token");}catch(IllegalStateException expected){n++;}
   var scope=new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
   var f=Map.<String,Object>of("slot",slot,"generation",1L,"entity",RenewableBattleReceiptSeal.hex(id(10)),"pokemon",RenewableBattleReceiptSeal.hex(id(11)),"terminal_serial","a".repeat(64),"terminal_tick",113L,"reason","NATIVE_PVW_DEFEAT","saved_tick",120L,"boot",RenewableBattleReceiptSeal.hex(id(3)));
   need(RenewableBattleReceiptSeal.context("NATIVE_SAVE_FLUSH",scope.fields(),f).equals("257e403400f8d42ff994c8c982e137624c048e570ed45ebc2e8a536e77e20644"));
   need(!FiftyNativeSaveBoundary.DOMAIN.equals(RenewableNativeSaveBoundary.DOMAIN));
   System.out.println(n+" exact separate fifty native save boundary fixture cases passed");
 }
}
