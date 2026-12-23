package origins.nativeproof;
import java.util.*;
import java.nio.file.Path;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
public final class CorrectedPrivateBootHostsTest{
 static void need(boolean x){if(!x)throw new AssertionError("private boot host preparation");}
 static SecretKeySpec key(int v){byte[] b=new byte[32];Arrays.fill(b,(byte)v);return new SecretKeySpec(b,"HmacSHA256");}
 public static void main(String[] args){
  var f=new CorrectedPrivateBootHosts.UnitFactory(){
   public Map<CorrectedWoodlandRuntimeComposition.Kind,Object> prepareOffThread(CorrectedPrivateBootHosts.Preparation p){throw new AssertionError("not scheduled by detached candidate");}
   public CorrectedWoodlandRuntimeComposition.Unit bindNative(CorrectedWoodlandRuntimeComposition.Kind k,MinecraftServer s,class_3218 w,CorrectedPrivateBootHosts.Preparation p,Object own,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence,Map<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit> dependencies){throw new AssertionError("detached no native unit");}
   public void retired(CorrectedPrivateBootHosts.Preparation p,Map<CorrectedWoodlandRuntimeComposition.Kind,Object> x){}
  };
  var path=Path.of("/tmp/independent-owner-cache-frame");var one="1".repeat(64);var two="2".repeat(64);
  need(CorrectedPrivateBootHosts.candidate(false,path,one,two,key(1),key(2),f)==null);
  need(CorrectedPrivateBootHosts.candidate(true,path,one,one,key(1),key(2),f)==null);
  need(CorrectedPrivateBootHosts.candidate(true,path,one,two,key(1),key(1),f)==null);
  need(CorrectedPrivateBootHosts.candidate(true,Path.of("relative"),one,two,key(1),key(2),f)==null);
  var h=CorrectedPrivateBootHosts.candidate(true,path,one,two,key(1),key(2),f);need(h!=null&&!h.prepareNativeRequest(null,null,null)&&!h.readyToInstall(null)&&h.coordinatorKey(null)==null);h.close();
  var m=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,Object>(CorrectedWoodlandRuntimeComposition.Kind.class);for(var k:CorrectedWoodlandRuntimeComposition.Kind.values())m.put(k,new Object());need(CorrectedPrivateBootHosts.complete(m));m.put(CorrectedWoodlandRuntimeComposition.Kind.ORIGIN,m.get(CorrectedWoodlandRuntimeComposition.Kind.CAPTURE));need(!CorrectedPrivateBootHosts.complete(m));m.remove(CorrectedWoodlandRuntimeComposition.Kind.POPULATION);need(!CorrectedPrivateBootHosts.complete(m));
  System.out.println("PASS eight exact private boot host preparation, independent key and complete roster checks; no native mount");
 }
}
