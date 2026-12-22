package origins.nativeproof;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Explicit optional corrected capture owned marker lane. It must be wired
 * alongside the actual durable worker and source mark check, never alone. */
public final class CorrectedCaptureCustodyUnit {
 public interface Admission {
  boolean readOnlyReady(CorrectedNativeOwnerFence.Scope exact,String markerPermitPin,String clearStorePin,String savedAckPin);
  boolean exactCurrent(CorrectedCaptureCustodyClear.Permit permit,class_3218 world,class_3222 actor,long tick);
  void uncertain(CorrectedCaptureCustodyClear.Permit permit);
 }
 private final SecretKey permit,store,saved;private final String permitPin,storePin,savedPin;private final Admission admission;private final CorrectedCaptureNativeReceiptQueue receipts;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedWoodlandRuntimeComposition.Token active;
 public CorrectedCaptureCustodyUnit(boolean explicit,SecretKey permit,SecretKey store,SecretKey saved,String permitPin,String storePin,String savedPin,Admission admission,CorrectedCaptureNativeReceiptQueue receipts)throws Exception{
  if(!explicit||!ModeCaptureSpawnProof.distinct(permit,store,saved)||!ModeCaptureSpawnProof.serial(permit.getEncoded()).equals(permitPin)||!ModeCaptureSpawnProof.serial(store.getEncoded()).equals(storePin)||!ModeCaptureSpawnProof.serial(saved.getEncoded()).equals(savedPin)||admission==null||receipts==null||!receipts.custodyClearReady(storePin))throw new IllegalArgumentException("explicit independently signed actual native custody-clear source required");
  this.permit=permit;this.store=store;this.saved=saved;this.permitPin=permitPin;this.storePin=storePin;this.savedPin=savedPin;this.admission=admission;this.receipts=receipts;
 }
 public boolean prepare(CorrectedNativeOwnerFence.Scope exact,CorrectedCaptureNativeReceiptQueue same){return active==null&&same==receipts&&exact!=null&&exact.valid()&&receipts.custodyClearReady(storePin)&&admission.readOnlyReady(exact,permitPin,storePin,savedPin);}
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedWoodlandRuntimeComposition.Token token){
  if(!prepare(exact,receipts)||s==null||w==null||token==null||!token.current(s,exact)||s.method_3788()!=0)return false;server=s;world=w;scope=exact;active=token;return true;
 }
 public boolean current(){return active!=null&&active.current(server,scope)&&receipts.custodyClearReady(storePin)&&admission.readOnlyReady(scope,permitPin,storePin,savedPin);}
 public boolean clear(CorrectedWoodlandRuntimeComposition.Token same,CorrectedCaptureCustodyClear.Permit q,CorrectedOrdinarySiteCatalog.Site site,class_3222 p){
  if(same!=active||!current()||q==null||q.seat()==null||!q.seat().scope().world().equals(scope.world())||!q.seat().scope().deployment().equals(scope.deployment()))return false;
  return CorrectedCaptureCustodyClear.clear(q,site,world,p,permit,store,new CorrectedCaptureCustodyClear.Host(){
   public boolean current(CorrectedCaptureCustodyClear.Permit v,class_3218 w,class_3222 actor,long tick){return CorrectedCaptureCustodyUnit.this.current()&&w==world&&admission.exactCurrent(v,w,actor,tick);}
   public void completed(CorrectedCaptureCustodyClear.Token v){if(!receipts.clearStore(v))throw new IllegalStateException("actual native clear store transport failed");}
   public void uncertain(CorrectedCaptureCustodyClear.Permit v){admission.uncertain(v);}
  });
 }
 public boolean acknowledge(CorrectedWoodlandRuntimeComposition.Token same,CorrectedCaptureCustodyClear.Ack ack){return same==active&&current()&&CorrectedCaptureCustodyClear.forget(ack,world.method_8510(),saved);}
 public void retire(){active=null;}
}
