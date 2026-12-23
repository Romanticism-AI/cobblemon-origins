package origins.partybond.root;

import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PrivateNativeCombatInputGate.*;

/** OFF composition candidate: one concrete accepted command and phase authority per admitted native connection.
 * The independent production source must supply signed profiles, retained active Bond, exact typed effect controllers
 * and verified roster readiness. Supplying only a catalog or synthetic entity does not activate this host.
 */
final class CorrectedCombatGameplayHost implements CorrectedCombatBondCompositionUnit.Admission {
 interface Source extends CorrectedNativeBondFactories.Ports,CorrectedClassControllerRoster.Ports {
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter);
  boolean nativeRosterReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,Set<Skill> bond,Set<ClassSkill> classes);
  CorrectedCombatBondCompositionUnit.Binding current(class_3218 w,class_3222 p,int tick);
  default origins.nativeproof.CorrectedCaptureActorGate.Profile retainedAffinityProfile(class_3218 w,class_3222 p,int t,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){return null;}
  default boolean exactEquipment(origins.equipment.CorrectedEquipmentCompositionUnit expected){return false;}
  /** Retire per-owner old exact native effect controllers, without mutating the selected specimen. */
  void bondChanged(class_3218 w,class_3222 p,int t);
  /** Retire all old gate-bound controllers on a character profile/room rebind; retain server admission. */
  void scopeChanged(class_3218 w,class_3222 p,int t);
  void left(class_3218 w,class_3222 p);
  default boolean attachToken(origins.nativeproof.CorrectedWoodlandRuntimeComposition.Token token){return true;}
  default boolean tick(class_3218 w,int t){return true;}
  default void retireSource(){}
  default NativeCorrectedPidgeyQuickAttack pidgeyDirectController(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,int tick){return null;}
 }
 private record Seat(class_3222 actor,Object connection,CorrectedCombatCommandAuthority commands,CorrectedNativeBondSelection selection) {}
 private final Source source;private final CorrectedCombatRoster bonds;private final CorrectedClassControllerRoster classes;private final RootBondPolicy catalog;private final CorrectedBondDeck deck;private final CorrectedCombatBaseCurve base;
 private final HashMap<UUID,Seat> seats=new HashMap<>();
 private record Detached(class_3222 actor,Object connection,int tick,CorrectedNativeBondSelection selection){}
 private final Map<UUID,Detached> rebinds=new HashMap<>();
 private record FieldController(PrivateNativeCombatInputGate gate,NativeCorrectedDuskullGaze controller){}
 private final Map<UUID,FieldController> fieldControllers=new HashMap<>();
 private record PidgeyController(PrivateNativeCombatInputGate gate,NativeCorrectedPidgeyQuickAttack controller){}
 private final Map<UUID,PidgeyController> pidgeyControllers=new HashMap<>();
 private CorrectedDuskullFieldSource.Prepared fieldPrepared;
 boolean bindFieldEffects(CorrectedDuskullFieldSource.Prepared prepared,UUID deploymentWorld){
  if(fieldPrepared!=null||prepared==null||!prepared.currentThread()||!Objects.equals(prepared.world(),deploymentWorld)||!prepared.sameRoots(catalog)||!base.policySha().equals(CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN)||!bonds.supports(Skill.CORRECTED_DUSKULL_GAZE)||!seats.isEmpty()||!rebinds.isEmpty())return false;
  fieldPrepared=prepared;return true;
 }
 private void retireField(UUID owner){var f=fieldControllers.remove(owner);if(f!=null)f.controller.revoke();var p=pidgeyControllers.remove(owner);if(p!=null)p.controller.revoke();}

 CorrectedCombatGameplayHost(Source independentlyTrusted,RootBondPolicy catalog,CorrectedBondDeck deck,CorrectedCombatBaseCurve base,Set<Skill> signedBond,Set<ClassSkill> signedClasses){
  source=Objects.requireNonNull(independentlyTrusted);this.catalog=Objects.requireNonNull(catalog);this.deck=Objects.requireNonNull(deck);this.base=Objects.requireNonNull(base);bonds=CorrectedCombatRoster.exact(catalog,CorrectedNativeBondFactories.explicit(source,signedBond),signedBond);classes=new CorrectedClassControllerRoster(source,signedClasses);
  // Explicit class-only preparation is valid; never auto-enable missing Bond factories.
 }
 boolean attachToken(origins.nativeproof.CorrectedWoodlandRuntimeComposition.Token token){return source.attachToken(token);}
 boolean tickSource(class_3218 w,int t){return source.tick(w,t);}
 void retireSource(){source.retireSource();}
 private boolean live(class_3218 w,class_3222 p,int t){if(w==null||p==null)return false;var s=w.method_8503();return s!=null&&s.method_18854()&&s.method_3780()==t&&p.method_37908()==w&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&s.method_3760().method_14602(p.method_5667())==p;}
 private Seat exact(class_3218 w,class_3222 p,int t){if(!live(w,p,t))return null;var x=seats.get(p.method_5667());return x!=null&&x.actor==p&&x.connection==p.field_13987?x:null;}
 public boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter){return source.readOnlyReady(s,w,scope,adapter)&&nativeRosterReady(s,w,scope);}
 public boolean nativeRosterReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope){return s!=null&&w!=null&&scope!=null&&s.method_18854()&&w.method_8503()==s&&source.nativeRosterReady(s,w,scope,bonds.wired(),classes.expected());}
 public CorrectedCombatBondCompositionUnit.Binding current(class_3218 w,class_3222 p,int tick){return live(w,p,tick)?source.current(w,p,tick):null;}
 public Authority gateAuthority(class_3218 w,class_3222 p){if(w==null||p==null||!live(w,p,w.method_8503().method_3780())||seats.containsKey(p.method_5667()))return null;
  int t=w.method_8503().method_3780();if(current(w,p,t)==null)return null;
  var detached=rebinds.remove(p.method_5667());if(detached!=null&&(detached.actor!=p||detached.connection!=p.field_13987||detached.tick!=t)){detached.selection.retire();detached=null;}
  var selection=detached!=null?detached.selection:new CorrectedNativeBondSelection(w.method_8503(),w,p,catalog,deck,this::current);
  var context=new CorrectedCombatCommandAuthority.Context(){
   public Scope bond(MinecraftServer s,class_3218 q,class_3222 a,int tick){return q==w&&a==p&&exact(w,p,tick)!=null?selection.scope(tick):null;}
   public ClassScope clazz(MinecraftServer s,class_3218 q,class_3222 a,int tick){if(q!=w||a!=p||exact(w,p,tick)==null)return null;var b=current(q,a,tick);return b==null?null:new ClassScope(b.session(),b.life(),b.combatProfile(),b.room(),b.profile());}};
  var authority=new CorrectedCombatCommandAuthority(w.method_8503(),w,p,context,bonds);seats.put(p.method_5667(),new Seat(p,p.field_13987,authority,selection));return authority;
 }
 /** Exact selected native Guardian Duskull from the already retained gameplay lease.
  * Read only; never derives a second Bond or admits a player on its own. */
 CorrectedRootBondEligibility.Admission fieldAdmission(class_3218 w,class_3222 p,int t){
  var x=exact(w,p,t);if(x==null)return null;var a=x.selection.admission(t);var b=x.selection.scope(t);
  if(a==null||b==null||a.profile().role()!=6||!"F041".equals(b.family())||b.role()!=Role.GUARDIAN||!a.specimen().equals(b.specimen())||!(a.affinity() instanceof CorrectedBondDeck.Affinity affinity)||!affinity.valid()||!"ghost".equals(affinity.name()))return null;
  var fresh=x.selection.admission(t);return a.same(fresh)?fresh:null;
 }
 CorrectedRootBondEligibility.Admission classFieldAdmission(class_3218 w,class_3222 p,int t){
  var x=exact(w,p,t);if(x==null)return null;var a=x.selection.admission(t);var b=x.selection.scope(t);
  if(a==null||b==null||a.profile().role()<1||a.profile().role()>4||b.role()!=CorrectedRootBondEligibility.role(a.profile().role())||!a.specimen().equals(b.specimen())||!(a.affinity() instanceof CorrectedBondDeck.Affinity affinity)||!affinity.valid())return null;
  var fresh=x.selection.admission(t);return a.same(fresh)?fresh:null;
 }
 boolean exactEquipment(origins.equipment.CorrectedEquipmentCompositionUnit expected){return expected!=null&&source.exactEquipment(expected);}
 CorrectedRootBondEligibility.Admission supportFieldAdmission(class_3218 w,class_3222 p,int t,origins.nativeproof.CorrectedSupportFieldCatalog.Root expected){
  var x=exact(w,p,t);if(x==null||expected==null)return null;var a=x.selection.admission(t);var b=x.selection.scope(t);
  if(a==null||b==null||a.profile().role()!=expected.role()||b.role()!=CorrectedRootBondEligibility.role(a.profile().role())||!expected.family().equals(b.family())&&!("F074".equals(expected.family())&&"F74".equals(b.family()))||!a.specimen().equals(b.specimen())||!(a.affinity() instanceof CorrectedBondDeck.Affinity affinity)||!affinity.valid()||!expected.affinity().equals(affinity.name()))return null;
  var fresh=x.selection.admission(t);return a.same(fresh)?fresh:null;
 }
 origins.nativeproof.CorrectedCaptureActorGate.Profile retainedAffinityProfile(class_3218 w,class_3222 p,int t,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){return source.retainedAffinityProfile(w,p,t,plan,write);}
 public CorrectedRootBondEligibility.Authority bondAuthority(class_3218 w,class_3222 p){return (s,q,a,t)->{var x=exact(w,p,t);return q==w&&a==p&&x!=null?x.selection.admission(t):null;};}
 public boolean bindClass(class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding profile,PrivateNativeCombatInputGate gate,int t){var x=exact(w,p,t);return x!=null&&profile!=null&&profile.same(current(w,p,t))&&x.commands.bind(gate,t)&&x.selection.bind(gate,t)&&gate.bindBase(base,t)&&classes.bind(w.method_8503(),w,p,profile,gate,x.commands.classAuthority(),t);}
 private NativeCorrectedPidgeyQuickAttack pidgey(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){
  var selected=gate.selectedBond(t);if(exact(w,p,t)==null||selected==null||!gate.fieldV2(t)||selected.role()!=Role.HUNTER||!"F004".equals(selected.family())||!bonds.supports(Skill.CORRECTED_PIDGEY_QUICK_ATTACK))return null;
  var existing=pidgeyControllers.get(p.method_5667());if(existing!=null&&(existing.gate!=gate||!existing.controller.boundTo(w.method_8503(),w,p))){pidgeyControllers.remove(p.method_5667());existing.controller.revoke();existing=null;}
  if(existing==null){var c=original==null?source.pidgeyDirectController(w,p,gate,t):source.get(NativeCorrectedPidgeyQuickAttack.class,Skill.CORRECTED_PIDGEY_QUICK_ATTACK,w.method_8503(),w,p,gate,original,t);
   if(c==null||!c.boundTo(w.method_8503(),w,p))return null;existing=new PidgeyController(gate,c);pidgeyControllers.put(p.method_5667(),existing);}
  return existing.controller;
 }
 void nativeHunterHit(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,ClassCue cue,int t){
  if(exact(w,p,t)==null||gate==null)return;var witness=gate.takeNativeHunterHit(cue,t);if(witness==null)return;var c=pidgey(w,p,gate,null,t);if(c!=null)c.observeNativeAim(witness,t);
 }
 public Handler bondHandler(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,CorrectedCombatBondCompositionUnit.NativeCommand original,Skill skill,int t){
  if(exact(w,p,t)==null)return null;var s=w.method_8503();Handler h;
  if(NativeSupportFieldActionWitness.Ability.of(skill)!=null&&origins.nativeproof.CorrectedFieldCombatHost.supportRoot(s,p,t)!=null){
   if(!bonds.supports(skill))return null;var c=source.get(NativeSupportBondFieldStrike.class,skill,s,w,p,gate,original,t);if(c==null)return null;h=PrivateNativeCombatInputGate.supportFieldStrike(s,w,p,c,skill);
  }else if(skill==Skill.CORRECTED_DUSKULL_GAZE&&origins.nativeproof.CorrectedFieldCombatHost.room(s,p,t)!=null){
   if(fieldPrepared==null||!fieldPrepared.currentThread()||fieldAdmission(w,p,t)==null||!bonds.supports(skill)||!gate.fieldV2(t))return null;
   var f=fieldControllers.get(p.method_5667());if(f!=null&&(f.gate!=gate||!f.controller.boundTo(s,w,p))){retireField(p.method_5667());f=null;}
   if(f==null){var c=CorrectedDuskullFieldSource.candidatePrepared(s,w,p,gate,fieldPrepared,t);if(c==null)return null;f=new FieldController(gate,c);fieldControllers.put(p.method_5667(),f);}
   h=PrivateNativeCombatInputGate.correctedDuskull(s,w,p,f.controller,NativeCorrectedDuskullGaze.Ability.GAZE);
  }else if(skill==Skill.CORRECTED_PIDGEY_QUICK_ATTACK){var c=pidgey(w,p,gate,original,t);if(c==null)return null;h=PrivateNativeCombatInputGate.correctedPidgeyQuick(s,w,p,c);}
  else h=bonds.resolve(s,w,p,gate,original,skill,t);
  return h!=null&&gate.prepareController(h,t)?h:null;
 }
 public boolean showSkills(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){
  var x=exact(w,p,t);var b=current(w,p,t);if(x==null||b==null||gate==null||!gate.boundTo(w.method_8503(),w,p)||original==null||original.actor()!=p||original.tick()!=t||original.saved()!=w.method_8510()||!original.action().equals("skills")||!original.direction().equals("none")||!CorrectedCombatBondCompositionUnit.exactOriginal(original))return false;
  return CorrectedCombatMenu.send(p,b.profile().role(),b.profile().level(),x.selection,gate.selectedBond(t),bonds,t);
 }
 public String selectBond(class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){
  var x=exact(w,p,t);if(x==null||original==null||original.actor()!=p||original.tick()!=t||original.saved()!=w.method_8510()||!original.direction().equals("none")||!CorrectedCombatBondCompositionUnit.exactOriginal(original))return null;
  String action=original.action();CorrectedNativeBondSelection.Result result;
  if(action.equals("bond_clear"))result=x.selection.clear(t);
  else if(action.matches("bond_slot_[1-6]"))result=x.selection.select(action.charAt(action.length()-1)-'1',t);
  else return null;
  if(result==CorrectedNativeBondSelection.Result.REFUSED)return null;
  if(result==CorrectedNativeBondSelection.Result.CHANGED){retireField(p.method_5667());source.bondChanged(w,p,t);}
  return x.selection.label(t);
 }
 public boolean acceptedOriginal(class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){var x=exact(w,p,t);return x!=null&&x.commands.acceptOriginal(original,t);}
 public boolean phaseArm(class_3218 w,class_3222 p,Cue bond,ClassCue clazz,Phase phase,int t){var x=exact(w,p,t);return x!=null&&x.commands.arm(bond,clazz,phase,t);}
 public boolean phaseSettled(class_3218 w,class_3222 p,Cue bond,ClassCue clazz,Phase phase,int t,Phase next,int due){var x=exact(w,p,t);return x!=null&&x.commands.settled(bond,clazz,phase,t,next,due);}
 public void abandonOriginal(class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){var x=exact(w,p,t);if(x!=null)x.commands.abandonOriginal(original);}
 public void reap(class_3218 w,class_3222 p,int t){var x=exact(w,p,t);if(x!=null)x.commands.reap(t);}
 public boolean detachForRebind(class_3218 w,class_3222 p,int t){
  var x=exact(w,p,t);if(x==null||!x.selection.detach(t))return false;
  seats.remove(p.method_5667());x.commands.retire();retireField(p.method_5667());
  var old=rebinds.put(p.method_5667(),new Detached(p,p.field_13987,t,x.selection));if(old!=null)old.selection.retire();
  try{source.scopeChanged(w,p,t);return true;}catch(RuntimeException|LinkageError ex){rebinds.remove(p.method_5667());x.selection.retire();seats.put(p.method_5667(),x);return false;}
 }
 public void left(class_3218 w,class_3222 p){if(p==null||w==null||!w.method_8503().method_18854())return;var x=seats.get(p.method_5667());var detached=rebinds.get(p.method_5667());boolean had=false;if(x!=null&&x.actor==p){seats.remove(p.method_5667());x.commands.retire();x.selection.retire();had=true;}if(detached!=null&&detached.actor==p){rebinds.remove(p.method_5667());detached.selection.retire();had=true;}if(had){retireField(p.method_5667());source.left(w,p);}}
}
