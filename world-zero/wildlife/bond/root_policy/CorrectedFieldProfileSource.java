package origins.partybond.root;

import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;

/** Joins a real current selected F041, sealed corrected class profile,
 * authenticated online native connection, owner fence, and separately verified
 * durable regional projection. Does not grant field mode or reuse capture
 * stock, reservation, battle, terminal, or any reward proof.
 */
final class CorrectedFieldProfileSource implements CorrectedFieldCombatMailbox.ProfileSource {
 interface RegionalSource {
  boolean current(CorrectedOriginScope scope,UUID boot,long now);
  /** Opaque signed read-only identity/profile and regional proof; no action permission. */
  CorrectedCaptureActorGate projection(CorrectedOriginScope scope,UUID boot,UUID actor,long now);
 }
 /** Existing corrected general character/milestone custody published in the
  * capture worker bundle is read only here. Field retains its own independent
  * slot, actor/lead claim, scheduling, write receipts and terminal authority. */
 static RegionalSource cachedProjection(CorrectedCaptureWorkerBundle.Reader reader){
  Objects.requireNonNull(reader);return new RegionalSource(){
   public boolean current(CorrectedOriginScope scope,UUID boot,long now){var b=reader.current(now);return b!=null&&b.current(scope,boot,now);}
   public CorrectedCaptureActorGate projection(CorrectedOriginScope scope,UUID boot,UUID actor,long now){var b=reader.current(now);return b!=null&&b.current(scope,boot,now)?b.actorGate(actor):null;}
  };
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final UUID boot;private final CorrectedNativeOwnerFence fence;private final CorrectedCombatGameplayHost gameplay;private final RegionalSource regional;
 private final Thread game;private final String runtime;private final boolean classMode,multiMode,supportMode;
 CorrectedFieldProfileSource(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,CorrectedCombatGameplayHost gameplay,RegionalSource regional,String runtime){
  this(explicit,s,w,scope,boot,fence,gameplay,regional,runtime,false);
 }
 CorrectedFieldProfileSource(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,CorrectedCombatGameplayHost gameplay,RegionalSource regional,String runtime,boolean classMode){this(explicit,s,w,scope,boot,fence,gameplay,regional,runtime,classMode,false);}
 CorrectedFieldProfileSource(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,CorrectedCombatGameplayHost gameplay,RegionalSource regional,String runtime,boolean classMode,boolean multiMode){this(explicit,s,w,scope,boot,fence,gameplay,regional,runtime,classMode,multiMode,false);}
 CorrectedFieldProfileSource(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,CorrectedCombatGameplayHost gameplay,RegionalSource regional,String runtime,boolean classMode,boolean multiMode,boolean supportMode){
  this.classMode=classMode;this.multiMode=multiMode;this.supportMode=supportMode;if((multiMode||supportMode)&&!classMode||multiMode&&supportMode)throw new IllegalArgumentException("V3 class-only mode");
  if(!explicit||s==null||w==null||scope==null||!scope.exact()||boot==null||boot.equals(new UUID(0,0))||boot.equals(scope.world())||boot.equals(scope.deployment())||fence==null||gameplay==null||regional==null||runtime==null||!runtime.matches("[a-f0-9]{64}")||!s.method_18854()||w.method_8503()!=s||!scopeMatches(scope,fence.scope(),runtime))throw new IllegalArgumentException("exact active field profile source required");
  server=s;world=w;this.scope=scope;this.boot=boot;this.fence=fence;this.gameplay=gameplay;this.regional=regional;game=Thread.currentThread();this.runtime=runtime;
 }
 static boolean scopeMatches(CorrectedOriginScope scope,CorrectedNativeOwnerFence.Scope fence,String runtime){return scope!=null&&fence!=null&&scope.exact()&&fence.valid()&&scope.world().equals(fence.world())&&scope.deployment().equals(fence.deployment())&&scope.archive().equals(fence.geometry())&&scope.stage().equals(fence.stage())&&scope.packset().equals(fence.packset())&&Objects.equals(runtime,fence.runtime());}
 @Override public boolean current(CorrectedOriginScope sc,long now){
  try{return Thread.currentThread()==game&&scope.equals(sc)&&scopeMatches(sc,fence.scope(),runtime)&&server.method_18854()&&world.method_8503()==server&&world.method_8510()==now&&Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence)&&regional.current(scope,boot,now);}
  catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public CorrectedFieldCombatHost.ActorGate actor(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,long now){
  try{
   if(!current(sc,now)||site==null||(supportMode?CorrectedSupportFieldCatalog.root(site.slot())==null:multiMode?!CorrectedClassFieldV3Catalog.reviewedSlot(site.slot()):!CorrectedFieldCombatHost.SLOT.equals(site.slot())||!site.realm().equals("Articuno"))||p==null||fence.frozen(p.method_5667())||!CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p))return null;
   int t=server.method_3780();var root=supportMode?CorrectedSupportFieldCatalog.root(site.slot()):null;var a=supportMode?gameplay.supportFieldAdmission(world,p,t,root):classMode?gameplay.classFieldAdmission(world,p,t):gameplay.fieldAdmission(world,p,t);if(a==null||!a.profile().correctedSelected()||(supportMode?a.profile().role()!=root.role():classMode?a.profile().role()<1||a.profile().role()>4:a.profile().role()!=6)||a.profile().level()<(multiMode||supportMode?site.level():3)||a.profile().level()>10||!a.profile().account().equals(p.method_5667())||!scope.fields().equals(a.profile().fields().get("scope"))||!p.method_45163().comp_1085().toString().replace("-","").equals(a.profile().fields().get("session"))||!(a.profile().fields().get("observed") instanceof Number observed)||observed.longValue()!=now||!a.profile().nativeProfileSha().equals(a.profile().fields().get("nativeProfileSha")))return null;
   var grant=regional.projection(sc,boot,p.method_5667(),now);if(grant==null||!grant.actor().equals(p.method_5667())||!grant.session().equals(p.method_45163().comp_1085()))return null;
   var profile=new CorrectedCaptureActorGate.Profile(a.profile(),a.session(),a.life(),a.combatProfile(),a.room());
   var q=grant.gate(sc,server,world,p,profile,site,now);
   if(q==null||q.characterLevel()!=a.profile().level()||!q.profileProofSha().equals(a.profile().nativeProfileSha())||!a.same(supportMode?gameplay.supportFieldAdmission(world,p,t,root):classMode?gameplay.classFieldAdmission(world,p,t):gameplay.fieldAdmission(world,p,t))||!CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p)||fence.frozen(p.method_5667())||!current(sc,now))return null;
   var fresh=regional.projection(sc,boot,p.method_5667(),now);if(fresh==null||!grant.wireSha().equals(fresh.wireSha()))return null;
   return new CorrectedFieldCombatHost.ActorGate(a.specimen(),q.characterLevel(),q.regionalMilestoneLevel(),q.profileProofSha(),q.authProofSha(),q.regionalProofSha(),classMode?a.profile().role():0,root==null?null:root.family(),root==null?null:root.species(),root==null?null:root.affinity());
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 @Override public boolean stillActor(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,CorrectedFieldCombatHost.ActorGate original,CorrectedFieldCombatHost.ActorGate current,long now){
  // Exact immutable native profile and regional lineage must stay unchanged.
  // The independent cached projection refreshes its bounded clock, not the proof identities.
  return original!=null&&current!=null&&original.equals(current)&&current.equals(actor(sc,site,p,now));
 }
}
