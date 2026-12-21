package origins.nativeproof;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
public final class RenewableNativeSaveBoundaryTest{
 static int n;static void need(boolean ok){n++;if(!ok)throw new AssertionError("case "+n);}
 static UUID id(long n){return new UUID(0,n);}
 public static void main(String[] a)throws Exception{
  var world=new RenewableNativeSaveBoundary.Frame(class_3218.class,"method_14176","(Lnet/minecraft/class_3536;ZZ)V");
  var server=new RenewableNativeSaveBoundary.Frame(MinecraftServer.class,"method_3723","(ZZZ)Z");
  var bad=new RenewableNativeSaveBoundary.Frame(RenewableNativeSaveBoundaryTest.class,"test","()V");
  need(RenewableNativeSaveBoundary.exactPath(List.of(bad,world,server)));
  need(!RenewableNativeSaveBoundary.exactPath(List.of(world,bad,server)));
  need(!RenewableNativeSaveBoundary.exactPath(List.of(server,world,server)));
  need(!RenewableNativeSaveBoundary.exactPath(List.of(world)));
  need(!RenewableNativeSaveBoundary.exactPath(List.of(new RenewableNativeSaveBoundary.Frame(class_3218.class,"method_14176","()V"),server)));
  var slot="leegrass-moss-seam/bed-01";
  var p=new RenewableNativeSaveBoundary.Pending(slot,1,id(10),id(11),"a".repeat(64),113,"NATIVE_PVW_DEFEAT");
  need(p.exact());
  need(!new RenewableNativeSaveBoundary.Pending(slot,1,id(10),id(11),"a".repeat(64),113,"NATIVE_CAPTURE").exact());
  need(!new RenewableNativeSaveBoundary.Pending(slot,0,id(10),id(11),"a".repeat(64),113,"NATIVE_PVW_DEFEAT").exact());
  need(!new RenewableNativeSaveBoundary.Pending("wrong",1,id(10),id(11),"a".repeat(64),113,"NATIVE_PVW_DEFEAT").exact());
  need(RenewableNativeSaveBoundary.FlushToken.class.getConstructors().length==0);
  need(RenewableNativeSaveBoundary.armPrivate(false,null,null,null)==null);
  need(RenewableNativeSaveBoundary.armPrivate(true,null,null,null)==null);
  try{RenewableNativeSaveBoundary.seal(null,new SecretKeySpec(new byte[32],"HmacSHA256"));throw new AssertionError("fabricated token");}catch(IllegalStateException expected){n++;}
  var scope=new RenewableNativeBattleBridge.Scope(id(1),id(2),RenewableCohort.ARCHIVE,RenewableCohort.POLICY);
  var f=Map.<String,Object>of("slot",slot,"generation",1L,"entity",RenewableBattleReceiptSeal.hex(id(10)),"pokemon",RenewableBattleReceiptSeal.hex(id(11)),"terminal_serial","a".repeat(64),"terminal_tick",113L,"reason","NATIVE_PVW_DEFEAT","saved_tick",120L,"boot",RenewableBattleReceiptSeal.hex(id(3)));
  need(RenewableBattleReceiptSeal.context("NATIVE_SAVE_FLUSH",scope.fields(),f).equals("43e5bdd40ab9c8688285485e86201ee6979b801d344da611bdbf897626e56405"));
  System.out.println(n+" exact save-boundary path/context/refusal fixture cases passed");
 }
}
