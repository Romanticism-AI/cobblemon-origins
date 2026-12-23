package origins.nativeproof;
import java.util.*;
import java.nio.file.Path;
import javax.crypto.SecretKey;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.*;

/** Explicit reviewed dormant descriptors and concrete ORIGIN adapter assembly.
 * No default listener, key generation, legacy writer, gate activation or play. */
public final class CorrectedOriginFactory {
 public static final class Descriptors{
  private final AttachmentType<CorrectedOriginMarker> origin;private final AttachmentType<CorrectedStarterServiceWriter.Mark> starter;private final AttachmentType<FiftyOriginMarker> legacy;
  private Descriptors(AttachmentType<CorrectedOriginMarker> o,AttachmentType<CorrectedStarterServiceWriter.Mark> s,AttachmentType<FiftyOriginMarker> l){origin=o;starter=s;legacy=l;}
  public AttachmentType<CorrectedOriginMarker> origin(){return origin;}public AttachmentType<?> starter(){return starter;}public AttachmentType<?> dormantLegacyOrigin(){return legacy;}
  boolean exact(){return CorrectedOriginNativeSave.descriptor(origin)&&CorrectedStarterServiceWriter.descriptor(starter)&&FiftyOriginNativeSave.descriptor(legacy)&&AttachmentRegistryImpl.get(origin.identifier())==origin&&AttachmentRegistryImpl.get(starter.identifier())==starter&&AttachmentRegistryImpl.get(legacy.identifier())==legacy;}
 }
 public record Keys(SecretKey coordinator,SecretKey observation,SecretKey durable,SecretKey noEffect,SecretKey starterPreview,SecretKey starterCustody,SecretKey paid,SecretKey resume,SecretKey nativeAck,SecretKey workerFrame){boolean distinct(){return ModeCaptureSpawnProof.distinct(coordinator,observation,durable,noEffect,starterPreview,starterCustody,paid,resume,nativeAck,workerFrame);}}
 public static final class Assembly{
  private final CorrectedOriginCompositionUnit unit;private final CorrectedOriginPrivateAdmission admission;private final CorrectedOriginNativeAck ack;private final CorrectedOriginWorkerControl control;
  private Assembly(CorrectedOriginCompositionUnit u,CorrectedOriginPrivateAdmission a,CorrectedOriginNativeAck ack,CorrectedOriginWorkerControl c){unit=u;admission=a;this.ack=ack;control=c;}
  public CorrectedOriginCompositionUnit unit(){return unit;}public CorrectedOriginPrivateAdmission admission(){return admission;}
  /** Explicit main-thread pre-composition native saved clock seed. No actor or gate. */
  public boolean bootstrapClock(){return ack.clock();}
  public boolean bootstrapReady(long now){return control.ready(now);}
  public boolean guardianRoom(CorrectedOriginPrivateAdmission.GuardianRoomSource rooms){return admission.configureGuardianRoom(rooms);}
  /** Explicit off-thread transport pass. No native world mutation here. */
  public int workerPass(Path receipts,Path frame,Path actualWorld)throws Exception{int n=admission.drain(receipts);control.refresh(frame,actualWorld);return n;}
 }
 private static Descriptors registered;
 private CorrectedOriginFactory(){}
 public static synchronized Descriptors registerDormant(boolean requested,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code){
  if(!requested||permit==null||code==null||FabricLoader.getInstance().getEnvironmentType()!=EnvType.SERVER||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedOriginFactory.class)||!code.matchesActualClassOrigin(CorrectedOriginNativeSave.class)||!code.matchesActualClassOrigin(CorrectedStarterServiceWriter.class)||!code.matchesActualClassOrigin(FiftyOriginNativeSave.class))return null;
  if(registered!=null)return registered.exact()?registered:null;
  try{var o=class_2960.method_60654(CorrectedOriginMarker.ID);var st=class_2960.method_60654(CorrectedStarterServiceWriter.ID);var l=class_2960.method_60654(FiftyOriginMarker.ID);if(AttachmentRegistryImpl.get(o)!=null||AttachmentRegistryImpl.get(st)!=null||AttachmentRegistryImpl.get(l)!=null)return null;
   var origin=CorrectedOriginNativeSave.registerWoodlandType(true,permit,code);var starter=CorrectedStarterServiceWriter.registerWoodland(true,permit,code);
   var legacy=AttachmentRegistry.<FiftyOriginMarker>create(l,b->b.persistent(FiftyOriginMarker.CODEC).copyOnDeath());
   var d=new Descriptors(origin,starter,legacy);return d.exact()?(registered=d):null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 public static Assembly candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache coordinator,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,Descriptors types,AttachmentType<?> earned,Keys keys){
  if(!requested||s==null||w==null||fence==null||coordinator==null||permit==null||files==null||code==null||types==null||!types.exact()||keys==null||!keys.distinct()||earned==null||!"origins:fifty_hunt_xp_profile".equals(earned.identifier().toString())||AttachmentRegistryImpl.get(earned.identifier())!=earned||!s.method_18854()||s.method_3788()!=0||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedOriginFactory.class)||!code.matchesActualClassOrigin(CorrectedOriginPrivateAdmission.class)||!code.matchesActualClassOrigin(CorrectedOriginNativeAck.class)||!code.matchesActualClassOrigin(CorrectedOriginWorkerControl.class)||!fence.accepts(s,fence.scope())||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  try{var scope=CorrectedOriginScope.from(permit.scope());if(scope==null||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("ORIGIN") instanceof String adapter))return null;
   var ack=new CorrectedOriginNativeAck(s,w,scope,fence,permit.boot(),keys.nativeAck(),types.origin,types.legacy,earned,types.starter);
   var control=new CorrectedOriginWorkerControl(scope,permit.boot(),Thread.currentThread(),keys.workerFrame());
   var admission=new CorrectedOriginPrivateAdmission(s,w,scope,fence,ack,control,coordinator,code,adapter,keys.coordinator(),keys.paid(),keys.resume());
   var unit=new CorrectedOriginCompositionUnit(permit,files,code,types.origin,types.starter,admission,adapter,keys.coordinator(),keys.observation(),keys.durable(),keys.noEffect(),keys.starterPreview(),keys.starterCustody(),keys.paid());return new Assembly(unit,admission,ack,control);
  }catch(RuntimeException|LinkageError denied){return null;}
 }
}
