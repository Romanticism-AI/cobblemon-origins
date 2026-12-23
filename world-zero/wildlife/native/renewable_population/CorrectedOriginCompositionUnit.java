package origins.nativeproof;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Explicit actual ORIGIN unit. Prepare read-only, attach inert, arm only
 * on exact active zero-client whole-composition token. */
public final class CorrectedOriginCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit{
 public interface Admission extends CorrectedOriginRuntime.Host,CorrectedStarterServiceRuntime.Host{
  @Override default CorrectedOriginNativeAck nativeAck(){return null;}
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,CorrectedOriginScope origin,String adapterHash);
  void joined(MinecraftServer s,class_3222 actor,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact);
  void left(MinecraftServer s,class_3222 actor,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact);
  void pump(MinecraftServer s,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact);
 }
 private record Proof(CorrectedOriginScope scope,String adapter){}
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final AttachmentType<CorrectedOriginMarker> originType;private final AttachmentType<CorrectedStarterServiceWriter.Mark> starterType;private final Admission admission;private final String adapter;
 private final SecretKey common,originObservation,originSave,noEffect,starterPreview,starterCustody,starterPaid;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Token token;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedOriginRuntime origin;private CorrectedStarterServiceRuntime starter;private volatile boolean retired;
 public CorrectedOriginCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,AttachmentType<CorrectedOriginMarker> originType,AttachmentType<CorrectedStarterServiceWriter.Mark> starterType,Admission admission,String adapter,SecretKey common,SecretKey originObservation,SecretKey originSave,SecretKey noEffect,SecretKey starterPreview,SecretKey starterCustody,SecretKey starterPaid){this.permit=permit;this.files=files;this.code=code;this.originType=originType;this.starterType=starterType;this.admission=admission;this.adapter=adapter;this.common=common;this.originObservation=originObservation;this.originSave=originSave;this.noEffect=noEffect;this.starterPreview=starterPreview;this.starterCustody=starterCustody;this.starterPaid=starterPaid;}
 private boolean reviewPin(){return code!=null&&code.fields().get("adapterPins") instanceof Map<?,?> pins&&adapter!=null&&adapter.equals(pins.get("ORIGIN"))&&code.matchesActualClassOrigin(getClass());}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||exact==null||f==null||!f.accepts(s,exact)||admission==null||permit==null||files==null||!reviewPin()||!code.matches(permit)||!CorrectedOriginNativeSave.descriptor(originType)||!CorrectedStarterServiceWriter.descriptor(starterType)||!CorrectedOriginNativeObserver.transformed()||!ModeCaptureSpawnProof.distinct(common,originObservation,originSave,noEffect,starterPreview,starterCustody,starterPaid)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  var sc=CorrectedOriginScope.from(permit.scope());if(sc==null||!exact.world().equals(sc.world())||!exact.deployment().equals(sc.deployment())||!exact.stage().equals(sc.stage())||!exact.geometry().equals(sc.archive())||!exact.packset().equals(sc.packset())||!admission.readOnlyReady(s,w,exact,sc,adapter))return null;
  server=s;world=w;scope=exact;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.ORIGIN,scope,adapter,new Proof(sc,adapter),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!origins.qa.lifecycle.Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence))return false;token=inactive;return true;}
 private boolean current(){return !retired&&token!=null&&token.current(server,scope);}
 private void activate(){
  if(origin!=null&&starter!=null)return;if(!current()||server.method_3788()!=0)throw new IllegalStateException("corrected ORIGIN native initial zero-client activation refused");
  try{
   starter=CorrectedStarterServiceRuntime.candidate(true,server,world,permit,code,files,fence,new CorrectedStarterServiceRuntime.Host(){
    public CorrectedOriginNativeAck nativeAck(){return admission.nativeAck();}
    public boolean currentCorrectedRuntime(class_3218 w,class_3222 a,CorrectedOriginScope sc,long t){return current()&&admission.currentCorrectedRuntime(w,a,sc,t);}
    public boolean noLegacyPaid(class_3218 w,class_3222 a){return current()&&admission.noLegacyPaid(w,a);}
    public boolean independentlySettledField(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p,long t){return current()&&admission.independentlySettledField(w,a,p,t);}
    public CorrectedStarterServiceWriter.Custody exactCustody(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p){return current()?admission.exactCustody(w,a,p):null;}
    public boolean independentlySettledService(class_3218 w,class_3222 a,CorrectedStarterServiceWriter.Proof p,long t){return current()&&admission.independentlySettledService(w,a,p,t);}
    public boolean submitStarterPreflight(byte[] raw,byte[] tag){return current()&&admission.submitStarterPreflight(raw,tag);}
    public boolean submitStarterNative(byte[] a,byte[] b,byte[] c,byte[] d){return !retired&&token.active()&&admission.submitStarterNative(a,b,c,d);}
   },starterType,originType,common,starterPreview,starterCustody,starterPaid);
   origin=CorrectedOriginRuntime.armWithNoEffect(true,server,world,new CorrectedOriginRuntime.Host(){
    public CorrectedOriginNativeAck nativeAck(){return admission.nativeAck();}
    public boolean currentCorrectedRuntime(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,long t){return current()&&admission.currentCorrectedRuntime(s,w,sc,t);}
    public boolean noLegacyOrEarned(MinecraftServer s,class_3218 w,class_3222 a){return current()&&admission.noLegacyOrEarned(s,w,a);}
    public boolean noLegacyOrEarned(class_3218 w,class_3222 a){return current()&&admission.noLegacyOrEarned(w,a);}
    public boolean independentFreshOrigin(MinecraftServer s,class_3218 w,class_3222 a){return current()&&admission.independentFreshOrigin(s,w,a);}
    public boolean settledCurrent(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p,long t){return current()&&admission.settledCurrent(w,a,p,t);}
    public boolean submitObserved(byte[] raw,byte[] tag){return current()&&admission.submitObserved(raw,tag);}
    public boolean submitPaidResume(CorrectedStarterServiceWriter.ResumeProof p){return current()&&admission.submitPaidResume(p);}
    public boolean submitDurable(byte[] raw,byte[] tag){return !retired&&token.active()&&admission.submitDurable(raw,tag);}
    public boolean submitNoEffect(byte[] raw,byte[] tag){return !retired&&token.active()&&admission.submitNoEffect(raw,tag);}
    public boolean settledNoEffect(class_3218 w,CorrectedOriginNativeSave.NoEffectProof p,long t){return current()&&admission.settledNoEffect(w,p,t);}
    public boolean submitPlannedClass(byte[] raw,byte[] tag){return current()&&admission.submitPlannedClass(raw,tag);}
    public boolean submitPlannedRoute(byte[] raw,byte[] tag){return current()&&admission.submitPlannedRoute(raw,tag);}
    public boolean submitPlannedGuardian(byte[] raw,byte[] tag){return current()&&admission.submitPlannedGuardian(raw,tag);}
    public CorrectedOriginRuntime.SignedReserve reservedOrigin(CorrectedOriginNativeObserver.Preflight e,byte[] raw,byte[] tag){return current()?admission.reservedOrigin(e,raw,tag):null;}
    public CorrectedOriginRuntime.SignedReserve startedOrigin(CorrectedOriginNativeObserver.Preflight e,origins.qa.lifecycle.CorrectedOwnerPermit.Plan p){return current()?admission.startedOrigin(e,p):null;}
    public boolean exactPaidFileCurrent(MinecraftServer s,class_3218 w,class_3222 a,CorrectedPaidStarterProof proof){return current()&&starter!=null&&starter.currentPaidExact(a,proof)&&admission.exactPaidFileCurrent(s,w,a,proof);}
    public boolean exactPaidResumeCurrent(MinecraftServer s,class_3218 w,class_3222 a,CorrectedStarterServiceWriter.ResumeProof proof){return current()&&proof!=null&&proof.current(s,w,a)&&admission.exactPaidResumeCurrent(s,w,a,proof);}
    public boolean exactRespawnRealm(MinecraftServer s,class_3218 w,class_3222 a,int realm){return current()&&admission.exactRespawnRealm(s,w,a,realm);}
    public boolean submitStarterInput(CorrectedOriginNativeObserver.ServiceInput p){return current()&&admission.submitStarterInput(p);}
   },fence,permit,files,code,originType,common,originObservation,originSave,noEffect);
   if(origin!=null&&starter!=null&&admission instanceof CorrectedOriginPrivateAdmission h&&!CorrectedStarterServiceInput.bind(server,world,h,origin,starter,token,code))throw new IllegalStateException("reviewed native starter service input mount refused");
   if(origin==null||starter==null)throw new IllegalStateException("corrected native ORIGIN/starter arm refused");
  }catch(Exception|LinkageError refused){if(admission instanceof CorrectedOriginPrivateAdmission h)CorrectedStarterServiceInput.unbind(server,h);if(origin!=null)origin.close();if(starter!=null)starter.close();origin=null;starter=null;throw new IllegalStateException("corrected native ORIGIN arm",refused);}
 }
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token active){return active==token&&current()&&origin!=null&&starter!=null;}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||active!=token||!current())throw new IllegalStateException("wrong active ORIGIN unit");activate();admission.pump(s,origin,starter,token);}
 public void join(MinecraftServer s,class_3222 a,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!activated(active))throw new IllegalStateException("ORIGIN not armed before player join");admission.joined(s,a,origin,starter,token);}
 public void leave(MinecraftServer s,class_3222 a,CorrectedWoodlandRuntimeComposition.Token active){if(s==server&&activated(active))admission.left(s,a,origin,starter,token);}
 public CorrectedOriginRuntime runtime(CorrectedWoodlandRuntimeComposition.Token exact){return activated(exact)?origin:null;}
 public CorrectedStarterServiceRuntime starter(CorrectedWoodlandRuntimeComposition.Token exact){return activated(exact)?starter:null;}
 public void retire(){if(retired)return;retired=true;if(admission instanceof CorrectedOriginPrivateAdmission h&&server!=null){CorrectedStarterServiceInput.unbind(server,h);h.retireGuardian();CorrectedOriginGateAuthority.disarm(server);}if(server!=null&&server.method_18854()){if(origin!=null)origin.close();if(starter!=null)starter.close();}origin=null;starter=null;}
}
