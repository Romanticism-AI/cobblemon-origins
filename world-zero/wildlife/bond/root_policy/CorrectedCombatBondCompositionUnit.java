package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.mojang.brigadier.builder.*;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.tree.CommandNode;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.Stage33ClassProfileView;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
/** Corrected actual per-owner combat admission, original native input and phase pump. OFF until whole composition token, actual transformed native plain command, independent controller roster. */
public final class CorrectedCombatBondCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit{
 public interface Mounted{}
 record Binding(Stage33ClassProfileView profile,Object session,Object life,Object combatProfile,Object room){
  boolean same(Binding b){return b!=null&&profile!=null&&b.profile!=null&&profile.sameLoadout(b.profile)&&session!=null&&session==b.session&&life!=null&&life==b.life&&combatProfile!=null&&combatProfile==b.combatProfile&&room!=null&&room==b.room;}}
 public interface Admission{
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter);
  boolean nativeRosterReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  Binding current(class_3218 w,class_3222 p,int tick);
  PrivateNativeCombatInputGate.Authority gateAuthority(class_3218 w,class_3222 p);
  CorrectedRootBondEligibility.Authority bondAuthority(class_3218 w,class_3222 p);
  boolean bindClass(class_3218 w,class_3222 p,Binding profile,PrivateNativeCombatInputGate gate,int tick);
  Handler bondHandler(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,NativeCommand original,Skill skill,int tick);
  boolean showSkills(class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,NativeCommand original,int tick);
  String selectBond(class_3218 w,class_3222 p,NativeCommand original,int tick);
  boolean acceptedOriginal(class_3218 w,class_3222 p,NativeCommand original,int tick);
  boolean phaseArm(class_3218 w,class_3222 p,Cue bond,PrivateNativeCombatInputGate.ClassCue clazz,Phase phase,int t);
  boolean phaseSettled(class_3218 w,class_3222 p,Cue bond,PrivateNativeCombatInputGate.ClassCue clazz,Phase phase,int t,Phase next,int due);
  void abandonOriginal(class_3218 w,class_3222 p,NativeCommand original,int t);
  void reap(class_3218 w,class_3222 p,int t);
  boolean detachForRebind(class_3218 w,class_3222 p,int t);
  void left(class_3218 w,class_3222 p);
 }
 static final class NativeCommand{
  private final class_3244 handler;private final class_7472 packet;private final class_3222 actor;private final int tick;private final long saved;private final String action,direction;private boolean taken,retained;
  private NativeCommand(class_3244 handler,class_7472 packet,class_3222 actor,int tick,long saved,String action,String direction){this.handler=handler;this.packet=packet;this.actor=actor;this.tick=tick;this.saved=saved;this.action=action;this.direction=direction;}
  class_7472 packet(){return packet;}class_3222 actor(){return actor;}String action(){return action;}String direction(){return direction;}int tick(){return tick;}long saved(){return saved;}
 }
 private record PreparedProof(String adapter,String roots){}
 private static final class Seat{final class_3222 player;final Object handler;final Binding binding;final PrivateNativeCombatInputGate gate;final ArrayList<Job> jobs=new ArrayList<>();Seat(class_3222 p,Binding b,PrivateNativeCombatInputGate g){player=p;handler=p.field_13987;binding=b;gate=g;}}
 private record Job(Cue bond,PrivateNativeCombatInputGate.ClassCue clazz,Phase phase,int due){}
 private record PendingCost(Seat seat,NativeCommand original,PrivateNativeCombatInputGate.ClassRequest clazz,Request bond){}
 private final CorrectedCombatResourceMailbox resources;private final Map<UUID,PendingCost> pendingCosts=new HashMap<>();
 private boolean pendingOwner(UUID owner){return pendingCosts.values().stream().anyMatch(v->v.seat.player.method_5667().equals(owner));}
 private CombatResourceModel.Subject resourceSubject(Seat a,int t){if(a==null||seats.get(a.player.method_5667())!=a)return null;var b=binding(a.player,t);if(b==null||!a.binding.same(b))return null;var p=b.profile;if(!(p.fields().get("scope") instanceof Map<?,?> m)||!scope.world().toString().replace("-","").equals(m.get("world"))||!scope.deployment().toString().replace("-","").equals(m.get("deployment"))||!scope.geometry().equals(m.get("archive"))||!scope.stage().equals(m.get("stage"))||!scope.packset().equals(m.get("packset")))return null;Object raw=p.fields().get("session");if(!(raw instanceof String h)||!h.matches("[a-f0-9]{32}"))return null;UUID session=UUID.fromString(h.substring(0,8)+"-"+h.substring(8,12)+"-"+h.substring(12,16)+"-"+h.substring(16,20)+"-"+h.substring(20));var result=new CombatResourceModel.Subject(scope.world(),scope.deployment(),p.account(),session,p.nativeProfileSha(),p.profileRevision(),p.talentRevision(),p.role(),world.method_8510());return result.valid()?result:null;}
 static int resourceClassCost(PrivateNativeCombatInputGate.ClassSkill k){return switch(k){case PRIEST_AID->18;case WARRIOR_FRONT_GUARD,GUARDIAN_LINK->14;case ROGUE_INCISION,HUNTER_AIM,GUARDIAN_BRACE->12;case MAGE_BURST,GUARDIAN_SHELTER->22;case GUARDIAN_CHALLENGE->10;case GUARDIAN_LINE->16;};}

 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final CorrectedCombatGameplayHost admission;private final Path roots;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Token token;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CommandNode<class_2168> node;private volatile boolean retired;private final Map<UUID,Seat> seats=new HashMap<>();private NativeCommand frame;
 private static volatile CorrectedCombatBondCompositionUnit active;
 CorrectedCombatBondCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,CorrectedCombatGameplayHost admission,Path roots,CorrectedCombatResourceMailbox resources){this.resources=resources;this.permit=permit;this.files=files;this.code=code;this.adapter=adapter;this.admission=admission;this.roots=roots;}
 /** Existing actual Unit's same selected Bond/profile becomes the field
  * mailbox read-only source. A field host must still mount independent slot,
  * generation, approval, native transforms and worker. Never synthesize a
  * second GameplayHost or player profile. */
 public CorrectedFieldCombatMailbox.ProfileSource fieldProfileSource(CorrectedCaptureWorkerBundle.Reader regional){
  if(regional==null||server==null||world==null||scope==null||!server.method_18854()||!current())return null;
  var origin=CorrectedOriginScope.from(permit.scope());return origin==null?null:new CorrectedFieldProfileSource(true,server,world,origin,permit.boot(),fence,admission,CorrectedFieldProfileSource.cachedProjection(regional),scope.runtime());
 }
 public CorrectedFieldCombatMailbox.ProfileSource classFieldProfileSource(CorrectedCaptureWorkerBundle.Reader regional){
  if(regional==null||server==null||world==null||scope==null||!server.method_18854()||!current())return null;
  var origin=CorrectedOriginScope.from(permit.scope());return origin==null?null:new CorrectedFieldProfileSource(true,server,world,origin,permit.boot(),fence,admission,CorrectedFieldProfileSource.cachedProjection(regional),scope.runtime(),true);
 }
 public CorrectedFieldCombatMailbox.ProfileSource multiClassFieldProfileSource(CorrectedCaptureWorkerBundle.Reader regional){
  if(regional==null||server==null||world==null||scope==null||!server.method_18854()||!current())return null;
  var origin=CorrectedOriginScope.from(permit.scope());return origin==null?null:new CorrectedFieldProfileSource(true,server,world,origin,permit.boot(),fence,admission,CorrectedFieldProfileSource.cachedProjection(regional),scope.runtime(),true,true);
 }
 public CorrectedFieldCombatMailbox.ProfileSource supportFieldProfileSource(CorrectedCaptureWorkerBundle.Reader regional){
  if(regional==null||server==null||world==null||scope==null||!server.method_18854()||!current())return null;
  var origin=CorrectedOriginScope.from(permit.scope());return origin==null?null:new CorrectedFieldProfileSource(true,server,world,origin,permit.boot(),fence,admission,CorrectedFieldProfileSource.cachedProjection(regional),scope.runtime(),true,false,true);
 }
 /** Constructor identity proof only; no live read or gear mutation. */
 public boolean preparedForEquipment(origins.equipment.CorrectedEquipmentCompositionUnit expected){return !retired&&admission!=null&&expected!=null&&admission.exactEquipment(expected);}
 public static boolean transformed(){return Mounted.class.isAssignableFrom(class_3244.class);}
 private boolean pin(){return code!=null&&code.matchesActualClassOrigin(getClass())&&code.fields().get("adapterPins") instanceof Map<?,?> p&&adapter!=null&&adapter.equals(p.get("COMBAT_BOND"));}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope x,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||x==null||f==null||!f.accepts(s,x)||admission==null||roots==null||resources==null||!resources.preparedFor(x.world(),x.deployment())||permit==null||files==null||!pin()||!code.matches(permit)||!transformed()||!admission.nativeRosterReady(s,w,x)||!admission.readOnlyReady(s,w,x,adapter)||s.method_3734().method_9235().getRoot().getChild("originscombat")!=null||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  var p=permit.scope();if(!p.exact()||!x.world().equals(p.world())||!x.deployment().equals(p.deployment())||!x.stage().equals(p.reviewStage())||!x.geometry().equals(p.geometry())||!x.packset().equals(p.providerPackset())||!x.runtime().equals(permit.candidateRuntimeSha()))return null;
  try{RootBondPolicy.readExact(roots);}catch(IOException ex){return null;}server=s;world=w;scope=x;fence=f;return prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.COMBAT_BOND,scope,adapter,new PreparedProof(adapter,RootBondPolicy.MANIFEST_PIN),fence);
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence)||!admission.attachToken(inactive))return false;token=inactive;return true;}
 private boolean current(){return !retired&&token!=null&&token.current(server,scope)&&Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence);}
 private boolean actor(class_3222 p){return current()&&p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.method_45163()!=null&&!p.method_45163().method_51466()&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p&&!fence.frozen(p.method_5667());}
 /** Read-only preview of exact selected native Bond. Frozen/foreign owner
  * cannot obtain a current affinity or use this as retained craft evidence. */
 public CorrectedSignatureAffinityWitness currentSignatureAffinity(class_3218 w,class_3222 p,int t,CorrectedWoodlandRuntimeComposition.Token exact){
  if(w!=world||p==null||exact==null||exact!=token||active!=this||!current()||!server.method_18854()||server.method_3780()!=t||!actor(p))return null;
  var seat=seats.get(p.method_5667());var now=binding(p,t);
  if(seat==null||seat.player!=p||seat.handler!=p.field_13987||now==null||!seat.binding.same(now)||!seat.gate.boundTo(server,world,p))return null;
  var selected=seat.gate.currentSignatureAffinity(t);return selected!=null&&selected.current(w,p,t)?selected:null;
 }
 public CorrectedSignatureAffinityWitness.RetainedSeat reserveSignatureAffinity(class_3218 w,class_3222 p,int t,CorrectedOwnerPermit.Plan plan,CorrectedSignatureAffinityWitness preview,CorrectedWoodlandRuntimeComposition.Token exact){
  if(plan==null||scope==null||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!scope.stage().equals(plan.stage())||!scope.geometry().equals(plan.geometry())||!scope.packset().equals(plan.packset()))return null;
  var fresh=currentSignatureAffinity(w,p,t,exact);return fresh!=null&&fresh.same(preview)?CorrectedSignatureAffinityWitness.reserve(this,fresh,plan):null;
 }
 public CorrectedSignatureAffinityWitness retainedSignatureAffinity(class_3218 w,class_3222 p,int t,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write,CorrectedSignatureAffinityWitness.RetainedSeat retained,CorrectedWoodlandRuntimeComposition.Token exact){
  if(w!=world||p==null||plan==null||write==null||retained==null||exact==null||exact!=token||active!=this||!current()||!server.method_18854()||server.method_3780()!=t||!plan.equals(write.plan())||!retained.exact(this,plan,w,p)||!fence.claimedFromExactNativeFreeze(write,p,retained.installed()))return null;
  return CorrectedSignatureAffinityWitness.retained(retained,write,w,p,t,()->admission.retainedAffinityProfile(w,p,t,plan,write),()->active==this&&exact==token&&current()&&server.method_3780()==t&&retained.exact(this,plan,w,p)&&fence.claimedFromExactNativeFreeze(write,p,retained.installed()));
 }
 /** Narrow optional F001 passive source; no generic gate or caller-selected profile. */
 boolean sturdyScope(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope expected){return active==this&&s==server&&w==world&&scope.equals(expected)&&current()&&s.method_18854();}
 PrivateNativeCombatInputGate sturdyGate(MinecraftServer s,class_3218 w,class_3222 p,int t,CorrectedNativeOwnerFence.Scope expected){
  if(!sturdyScope(s,w,expected)||s.method_3780()!=t||p==null)return null;var seat=seats.get(p.method_5667());var now=binding(p,t);
  if(seat==null||seat.player!=p||seat.handler!=p.field_13987||now==null||!seat.binding.same(now)||!seat.gate.boundTo(s,w,p))return null;
  var selected=seat.gate.selectedBond(t);var affinity=selected==null?null:selected.nativeAffinity();
  return selected!=null&&selected.role()==Role.GUARDIAN&&"F001".equals(selected.family())&&"cobblemon:geodude".equals(selected.species())&&affinity!=null&&("rock".equals(affinity.name())||"ground".equals(affinity.name()))?seat.gate:null;
 }
 private Binding binding(class_3222 p,int t){if(!actor(p))return null;var b=admission.current(world,p,t);return b!=null&&b.same(b)&&b.profile.correctedSelected()&&!b.profile.retainedOnly()&&b.profile.account().equals(p.method_5667())&&b.profile.current(server,world,p,b.session,b.life,b.combatProfile,b.room,t)&&b.same(admission.current(world,p,t))?b:null;}
 private void remove(UUID owner){var last=seats.remove(owner);if(last!=null){try{last.gate.close();}finally{last.jobs.clear();admission.left(world,last.player);}}}
 private Seat inspect(class_3222 p,int t){if(p==null)return null;var b=binding(p,t);var old=seats.get(p.method_5667());if(b==null){remove(p.method_5667());return null;}if(old!=null&&old.player==p&&old.handler==p.field_13987&&old.binding.same(b)&&old.gate.boundTo(server,world,p)&&old.gate.hasClassAt(t))return old;
  boolean rebind=old!=null&&old.player==p&&old.handler==p.field_13987&&old.gate.boundTo(server,world,p)&&!old.binding.same(b)&&!pendingOwner(p.method_5667())&&CorrectedNativeBondSelection.sameCharacter(old.binding.session,old.binding.life,old.binding.profile.role(),b.session,b.life,b.profile.role())&&admission.detachForRebind(world,p,t);
  if(rebind){seats.remove(p.method_5667());old.gate.close();old.jobs.clear();}else remove(p.method_5667());
  if(seats.size()>=1024||pendingOwner(p.method_5667())){if(rebind)admission.left(world,p);return null;}
  PrivateNativeCombatInputGate g=null;boolean retained=false;
  try{var a=admission.gateAuthority(world,p);var bond=admission.bondAuthority(world,p);if(a==null||bond==null)return null;
   NativeRootBondEligibility.PrivateAdmission session=(ss,ww,pp,tt)->{if(ss!=server||ww!=world||pp!=p)return null;var q=binding(pp,tt);return q==null?null:q.session;};
   g=PrivateNativeCombatInputGate.correctedCandidateOnly(server,world,p,session,a,bond,roots);
   if(!admission.bindClass(world,p,b,g,t)||!g.hasClassAt(t))return null;var seat=new Seat(p,b,g);seats.put(p.method_5667(),seat);
   var subject=resourceSubject(seat,t);if(subject==null||!resources.ensure(subject,true))return null;retained=true;return seat;
  }catch(IOException|RuntimeException|LinkageError ex){return null;}finally{if(!retained){var failed=seats.get(p.method_5667());if(failed!=null&&failed.player==p)remove(p.method_5667());else{if(g!=null)g.close();admission.left(world,p);}}}}
 static boolean exactOriginal(NativeCommand c){var u=active;if(u==null||c==null||u.frame!=c||!c.taken||c.retained||!u.current()||!u.server.method_18854()||u.server.method_3780()!=c.tick||u.world.method_8510()!=c.saved||!u.actor(c.actor)||c.actor.field_13987!=c.handler)return false;c.retained=true;return true;}
 private static boolean caller(List<StackWalker.StackFrame> f,String mergedName){if(f==null||f.size()<3)return false;var m=f.get(0);var e=f.get(1);var q=f.get(2);var l=q.getDeclaringClass();return m.getDeclaringClass()==class_3244.class&&m.getMethodName().contains(mergedName)&&m.getDescriptor().equals("(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")&&e.getDeclaringClass()==class_3244.class&&e.getMethodName().equals("method_44356")&&e.getDescriptor().equals("(Lnet/minecraft/class_7472;)V")&&l.isHidden()&&l.getNestHost()==class_3244.class.getNestHost()&&l.getName().startsWith(class_3244.class.getName()+"$$Lambda")&&q.getMethodName().equals("run")&&q.getDescriptor().equals("()V");}
 private static boolean stack(String name){return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->caller(f.skip(2).limit(3).toList(),name));}
 public static void head(class_3244 h,class_7472 packet){var u=active;if(u==null||h==null||packet==null||!packet.comp_808().matches("originscombat [a-z_0-9]+(?: (?:none|left|right|back))?")||!u.current())return;if(!stack("guardianPlainHead")||u.frame!=null){u.retire();return;}var p=h.method_32311();if(!u.actor(p)||p.field_13987!=h)return;var words=packet.comp_808().split(" ");u.frame=new NativeCommand(h,packet,p,u.server.method_3780(),u.world.method_8510(),words[1],words.length==3?words[2]:"none");}
 public static void tail(class_3244 h,class_7472 packet){var u=active;if(u==null||u.frame==null||u.frame.handler!=h||u.frame.packet!=packet)return;if(!stack("guardianPlainTail")){u.retire();return;}u.frame=null;}
 private static PrivateNativeCombatInputGate.ClassSkill classSkill(String action){try{return PrivateNativeCombatInputGate.ClassSkill.valueOf(action.toUpperCase(Locale.ROOT));}catch(IllegalArgumentException ex){return null;}}
 private static Skill bondSkill(String action){try{return Skill.valueOf(action.toUpperCase(Locale.ROOT));}catch(IllegalArgumentException ex){return null;}}
 private int command(CommandContext<class_2168> ctx,String dir){var original=frame;if(original==null||original.taken||ctx==null||!current())return 0;var src=ctx.getSource();var p=src.method_44023();int t=server.method_3780();String action=StringArgumentType.getString(ctx,"action");if(src.method_9211()!=server||src.method_9225()!=world||p!=original.actor||p.field_13987!=original.handler||original.tick!=t||original.saved!=world.method_8510()||!original.action.equals(action)||!original.direction.equals(dir)||!actor(p))return 0;original.taken=true;
  var seat=inspect(p,t);if(seat==null||seat.jobs.size()>=4||pendingCosts.size()>=128||pendingOwner(p.method_5667()))return 0;
  if(action.equals("field_enter")||action.equals("class_field_enter")||action.equals("support_field_enter")){
   if(!dir.equals("none")||!seat.jobs.isEmpty())return 0;
   try{var entry=NativeFieldEntryWitness.accept(world,p,seat.gate,original,t);boolean accepted=entry!=null&&origins.nativeproof.CorrectedFieldCombatHost.enter(server,world,p,entry,t);p.method_7353(class_2561.method_43470(accepted?"Field encounter requested; awaiting the reserved specimen.":"Field encounter unavailable here or for your active Bond."),true);return accepted?1:0;}catch(RuntimeException|LinkageError denied){remove(p.method_5667());return 0;}
  }
  if(action.equals("skills")){
   if(!dir.equals("none"))return 0;try{return admission.showSkills(world,p,seat.gate,original,t)?1:0;}catch(RuntimeException|LinkageError denied){remove(p.method_5667());return 0;}
  }
  if(action.equals("bond_clear")||action.matches("bond_slot_[1-6]")){
   if(!dir.equals("none")||!seat.jobs.isEmpty())return 0;
   try{var selected=admission.selectBond(world,p,original,t);if(selected==null){p.method_7353(class_2561.method_43470("Choose a living, standard root Pokémon in your party, compatible with your class."),true);return 0;}seat.gate.advance(t);p.method_7353(class_2561.method_43470(selected),true);return 1;}
   catch(RuntimeException|LinkageError uncertain){remove(p.method_5667());return 0;}}
  var subject=resourceSubject(seat,t);if(subject==null||resources.view(subject)==null||!admission.acceptedOriginal(world,p,original,t))return 0;
  boolean queued=false;
  try{var cls=classSkill(action);if(cls!=null){if(!dir.equals("none"))return 0;var req=seat.gate.previewClass(original,t);if(req==null||req.skill()!=cls||!resources.submit(subject,req.id(),cls.name(),resourceClassCost(cls)))return 0;pendingCosts.put(req.id(),new PendingCost(seat,original,req,null));queued=true;return 1;}
   var skill=bondSkill(action);if(skill==null||skill.role==Role.GUARDIAN_RESERVED)return 0;var req=seat.gate.previewBond(original,t);if(req==null||req.skill()!=skill||!req.direction().name().equalsIgnoreCase(dir)||!resources.submit(subject,req.id(),skill.name(),CombatResourceModel.bondCost(subject.role(),skill.windup)))return 0;pendingCosts.put(req.id(),new PendingCost(seat,original,null,req));queued=true;return 1;
  }catch(RuntimeException|LinkageError ex){remove(p.method_5667());return 0;}finally{if(!queued)admission.abandonOriginal(world,p,original,t);}}
 /** Exactly one arm immediately before the native gate and one settlement on return. The scheduler owns every subsequent due tick. */
 private boolean phaseArm(Seat seat,Job job,int t){return job!=null&&job.due==t&&((job.bond==null)!=(job.clazz==null))&&admission.phaseArm(world,seat.player,job.bond,job.clazz,job.phase,t);}
 private boolean phase(Seat seat,Job job,int t){return phaseArm(seat,job,t)&&phaseArmed(seat,job,t);}
 private boolean phaseArmed(Seat seat,Job job,int t){
  var state=job.clazz!=null?seat.gate.dispatchClassSkill(job.clazz,job.phase,t):seat.gate.dispatch(job.bond,job.phase,t);
  Phase next=null;int due=-1;
  if(state==State.STARTED){if(job.phase!=Phase.START)return false;next=Phase.FINISH;due=job.clazz!=null?job.clazz.due():seat.gate.due(job.bond,next);}
  else if(state==State.PULSING||state==State.DELAYED||state==State.HIT_WITH_RETURN){if(job.bond==null)return false;next=state==State.PULSING?Phase.PULSE:Phase.DELIVERY;due=seat.gate.due(job.bond,next);}
  else if(!EnumSet.of(State.APPLIED,State.NO_CHANGE,State.REFUSED,State.CONSUMED,State.MARKED,State.ARMED_BACKGROUND,State.CLOSED_POLICY).contains(state))return false;
  if(next!=null&&(due<=t||seat.jobs.size()>=4))return false;
  if(!admission.phaseSettled(world,seat.player,job.bond,job.clazz,job.phase,t,next,due))return false;
  if(job.clazz!=null&&job.phase==Phase.FINISH&&state==State.APPLIED)admission.nativeHunterHit(world,seat.player,seat.gate,job.clazz,t);
  if(next!=null)seat.jobs.add(new Job(job.bond,job.clazz,next,due));else seat.gate.retireBase(job.bond!=null?job.bond:job.clazz);return true;
 }
 private void processCosts(int t){for(int n=0;n<128;n++){var ready=resources.take();if(ready==null)return;var p=pendingCosts.remove(ready.intent().event());if(p==null){retire();throw new IllegalStateException("resource native original lost");}var seat=p.seat;if(ready.result()!=CombatResourceModel.Result.READY){admission.abandonOriginal(world,seat.player,p.original,t);continue;}boolean attempted=false;
   try{var subject=resourceSubject(seat,t);if(subject==null||!resources.mayStart(ready,subject)||seat.jobs.size()>=4)continue;
    Job job;
    if(p.clazz!=null){var preview=seat.gate.previewClass(p.original,t);if(!p.clazz.same(preview))continue;var stage=seat.gate.stageClassSkill(p.original,t);if(stage.state()!=State.STAGED)continue;var cue=stage.cue();if(cue==null||!p.clazz.same(cue.request())){remove(seat.player.method_5667());continue;}job=new Job(null,cue,Phase.START,t);}
    else if(p.bond!=null){var preview=seat.gate.previewBond(p.original,t);if(!p.bond.same(preview))continue;var handler=admission.bondHandler(world,seat.player,seat.gate,p.original,p.bond.skill(),t);if(handler==null||handler.skill()!=p.bond.skill())continue;var stage=seat.gate.stage(p.original,handler,t);if(stage.state()!=State.STAGED)continue;var cue=stage.cue();if(cue==null||!p.bond.same(cue.request())){remove(seat.player.method_5667());continue;}job=new Job(cue,null,Phase.START,t);}
    else{remove(seat.player.method_5667());continue;}
    if(!phaseArm(seat,job,t)||!resources.claimStart(ready,subject)){remove(seat.player.method_5667());continue;}attempted=true;if(!phaseArmed(seat,job,t))remove(seat.player.method_5667());
   }catch(RuntimeException|LinkageError denied){remove(seat.player.method_5667());}finally{if(!attempted)admission.abandonOriginal(world,seat.player,p.original,t);if(!resources.finish(ready,!attempted,world.method_8510())){retire();throw new IllegalStateException("resource ACK not queued");}}}}
 public static final class ResourceHud{private final CombatResourceModel.Subject subject;private final CombatResourceModel.View view;private ResourceHud(CombatResourceModel.Subject s,CombatResourceModel.View v){subject=s;view=v;}public UUID owner(){return view.owner();}public UUID session(){return subject.session();}public int role(){return subject.role();}public String nativeProfileSha(){return subject.profileSha();}public long profileRevision(){return subject.profileRevision();}public long talentRevision(){return subject.talentRevision();}public boolean mana(){return view.pool()==CombatResourceModel.Pool.MANA;}public int points(){return view.points();}public int max(){return view.max();}public long observed(){return view.observed();}public long revision(){return view.revision();}}
 public static ResourceHud resourceHud(class_3218 world,class_3222 actor,long now){var u=active;if(u==null||actor==null||world!=u.world||!u.current()||!u.server.method_18854()||world.method_8510()!=now)return null;var seat=u.seats.get(actor.method_5667());var subject=u.resourceSubject(seat,u.server.method_3780());if(subject==null||seat.player!=actor)return null;var v=u.resources.view(subject);return v==null||!u.resources.verifyView(subject,v)||!v.owner().equals(actor.method_5667())||v.observed()!=now?null:new ResourceHud(subject,v);}
 CombatResourceModel.View resourceView(class_3222 player,int t){var seat=seats.get(player.method_5667());var subject=resourceSubject(seat,t);if(subject==null)return null;var view=resources.view(subject);return resources.verifyView(subject,view)?view:null;}
 private void arm(){if(node!=null)return;if(!current()||!transformed()||active!=null||!admission.nativeRosterReady(server,world,scope)||!resources.activate())throw new IllegalStateException("COMBAT_BOND native input/controller roster unavailable");var root=LiteralArgumentBuilder.<class_2168>literal("originscombat");var action=RequiredArgumentBuilder.<class_2168,String>argument("action",StringArgumentType.word()).executes(c->command(c,"none"));action.then(RequiredArgumentBuilder.<class_2168,String>argument("direction",StringArgumentType.word()).executes(c->command(c,StringArgumentType.getString(c,"direction"))));root.then(action);node=server.method_3734().method_9235().register(root);active=this;}
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token exact){return exact==token&&current()&&active==this&&transformed()&&resources.active()&&node!=null&&server.method_3734().method_9235().getRoot().getChild("originscombat")==node&&admission.nativeRosterReady(server,world,scope);}
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token exact){if(s!=server||!activated(exact))throw new IllegalStateException("COMBAT_BOND not armed before native join");inspect(p,s.method_3780());}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token exact){if(s==server&&exact==token&&p!=null)remove(p.method_5667());}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token exact){if(s!=server||exact!=token||!current())throw new IllegalStateException("incorrect COMBAT_BOND token");arm();int t=s.method_3780();
  if(!resources.active()||!admission.tickSource(world,t))throw new IllegalStateException("resource/class controller worker unavailable");
  for(var p:List.copyOf(s.method_3760().method_14571())){var seat=inspect(p,t);if(seat==null)continue;admission.reap(world,p,t);seat.gate.advance(t);var jobs=new ArrayList<>(seat.jobs);jobs.sort(Comparator.comparingInt(j->j.phase==Phase.DELIVERY?0:1));
   for(var j:jobs){if(j.due>t)continue;seat.jobs.remove(j);if(j.due!=t||!phase(seat,j,t)){remove(p.method_5667());break;}}}processCosts(t);if(!resources.active())throw new IllegalStateException("resource worker unavailable");}
 public void retire(){if(retired)return;retired=true;if(resources!=null)resources.close();if(active==this)active=null;Runnable cleanup=()->{frame=null;pendingCosts.clear();for(var owner:List.copyOf(seats.keySet()))remove(owner);admission.retireSource();};if(server==null||server.method_18854())cleanup.run();else server.execute(cleanup);}
}
