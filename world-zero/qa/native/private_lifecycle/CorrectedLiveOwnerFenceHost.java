package origins.qa.lifecycle;
import java.util.*;
import java.net.InetSocketAddress;
import com.cobblemon.mod.common.battles.BattleRegistry;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;

/** Actual Woodland deployment and actor reads, joined with the independent
 * coordinator's worker-published durable frame. Inert until separately signed
 * owner-fence activation and explicit composition installation. */
public final class CorrectedLiveOwnerFenceHost implements CorrectedNativeOwnerFence.Host {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence.Scope scope;
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;
 private final CorrectedOwnerCoordinatorCache cache;private final String operatorPin;private final Thread nativeThread;private boolean recovered;
 private CorrectedLiveOwnerFenceHost(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope sc,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c,CorrectedOwnerCoordinatorCache cache,String pin){server=s;world=w;scope=sc;permit=p;files=f;code=c;this.cache=cache;operatorPin=pin;nativeThread=Thread.currentThread();}
 public static CorrectedLiveOwnerFenceHost candidate(boolean explicitlyRequested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope sc,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c,CorrectedOwnerCoordinatorCache cache,String independentlyProvisionedActivationKeySha){
  if(!explicitlyRequested||s==null||w==null||sc==null||!sc.valid()||p==null||f==null||c==null||cache==null||!CorrectedOwnerPermit.hash(independentlyProvisionedActivationKeySha)||!s.method_18854()||s.method_3788()!=0||!cache.exact(sc,p.boot(),Thread.currentThread())||!cache.ready())return null;
  var h=new CorrectedLiveOwnerFenceHost(s,w,sc,p,f,c,cache,independentlyProvisionedActivationKeySha);
  return h.exactDeployment(s,w,sc)?h:null;
 }
 @Override public String activationPublicKeySha(CorrectedNativeOwnerFence.Scope exact){return scope.equals(exact)?operatorPin:null;}
 @Override public boolean exactDeployment(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact){
  try{
   var ps=permit.scope();
   return Thread.currentThread()==nativeThread&&s==server&&w==world&&scope.equals(exact)&&ps.exact()&&ps.world().equals(exact.world())&&ps.deployment().equals(exact.deployment())&&ps.reviewStage().equals(exact.stage())&&ps.geometry().equals(exact.geometry())&&ps.providerPackset().equals(exact.packset())&&permit.candidateRuntimeSha().equals(exact.runtime())&&code.matches(permit)&&code.matchesActualClassOrigin(CorrectedLiveOwnerFenceHost.class)&&code.matchesActualClassOrigin(CorrectedNativeOwnerFence.class)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit);
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 public static boolean authenticatedNative(MinecraftServer s,class_3218 w,class_3222 p){
  try{
   if(!(s instanceof class_3176)||w==null||p==null||!s.method_18854()||!s.method_3860()||!s.method_3828()||!s.method_43500()||s.method_3724()||w.method_8503()!=s||s.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5805()||p.method_31481()||p.field_13974.method_14257()!=class_1934.field_9216||p.field_13987==null||p.field_13987.method_32311()!=p)return false;
   var ss=p.method_45163();if(ss==null||ss.method_51466()||ss.comp_1085()==null||ss.comp_1085().equals(new UUID(0,0)))return false;
   var field=class_8609.class.getDeclaredField("field_45013");if(!field.trySetAccessible())return false;var conn=(class_2535)field.get(p.field_13987);
   if(conn==null||!conn.method_10758()||!conn.method_10771()||conn.method_10756())return false;
   var profile=p.method_7334();var mgr=s.method_3760();
   return profile!=null&&p.method_5667().equals(profile.getId())&&mgr.method_14602(p.method_5667())==p&&mgr.method_14587(profile)&&!mgr.method_14569(profile)&&conn.method_10755() instanceof InetSocketAddress peer&&peer.getAddress()!=null&&peer.getAddress().isLoopbackAddress();
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return false;}
 }
 @Override public boolean originalAuthenticated(MinecraftServer s,class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan){
  return recovered&&exactDeployment(s,w,scope)&&plan!=null&&plan.valid()&&authenticatedNative(s,w,p)&&plan.owner().equals(p.method_5667())&&plan.session().equals(p.method_45163().comp_1085())&&(cache.active(plan,"RESERVED")||cache.active(plan,"STARTED"));
 }
 @Override public boolean safeToFreeze(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan){
  try{return originalAuthenticated(server,w,p,plan)&&cache.active(plan,"RESERVED")&&!cache.deathHeld(plan.owner())&&p.method_24828()&&!p.method_5765()&&!p.method_5799()&&p.method_5854()==null&&!p.method_6115()&&p.field_7512==p.field_7498&&p.field_7512.method_34255().method_7960()&&BattleRegistry.getBattleByParticipatingPlayer(p)==null&&!origins.equipment.CorrectedGearDeathRetention.frozen(p);}
  catch(RuntimeException|LinkageError refused){return false;}
 }
 @Override public boolean exactPaidThrowInput(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,int selected,String unit){
  try{return originalAuthenticated(server,w,p,plan)&&cache.active(plan,"STARTED")&&"CAPTURE_STOCK".equals(plan.lane())&&w.method_8510()>=plan.observed()&&w.method_8510()<=plan.expires()&&CorrectedCaptureNativeObserver.paidUsePlanExact(p,plan,selected,unit);}
  catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactPaidReturnPickup(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,class_1542 object,String unit){
  try{return originalAuthenticated(server,w,p,plan)&&cache.active(plan,"STARTED")&&"CAPTURE_STOCK".equals(plan.lane())&&w.method_8510()>=plan.observed()&&w.method_8510()<=plan.expires()&&CorrectedCaptureNativeObserver.paidReturnPlanExact(object,p,plan,unit);}
  catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean durableRecovered(CorrectedOwnerPermit.Permit p){return Thread.currentThread()==nativeThread&&cache.active(p);}
 @Override public boolean durableReleased(CorrectedOwnerPermit.Permit p){return Thread.currentThread()==nativeThread&&cache.released(p);}
 public boolean recovered(){return recovered;}
 /** Boot recovery mandatory before accepting clients. Does not unlock any
  * failure or pretend that recovered STARTED can receive a new write token. */
 public boolean recoverBeforeClients(CorrectedNativeOwnerFence fence){
  if(recovered||!exactDeployment(server,world,scope)||server.method_3788()!=0||!cache.recoverAll(fence))return false;recovered=true;return true;
 }
}
