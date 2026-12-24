package origins.partybond.root;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import origins.huntxp.CorrectedUnifiedProfileSource;
import origins.equipment.*;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PrivateNativeCombatInputGate.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** Explicit typed baseline composition; private signed deployment only.
 * Actual sealed unified profile and native ten-slot gear source, no arbitrary
 * caller profile or invented neutral gear. Exact room/party/field authority
 * remains independent. A missing write/membership capability refuses that
 * action; construction never claims all candidate Bond routes are mounted. */
public final class CorrectedCombatRuntimeAssembly {
 public record RoomGeometry(Object identity,Object collider,double minX,double minY,double minZ,double maxX,double maxY,double maxZ){
  boolean valid(){return identity!=null&&collider!=null&&new V(minX,minY,minZ).valid()&&new V(maxX,maxY,maxZ).valid()&&maxX>minX&&maxY>minY&&maxZ>minZ;}
 }
 public interface Rooms{
  boolean exactReviewed(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence.Scope scope);
  RoomGeometry geometry(class_3218 world,class_3222 actor,int tick);
 }
 public record PartyMember(class_3222 original,Object session,Object life,Object party,Object revision,Object consent,Object room){}
 public interface Parties{
  /** Must be independently current actual consented party membership. */
  PartyMember current(class_3218 w,class_3222 actor,int tick);
  boolean consent(class_3218 w,class_3222 donor,PartyMember receiver,int tick);
 }
 /** Independent server-pinned class field permit only. Existing F041 Gaze
  * field mode explicitly does not authorize these four native class writes. */
  // Exact exploration identity is profile-only; room() still requires a real collider.
  static boolean profileRoomCompatible(Object w,Object identity,RoomGeometry r){return w!=null&&identity!=null&&(r==null?identity==w:identity!=w&&r.valid()&&r.identity()==identity);}
 public interface FieldWrites{
  Object reserve(class_3218 w,class_3222 actor,ClassFieldAction original);
  boolean retained(Object permit,ClassFieldAction original);
  boolean settled(Object permit,ClassFieldAction original,boolean accepted,float fieldHpBefore,float fieldHpAfter,float absorptionBefore,float absorptionAfter);
 }
 public static FieldWrites nativeClassFieldWrites(boolean explicit){if(!explicit)return null;return new FieldWrites(){
  public Object reserve(class_3218 w,class_3222 actor,ClassFieldAction action){return w!=null?CorrectedFieldCombatHost.reserveClass(w.method_8503(),actor,action):null;}
  public boolean retained(Object permit,ClassFieldAction action){return permit instanceof CorrectedFieldCombatHost.Permit p&&CorrectedFieldCombatHost.retainedClass(p,action);}
  public boolean settled(Object permit,ClassFieldAction action,boolean accepted,float before,float after,float absBefore,float absAfter){return permit instanceof CorrectedFieldCombatHost.Permit p&&CorrectedFieldCombatHost.settleClass(p,action,accepted,before,after,absBefore,absAfter);}
 };}
 public static final class ClassFieldAction{
  private final Source host;private final PrivateNativeCombatInputGate gate;private final class_3222 actor;private final PokemonEntity target;private final Object cue;private final UUID operation;private final int tick;private final class_1282 source;private final float amount;private final ClassSkill skill;private final Object evaluator;private final int baseMilliB,bonusPct,gearPowerBps;
  private ClassFieldAction(Source host,PrivateNativeCombatInputGate gate,class_3222 a,PokemonEntity p,Object cue,UUID operation,int t,class_1282 source,float amount,ClassSkill skill,Object evaluator,int baseMilliB,int bonusPct,int gearPowerBps){this.baseMilliB=baseMilliB;this.bonusPct=bonusPct;this.gearPowerBps=gearPowerBps;this.host=host;this.gate=gate;actor=a;target=p;this.cue=cue;this.operation=operation;tick=t;this.source=source;this.amount=amount;this.skill=skill;this.evaluator=evaluator;}
  public class_3222 actor(){return actor;}public PokemonEntity target(){return target;}public UUID operation(){return operation;}public int tick(){return tick;}public class_1282 source(){return source;}public float amount(){return amount;}public String skill(){return skill.strike.name();}
  /** Exact native original FINISH still retained; independent worker/field mode
   * must accept this opaque original before any class damage write. */
  public int baseMilliB(){return baseMilliB;}public int bonusPct(){return bonusPct;}public int gearPowerBps(){return gearPowerBps;}public int nominalMilliDamage(){return (int)((long)baseMilliB*(skill.strike.pct+bonusPct)/100*(10000L+gearPowerBps)/10000);}
  public int role(){return skill.strike.role;}
  public boolean current(MinecraftServer s,class_3218 w,int t){return retainedDispatch(s,w,t)&&host.managed(actor,target,t);}
  public boolean retainedDispatch(MinecraftServer s,class_3218 w,int t){
   if(s!=host.server||w!=host.world||t!=tick||!host.active(t)||!gate.classDispatchWitness(cue,skill,Phase.FINISH,t)||source.method_5526()!=actor||source.method_5529()!=actor)return false;
   var b=gate.classBase(cue,skill,Phase.FINISH,t);return b!=null&&b.evaluator()==evaluator;
  }
 }
 /** A real installed exclusive incoming/controlled-focus writer must attest
  * these operations. Null denies native guard installation/challenge. */
 public interface Defense{
  boolean guardWriterCurrent(class_3218 w,class_3222 donor,class_3222 recipient,Object room,boolean guardian,int tick);
  boolean focusCurrent(class_3218 w,class_3222 donor,PokemonEntity target,Object room,int tick);
  default boolean focusVacant(class_3218 w,class_3222 donor,PokemonEntity target,Object room,int tick){return false;}
  default Object reserveFocus(ClassFocusAction original){return null;}
  default boolean focusRetained(Object permit,ClassFocusAction original,int tick){return false;}
  default boolean focusOwns(Object permit,ClassFocusAction original,int tick){return false;}
  default boolean focusSettled(Object permit,ClassFocusAction original,int until,int tick){return false;}
 }
 /** Optional native post-armor class writer, only for the original managed field actor.
  * No party, dungeon, or focus authorization is implied. */
 public static Defense nativeFieldDefense(boolean explicit){return explicit?new NativeFieldDefense():null;}
 private static final class NativeFieldDefense implements Defense{
  private Source source;
  public boolean guardWriterCurrent(class_3218 w,class_3222 donor,class_3222 recipient,Object room,boolean guardian,int t){
   if(source==null||w!=source.world||donor==null||donor!=recipient||!source.live(donor,t))return false;
   var r=CorrectedFieldCombatHost.room(source.server,donor,t);var b=source.currentBinding(w,donor,t);
   return r!=null&&b!=null&&b.room()==room&&r.collider()==room;
  }
  public boolean focusCurrent(class_3218 w,class_3222 d,PokemonEntity p,Object room,int t){return false;}
 }
 public static final class ClassFocusAction{
  private final Source host;private final PrivateNativeCombatInputGate gate;private final class_3222 actor;private final PokemonEntity target;private final Object room,cue,session,life,profile;private final UUID id;private final int tick;
  private ClassFocusAction(Source host,PrivateNativeCombatInputGate gate,class_3222 a,PokemonEntity p,NativeStage33GuardianAction.Scope scope,Object cue,UUID id,int t){this.host=host;this.gate=gate;actor=a;target=p;room=scope.room().generation();session=scope.session();life=scope.life();profile=scope.profile();this.cue=cue;this.id=id;tick=t;}
  public class_3222 actor(){return actor;}public PokemonEntity target(){return target;}public Object room(){return room;}public UUID id(){return id;}public int tick(){return tick;}
  public boolean originalCurrent(MinecraftServer s,class_3218 w,int t){return t==tick&&retainedSeat(s,w,t)&&gate.classDispatchWitness(cue,ClassSkill.GUARDIAN_CHALLENGE,Phase.FINISH,t);}
  public boolean retainedSeat(MinecraftServer s,class_3218 w,int t){return s==host.server&&w==host.world&&t>=tick&&host.active(t)&&host.validOwner(actor,session,life,profile,room,t)&&host.managed(actor,target,t);}

 }
 public static final class Prepared{
  private final Thread game;private final UUID world,deployment;private final Path roots,resourceFile;private final RootBondPolicy catalog;private final CorrectedBondDeck deck;private final CorrectedCombatBaseCurve curve;private final Stage33ClassCooldownLedger cooldown;private final byte[] classTree,guardianTree;private final SecretKey resourceKey;private final CorrectedDuskullFieldSource.Prepared field;private final CorrectedAbraTeleportRuntimeAdapter abra;private final CorrectedSupportBondRuntimeAdapter support;
  private Prepared(Thread game,UUID w,UUID d,Path roots,Path resource,RootBondPolicy r,CorrectedBondDeck deck,CorrectedCombatBaseCurve curve,Stage33ClassCooldownLedger l,byte[] classTree,byte[] guardianTree,SecretKey key,CorrectedDuskullFieldSource.Prepared field,CorrectedAbraTeleportRuntimeAdapter abra,CorrectedSupportBondRuntimeAdapter support){this.support=support;this.game=game;world=w;deployment=d;this.roots=roots;resourceFile=resource;catalog=r;this.deck=deck;this.curve=curve;cooldown=l;this.classTree=classTree.clone();this.guardianTree=guardianTree.clone();resourceKey=key;this.field=field;this.abra=abra;}
 }
 private static String digest(SecretKey key)throws Exception{return key==null||key.getEncoded()==null?null:CorrectedOrdinarySiteCatalog.sha(key.getEncoded());}
 public static Prepared prepareOffThread(boolean explicit,Thread game,UUID world,UUID deployment,Path roots,Path curve,Path classTree,Path guardianTree,Path cooldown,Path resource,SecretKey capKey,String capPin,int floor,SecretKey resourceKey,String resourcePin,boolean initializeNew,Path fieldCooldown,Path canonicalDesign)throws Exception{
  return prepareOffThread(explicit,game,world,deployment,roots,curve,classTree,guardianTree,cooldown,resource,capKey,capPin,floor,resourceKey,resourcePin,initializeNew,fieldCooldown,canonicalDesign,null);
 }
 public static Prepared prepareOffThread(boolean explicit,Thread game,UUID world,UUID deployment,Path roots,Path curve,Path classTree,Path guardianTree,Path cooldown,Path resource,SecretKey capKey,String capPin,int floor,SecretKey resourceKey,String resourcePin,boolean initializeNew,Path fieldCooldown,Path canonicalDesign,CorrectedAbraTeleportRuntimeAdapter abra)throws Exception{
  return prepareOffThread(explicit,game,world,deployment,roots,curve,classTree,guardianTree,cooldown,resource,capKey,capPin,floor,resourceKey,resourcePin,initializeNew,fieldCooldown,canonicalDesign,abra,null);
 }
 public static Prepared prepareOffThread(boolean explicit,Thread game,UUID world,UUID deployment,Path roots,Path curve,Path classTree,Path guardianTree,Path cooldown,Path resource,SecretKey capKey,String capPin,int floor,SecretKey resourceKey,String resourcePin,boolean initializeNew,Path fieldCooldown,Path canonicalDesign,CorrectedAbraTeleportRuntimeAdapter abra,CorrectedSupportBondRuntimeAdapter support)throws Exception{
  if(!explicit||game==null||Thread.currentThread()==game||world==null||deployment==null||world.equals(deployment)||!Objects.equals(capPin,digest(capKey))||!Objects.equals(resourcePin,digest(resourceKey))||Objects.equals(capPin,resourcePin)||capPin==null||resourcePin==null||!CombatResourceModel.validKey(resourceKey)||!Files.isRegularFile(classTree,LinkOption.NOFOLLOW_LINKS)||Files.size(classTree)>1_000_000||!Files.isRegularFile(guardianTree,LinkOption.NOFOLLOW_LINKS)||Files.size(guardianTree)>1_000_000)throw new IOException("exclusive reviewed combat inputs");
  var rp=RootBondPolicy.readExact(roots);var cp=CorrectedCombatBaseCurve.readExactV2(curve);var bytes=Files.readAllBytes(classTree);var guardianBytes=Files.readAllBytes(guardianTree);Stage33ClassTalentPlanner.exact(bytes);Stage33GuardianTalentPlan.requireTree(guardianBytes);var a=com.google.gson.JsonParser.parseString(new String(bytes,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonArray();var b=com.google.gson.JsonParser.parseString(new String(guardianBytes,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonArray();if(a.size()!=5||b.size()!=6)throw new IOException("class/Guardian tree coverage");for(int i=0;i<5;i++)if(!a.get(i).equals(b.get(i)))throw new IOException("corrected first five class talent trees differ");
  var ledger=Stage33ClassCooldownLedger.open(cooldown,world,initializeNew);if(initializeNew)CorrectedCombatResourceLedger.initializeOffline(resource,world,deployment,resourceKey);try(var check=CorrectedCombatResourceLedger.open(resource,world,deployment,resourceKey)){if(check==null)throw new IOException("resource ledger unavailable");}
  var f=fieldCooldown==null?null:CorrectedDuskullFieldSource.prepare(true,game,world,roots,canonicalDesign,CorrectedDuskullCooldownLedger.open(fieldCooldown,world,initializeNew));
  return new Prepared(game,world,deployment,roots,resource,rp,new CorrectedBondDeck(capKey,floor),cp,ledger,bytes,guardianBytes,resourceKey,f,abra,support);
 }
 public static final class Candidate implements AutoCloseable{
  private final CorrectedCombatBondCompositionUnit unit;private final CorrectedCombatResourceMailbox resources;
  private Candidate(CorrectedCombatBondCompositionUnit u,CorrectedCombatResourceMailbox r){unit=u;resources=r;}
  public boolean prepared(){return resources.prepared();}
  public CorrectedCombatBondCompositionUnit unit(){return prepared()?unit:null;}
  @Override public void close(){unit.retire();}
 }
 public static Candidate candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,CorrectedUnifiedProfileSource profiles,CorrectedEquipmentCompositionUnit equipment,Rooms rooms,Parties party,FieldWrites writes,Defense defense,Prepared prepared){
  try{
   if(!explicit||s==null||w==null||fence==null||permit==null||files==null||code==null||profiles==null||equipment==null||rooms==null||prepared==null||Thread.currentThread()!=prepared.game||!s.method_18854()||s.method_3788()!=0||!fence.accepts(s,fence.scope())||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedCombatRuntimeAssembly.class)||!code.matchesActualClassOrigin(rooms.getClass())||!rooms.exactReviewed(s,w,fence.scope())||!prepared.world.equals(fence.scope().world())||!prepared.deployment.equals(fence.scope().deployment())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!Objects.equals(pins.get("COMBAT_BOND"),adapter))return null;
   if(party!=null&&!code.matchesActualClassOrigin(party.getClass())||writes!=null&&!code.matchesActualClassOrigin(writes.getClass())||defense!=null&&!code.matchesActualClassOrigin(defense.getClass()))return null;
   if(defense instanceof NativeFieldDefense nd&&(nd.source!=null||!CorrectedClassDamageHook.transformed()||!code.matchesActualClassOrigin(CorrectedClassDamageHook.class)))return null;
   if(prepared.abra!=null&&!prepared.abra.bind(s,w,fence,code)||prepared.support!=null&&!prepared.support.bind(s,w,fence,code))return null;
   var source=new Source(s,w,fence,profiles,equipment,rooms,party,writes,defense,prepared);
   if(defense instanceof NativeFieldDefense nd)nd.source=source;
   Set<Skill> bonds=selectedFactories(prepared);
   var gameplay=new CorrectedCombatGameplayHost(source,prepared.catalog,prepared.deck,prepared.curve,bonds,EnumSet.allOf(ClassSkill.class));
   if(prepared.field!=null&&!gameplay.bindFieldEffects(prepared.field,prepared.world))return null;
   var resources=new CorrectedCombatResourceMailbox(prepared.resourceFile,prepared.world,prepared.deployment,prepared.resourceKey);
   return new Candidate(new CorrectedCombatBondCompositionUnit(permit,files,code,adapter,gameplay,prepared.roots,resources),resources);
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 private static Set<Skill> selectedFactories(Prepared p){var out=EnumSet.noneOf(Skill.class);if(p.field!=null)out.add(Skill.CORRECTED_DUSKULL_GAZE);if(p.abra!=null)out.add(Skill.CORRECTED_ABRA_TELEPORT);if(p.support!=null){out.add(Skill.CORRECTED_TURTWIG_RAZOR_LEAF);out.add(Skill.SOUTH_PEBBLE_TAP);}return Set.copyOf(out);}
 private static final class Source implements CorrectedCombatGameplayHost.Source,CorrectedClassDamageHook.Host{
  final MinecraftServer server;final class_3218 world;final CorrectedNativeOwnerFence fence;final CorrectedUnifiedProfileSource profiles;final CorrectedEquipmentCompositionUnit gearUnit;final Rooms rooms;final Parties parties;final FieldWrites writes;final Defense defense;final Prepared prepared;
  private record FocusWrite(ClassFocusAction action,Object permit){}final Map<Object,FocusWrite> focusWrites=new IdentityHashMap<>();
  final NativeStage33ClassPaceBank pace;final Stage33ClassGuardBank guard;final NativeF023SlowLeaseBank slow;final Stage33GuardianGuardBank guardianGuard;final NativeStage33GuardianFocus focus;CorrectedWoodlandRuntimeComposition.Token token;boolean retired;
  CorrectedClassDamageHook guardHook;final Map<class_3222,PrivateNativeCombatInputGate> strikeGates=new IdentityHashMap<>();
  final Map<class_3222,NativeStage33ClassGuardDebit.Hit> exactHits=new IdentityHashMap<>();
  private record GuardFrame(NativeStage33ClassGuardDebit ordinary,NativeStage33GuardianDebit guardian){}
  public boolean live(class_3222 p,int t){return defense instanceof NativeFieldDefense&&guardHook!=null&&CorrectedClassDamageHook.installed(server,world,this)&&currentBinding(world,p,t)!=null;}
  public CorrectedClassDamageHook.Frame prepare(class_3222 actor,class_1282 src,int t){
   if(!live(actor,t)||!(src.method_5526() instanceof PokemonEntity attacker)||src.method_5529()!=attacker||!incomingManaged(actor,attacker,t))return null;
   var currentClass=guard.currentRecipient(actor,t);var currentGuardian=guardianGuard.currentRecipient(actor,t);
   var a=actor.method_19538();var b=attacker.method_19538();
   boolean front=NativeStage33ClassGuardDebit.front(actor.method_36454(),new PidgeyKeenEye.V(a.field_1352,a.field_1351,a.field_1350),new PidgeyKeenEye.V(b.field_1352,b.field_1351,b.field_1350));
   var choice=CorrectedClassGuardChoice.select(currentClass,currentGuardian,front,actor.method_24828(),actor.method_6039());
   if(choice==CorrectedClassGuardChoice.Choice.NONE)return null;
   // Only the exact highest eligible head can debit. A failure after selecting
   // never falls through into another guard; unselected head is untouched.
   var c=choice==CorrectedClassGuardChoice.Choice.CLASS?currentClass:null;var g=choice==CorrectedClassGuardChoice.Choice.GUARDIAN?currentGuardian:null;
   Object op=new Object();UUID id=UUID.randomUUID();
   NativeStage33ClassGuardDebit x=c==null?null:new NativeStage33ClassGuardDebit(server,world,actor,guard,new NativeStage33ClassGuardDebit.Authority(){
    public NativeStage33ClassGuardDebit.Evidence current(MinecraftServer s,class_3218 w,class_3222 p,class_1282 q,int tick){return s==server&&w==world&&p==actor&&q==src&&tick==t&&live(actor,t)&&incomingManaged(actor,attacker,t)?new NativeStage33ClassGuardDebit.Evidence(id,op,c.seat(),attacker,src,t,true,false):null;}
    public boolean exclusive(Stage33ClassGuardBank b,Stage33ClassGuardBank.Seat seat,int tick){return b==guard&&seat==c.seat()&&validGuard(seat,tick)&&defense.guardWriterCurrent(world,(class_3222)seat.donorActor(),actor,seat.room(),false,tick);}
   });
   NativeStage33GuardianDebit y=g==null?null:new NativeStage33GuardianDebit(server,world,actor,guardianGuard,new NativeStage33GuardianDebit.Authority(){
    public NativeStage33GuardianDebit.Attack current(MinecraftServer s,class_3218 w,class_3222 p,class_1282 q,int tick){return s==server&&w==world&&p==actor&&q==src&&tick==t&&live(actor,t)&&incomingManaged(actor,attacker,t)?new NativeStage33GuardianDebit.Attack(id,op,g.seat(),attacker,src,t,true,false):null;}
    public boolean exclusive(Stage33GuardianGuardBank b,Stage33GuardianGuardBank.Seat seat,int tick){return b==guardianGuard&&seat==g.seat()&&validGuard(seat.actual(),tick)&&defense.guardWriterCurrent(world,(class_3222)seat.actual().donorActor(),actor,seat.actual().room(),true,tick);}
   });
   return new CorrectedClassDamageHook.Frame(actor,src,t,new GuardFrame(x,y));
  }
  public float operand(CorrectedClassDamageHook.Frame f,float stock){var x=(GuardFrame)f.token;return x.ordinary!=null?x.ordinary.beforeNativeAbsorption(f.source,stock,f.tick):x.guardian.beforeNativeAbsorption(f.source,stock,f.tick);}
  public void finish(CorrectedClassDamageHook.Frame f){var x=(GuardFrame)f.token;if(x.ordinary!=null){if(x.ordinary.afterNativeDamage(f.source,f.tick)){var h=x.ordinary.hit(f.tick);var g=strikeGates.get(f.actor);if(h!=null&&g!=null){exactHits.put(f.actor,h);try{g.classGuardObserved(h,f.tick);}finally{exactHits.remove(f.actor);}}}}else x.guardian.afterNativeDamage(f.source,f.tick);}
  public void abandon(CorrectedClassDamageHook.Frame f){var x=(GuardFrame)f.token;if(x.ordinary!=null)x.ordinary.abandon();else x.guardian.abandon();}
  Source(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedUnifiedProfileSource p,CorrectedEquipmentCompositionUnit equipment,Rooms rooms,Parties parties,FieldWrites writes,Defense defense,Prepared prepared){
   server=s;world=w;fence=f;profiles=p;gearUnit=equipment;this.rooms=rooms;this.parties=parties;this.writes=writes;this.defense=defense;this.prepared=prepared;
   guard=new Stage33ClassGuardBank(true,w,new Stage33ClassGuardBank.Authority(){public boolean current(Stage33ClassGuardBank.Seat q,int t){return validGuard(q,t);}public boolean exclusive(Stage33ClassGuardBank.Seat q,int t){return defense!=null&&validGuard(q,t)&&defense.guardWriterCurrent(w,(class_3222)q.donorActor(),(class_3222)q.recipientActor(),q.room(),false,t);}});
   guardianGuard=new Stage33GuardianGuardBank(true,w,new Stage33GuardianGuardBank.Authority(){public boolean exact(Stage33GuardianGuardBank.Seat q,int t){return q!=null&&q.shieldProof() instanceof NativeStage33GuardianAction.ShieldCustody shield&&validGuard(q.actual(),t)&&shield.current(w,(class_3222)q.actual().donorActor(),w.method_8510(),gear((class_3222)q.actual().donorActor(),t));}public boolean exclusive(Stage33GuardianGuardBank.Seat q,int t){return defense!=null&&exact(q,t)&&defense.guardWriterCurrent(w,(class_3222)q.actual().donorActor(),(class_3222)q.actual().recipientActor(),q.actual().room(),true,t);}});
   pace=new NativeStage33ClassPaceBank(true,w,new NativeStage33ClassPaceBank.Authority(){public boolean tick(class_3218 x,int t){return x==w&&active(t);}public boolean exact(NativeStage33ClassPaceBank.Seat q,int t){return q!=null&&validOwner(q.donor(),q.donorSession(),q.donorLife(),q.donorProfile(),q.room(),t)&&validRecipient(q.donor(),q.recipient(),q.recipientSession(),q.recipientLife(),q.party(),q.revision(),q.consent(),q.room(),t);}});
   slow=new NativeF023SlowLeaseBank(true,w,new NativeF023SlowLeaseBank.Authority(){public boolean tick(Object x,int t){return x==w&&active(t);}public boolean current(NativeF023SlowLeaseBank.Target target,int t){if(target==null||target.world()!=w||!(target.entity() instanceof PokemonEntity p)||!p.method_5667().equals(target.uuid())||p.method_5996(class_5134.field_23719)!=target.attribute())return false;for(var actor:server.method_3760().method_14571()){var b=currentBinding(w,actor,t);if(b!=null&&b.room()==target.room()&&(managed(actor,p,t)||CorrectedFieldCombatHost.classEffectTarget(server,actor,p,t)))return true;}return false;}});
   focus=new NativeStage33GuardianFocus(true,s,w,new NativeStage33GuardianFocus.Authority(){
    public boolean vacant(MinecraftServer x,class_3218 y,NativeStage33GuardianFocus.Seat q,int t){return focusExact(q,t)&&defense.focusVacant(w,q.actor(),q.target(),q.room(),t);}
    public boolean current(MinecraftServer x,class_3218 y,NativeStage33GuardianFocus.Seat q,Object operation,int t){var f=focusWrites.get(operation);return matches(q,f)&&focusExact(q,t)&&defense.focusRetained(f.permit,f.action,t);}
    public boolean owns(MinecraftServer x,class_3218 y,NativeStage33GuardianFocus.Seat q,Object operation,int t){var f=focusWrites.get(operation);return matches(q,f)&&defense!=null&&defense.focusOwns(f.permit,f.action,t);}
    public boolean settled(MinecraftServer x,class_3218 y,NativeStage33GuardianFocus.Lease l,int t){var f=l==null?null:focusWrites.get(l.operation());return l!=null&&matches(l.seat(),f)&&focusExact(l.seat(),t)&&l.seat().target().method_5968()==l.seat().actor()&&defense.focusSettled(f.permit,f.action,l.until(),t);}
    private boolean matches(NativeStage33GuardianFocus.Seat q,FocusWrite f){return q!=null&&f!=null&&q.actor()==f.action.actor&&q.target()==f.action.target&&q.room()==f.action.room;}
    private boolean focusExact(NativeStage33GuardianFocus.Seat q,int t){return q!=null&&defense!=null&&validOwner(q.actor(),q.session(),q.life(),q.profile(),q.room(),t)&&managed(q.actor(),q.target(),t)&&defense.focusCurrent(w,q.actor(),q.target(),q.room(),t);}
   });
  }
  boolean active(int t){return !retired&&token!=null&&token.current(server,fence.scope())&&server.method_18854()&&server.method_3780()==t;}
  public boolean attachToken(CorrectedWoodlandRuntimeComposition.Token exact){if(retired||token!=null||exact==null||exact.active())return false;token=exact;return true;}
  public boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter){return nativeRosterReady(s,w,scope,selectedFactories(prepared),EnumSet.allOf(ClassSkill.class));}
  public boolean nativeRosterReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope sc,Set<Skill> bonds,Set<ClassSkill> classes){return !retired&&s==server&&w==world&&fence.accepts(s,sc)&&rooms.exactReviewed(s,w,sc)&&classes.equals(EnumSet.allOf(ClassSkill.class))&&bonds.equals(selectedFactories(prepared));}
  CorrectedCombatBondCompositionUnit.Binding currentBinding(class_3218 w,class_3222 p,int t){
   if(!active(t)||w!=world||p==null)return null;var b=profiles.current(w,p,t);var r=rooms.geometry(w,p,t);if(b==null||!profileRoomCompatible(w,b.room(),r)||r!=null&&!contains(r,p)||!b.nativeProfile().current(server,w,p,b.admittedSession(),b.life(),b.combatProfile(),b.room(),t))return null;
   return new CorrectedCombatBondCompositionUnit.Binding(b.nativeProfile(),b.admittedSession(),b.life(),b.combatProfile(),b.room());
  }
  static boolean contains(RoomGeometry r,class_3222 p){var box=p.method_5829();return box.field_1323>=r.minX&&box.field_1322>=r.minY&&box.field_1321>=r.minZ&&box.field_1320<=r.maxX&&box.field_1325<=r.maxY&&box.field_1324<=r.maxZ;}
  NativeLitwickWicklight.Room room(class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,int t){var r=rooms.geometry(world,p,t);return r!=null&&r.valid()&&b!=null&&r.identity()==b.room()&&contains(r,p)?new NativeLitwickWicklight.Room(r.identity(),r.collider(),new V(r.minX,r.minY,r.minZ),new V(r.maxX,r.maxY,r.maxZ)):null;}
  public boolean exactEquipment(CorrectedEquipmentCompositionUnit expected){return !retired&&expected!=null&&expected==gearUnit;}
  public CorrectedCaptureActorGate.Profile retainedAffinityProfile(class_3218 w,class_3222 p,int t,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
   if(!active(t)||w!=world||p==null||plan==null||write==null)return null;
   return switch(plan.lane()){case "SIGNATURE_CRAFT"->profiles.retainedSignature(w,p,t,plan,write);case "GEAR"->profiles.retainedGear(w,p,t,plan,write);default->null;};
  }
  public CorrectedCombatBondCompositionUnit.Binding current(class_3218 w,class_3222 p,int t){return currentBinding(w,p,t);}
  CorrectedGearCombatView.Verified gear(class_3222 p,int t){if(!active(t)||p==null)return null;var b=currentBinding(world,p,t);var reader=gearUnit.combat(token);var g=reader==null?null:reader.exact(world,p,world.method_8510());return b!=null&&g!=null&&g.sameActor(world,p,world.method_8510())&&b.profile().sameLoadout(g.earnedProfile())?g:null;}
  boolean managed(class_3222 a,PokemonEntity p,int t){return active(t)&&p!=null&&CorrectedFieldCombatHost.controlled(server,a,p,t)==p&&CorrectedNativeFirstContact.wild(world,p);}
  // Incoming defense observes the same original native actor/target after
  // a signed class hit even while the independent next action ticket arrives.
  // This is never an outgoing damage or focus authorization.
  boolean incomingManaged(class_3222 a,PokemonEntity p,int t){return managed(a,p,t)||active(t)&&p!=null&&CorrectedFieldCombatHost.classEffectTarget(server,a,p,t)&&CorrectedNativeFirstContact.wild(world,p);}
  PartyMember party(class_3222 p,int t){if(parties==null||p==null)return null;var a=parties.current(world,p,t);var b=currentBinding(world,p,t);return a!=null&&b!=null&&a.original()==p&&a.session()==b.session()&&a.life()==b.life()&&a.room()==b.room()&&a.party()!=null&&a.revision()!=null?a:null;}
  boolean consent(class_3222 donor,PartyMember target,int t){var a=party(donor,t);var b=target==null?null:party(target.original(),t);return a!=null&&b!=null&&b.original()==target.original()&&b.session()==target.session()&&b.life()==target.life()&&b.party()==target.party()&&b.revision()==target.revision()&&b.consent()==target.consent()&&b.room()==target.room()&&donor!=target.original()&&a.party()==target.party()&&a.revision()==target.revision()&&a.room()==target.room()&&target.consent()!=null&&parties.consent(world,donor,target,t);}
  boolean validOwner(class_3222 p,Object session,Object life,Object profile,Object room,int t){var a=currentBinding(world,p,t);return a!=null&&a.session()==session&&a.life()==life&&a.combatProfile()==profile&&a.room()==room;}
  boolean validRecipient(class_3222 donor,class_3222 recipient,Object session,Object life,Object party,Object revision,Object consent,Object room,int t){var a=currentBinding(world,recipient,t);return a!=null&&a.session()==session&&a.life()==life&&a.room()==room&&(donor==recipient?party==null&&consent==null:consent(donor,new PartyMember(recipient,session,life,party,revision,consent,room),t));}
  boolean validGuard(Stage33ClassGuardBank.Seat q,int t){return q!=null&&q.world()==world&&q.donorActor() instanceof class_3222 d&&q.recipientActor() instanceof class_3222 r&&d.method_5667().equals(q.donor())&&r.method_5667().equals(q.recipient())&&validOwner(d,q.donorSession(),q.donorLife(),q.profile(),q.room(),t)&&validRecipient(d,r,q.recipientSession(),q.recipientLife(),q.party(),q.revision(),q.consent(),q.room(),t);}
  public <T>T get(Class<T> exact,Skill k,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,CorrectedCombatBondCompositionUnit.NativeCommand original,int t){if(k==Skill.CORRECTED_ABRA_TELEPORT&&exact==NativeCorrectedAbraTeleport.class&&prepared.abra!=null&&active(t)&&s==server&&w==world&&p!=null&&original!=null&&original.actor()==p&&g.boundTo(s,w,p))return exact.cast(prepared.abra.controller(s,w,p,g,t));if(NativeSupportFieldActionWitness.Ability.of(k)!=null&&exact==NativeSupportBondFieldStrike.class&&prepared.support!=null&&active(t)&&s==server&&w==world&&p!=null&&original!=null&&original.actor()==p&&g.boundTo(s,w,p))return exact.cast(prepared.support.controller(k,s,w,p,g,t));return null;}
  public NativeStage33PriestAid priest(MinecraftServer s,class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,PrivateNativeCombatInputGate g,int t){try{return NativeStage33PriestAid.candidateOnly(true,s,w,p,new Aid(this,p,g),prepared.cooldown,prepared.world,prepared.classTree,pace,guard);}catch(IOException|RuntimeException denied){return null;}}
  public NativeStage33ClassStrike strike(MinecraftServer s,class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,PrivateNativeCombatInputGate g,ClassSkill k,int t){try{var x=NativeStage33ClassStrike.candidateOnly(true,s,w,p,new Strike(this,p,g,k),prepared.cooldown,prepared.world,prepared.classTree,pace,guard,slow);if(x!=null)strikeGates.put(p,g);return x;}catch(IOException|RuntimeException denied){return null;}}
  public NativeStage33GuardianAction guardian(MinecraftServer s,class_3218 w,class_3222 p,CorrectedCombatBondCompositionUnit.Binding b,PrivateNativeCombatInputGate g,int t){try{return NativeStage33GuardianAction.candidateOnly(true,s,w,p,new Guardian(this,p,g),prepared.cooldown,prepared.world,guardianGuard,focus,prepared.guardianTree);}catch(IOException|RuntimeException denied){return null;}}
  public void bondChanged(class_3218 w,class_3222 p,int t){if(w==world&&prepared.support!=null)prepared.support.left(p);}
  public void scopeChanged(class_3218 w,class_3222 p,int t){left(w,p);}
  public void left(class_3218 w,class_3222 p){if(w==world&&p!=null){if(prepared.abra!=null)prepared.abra.left(p);if(prepared.support!=null)prepared.support.left(p);strikeGates.remove(p);exactHits.remove(p);Object sess=p.method_45163();pace.retireDonor(p,sess);guard.retireDonor(p,sess);guardianGuard.retireDonor(p,sess);focus.retireOwner(p,sess,server.method_3780());}}
  public boolean tick(class_3218 w,int t){if(!active(t)||prepared.abra!=null&&!prepared.abra.advance(w,t)||prepared.support!=null&&!prepared.support.advance(w,t))return false;if(defense instanceof NativeFieldDefense&&guardHook==null){guardHook=CorrectedClassDamageHook.mount(true,server,world,this);if(guardHook==null)return false;}if(guardHook!=null)guardHook.advance(t);if(!pace.advance(t)||!guard.advance(t)||!guardianGuard.advance(t)||!focus.advance(t)||!slow.advance(t))return false;focusWrites.values().removeIf(f->t-f.action.tick>40);return true;}
  public void retireSource(){if(prepared.abra!=null)prepared.abra.close();if(prepared.support!=null)prepared.support.close();if(guardHook!=null)guardHook.close();retired=true;pace.close();slow.close();guard.close();guardianGuard.close();focusWrites.clear();strikeGates.clear();exactHits.clear();}
 }
 private abstract static class ActorAuthority {
  final Source host;final class_3222 actor;final PrivateNativeCombatInputGate gate;
  ActorAuthority(Source h,class_3222 p,PrivateNativeCombatInputGate g){host=h;actor=p;gate=g;}
  CorrectedCombatBondCompositionUnit.Binding binding(int t){return gate.boundTo(host.server,host.world,actor)?host.currentBinding(host.world,actor,t):null;}
  NativeLitwickWicklight.Room room(CorrectedCombatBondCompositionUnit.Binding b,int t){return b==null?null:host.room(actor,b,t);}
  boolean cast(Object cue,ClassSkill k,boolean finish,int t){return cue instanceof ClassCue c&&c.request().skill()==k&&gate.classDispatchWitness(cue,k,finish?Phase.FINISH:Phase.START,t);}
  CorrectedNativeCombatValueAuthority.Witness value(Object cue,ClassSkill k,boolean finish,int t){return cast(cue,k,finish,t)?gate.classBase(cue,k,finish?Phase.FINISH:Phase.START,t):null;}
  UUID event(Object cue){return ((ClassCue)cue).request().id();}
  int due(Object cue){return ((ClassCue)cue).due();}
  PartyMember party(int t){return host.party(actor,t);}
  PartyMember ally(NativeLitwickWicklight.Room room,int t,double range){
   var mine=party(t);if(mine==null||room==null)return null;PartyMember best=null;double distance=Double.POSITIVE_INFINITY;boolean tied=false;
   var eye=CorrectedNativeFirstContact.v(actor.method_33571());var dir=CorrectedNativeFirstContact.v(actor.method_5828(1));
   // First living body on original gaze (including non-party occlusion).
   for(var q:host.world.method_8333(actor,new class_238(eye.x()-range,eye.y()-range,eye.z()-range,eye.x()+range,eye.y()+range,eye.z()+range),e->e instanceof class_1309&&e.method_5805())){
    var box=CorrectedNativeFirstContact.body(q);var at=NativeVanilliteIceBeam.contact(eye,dir,box.min(),box.max(),range);if(at==null)continue;double d=eye.distance2(at);if(d>distance)continue;if(d==distance){tied=true;continue;}distance=d;tied=false;
    best=q instanceof class_3222 p?host.party(p,t):null;
   }
   return !tied&&best!=null&&host.consent(actor,best,t)&&CorrectedNativeFirstContact.ray(host.world,actor,room,eye,CorrectedNativeFirstContact.v(best.original().method_33571()))?best:null;
  }
 }
 private static final class Strike extends ActorAuthority implements NativeStage33ClassStrike.Authority{
  final ClassSkill kind;private record Action(NativeStage33ClassStrike.Input input,int due){}private record Write(ClassFieldAction original,Object permit){}
  final Map<Object,Action> actions=new IdentityHashMap<>();final Map<NativeStage33ClassStrike.Permit,Write> permits=new IdentityHashMap<>();final Object observer=new Object();
  Strike(Source h,class_3222 p,PrivateNativeCombatInputGate g,ClassSkill k){super(h,p,g);kind=k;}
  public NativeStage33ClassStrike.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t){
   if(s!=host.server||w!=host.world||p!=actor)return null;var b=binding(t);var r=room(b,t);return b==null||r==null||b.profile().role()!=kind.role?null:new NativeStage33ClassStrike.Scope(b.session(),b.life(),b.combatProfile(),r,b.profile());
  }
  public NativeStage33ClassStrike.Input input(NativeStage33ClassStrike.Scope s,Object cue,NativeStage33ClassStrike.Skill skill,NativeStage33ClassStrike.Step phase,int t){
   if(s==null||skill!=kind.strike||!s.same(current(host.server,host.world,actor,t)))return null;var value=value(cue,kind,phase==NativeStage33ClassStrike.Step.FINISH,t);if(value==null)return null;
   actions.values().removeIf(x->x.due<t);permits.keySet().removeIf(x->x.tick()!=t);
   var old=actions.get(cue);if(old!=null)return old.input.evaluator()==value.evaluator()&&old.input.milliB()==value.milliB()&&t<=old.due?old.input:null;
   if(phase!=NativeStage33ClassStrike.Step.AIM||actions.size()>=16)return null;
   var hit=CorrectedNativeFirstContact.first(host.world,actor,s.room(),skill.range);var target=hit==null?null:hit.target();
   if(target!=null&&!host.managed(actor,target,t))target=null;if(target==null&&skill!=NativeStage33ClassStrike.Skill.FRONT_GUARD)return null;
   var x=new NativeStage33ClassStrike.Input(event(cue),cue,skill,target,value.milliB(),value.evaluator(),true,true);actions.put(cue,new Action(x,due(cue)));return x;
  }
  public boolean accepted(NativeStage33ClassStrike.Scope s,NativeStage33ClassStrike.Input a,NativeStage33ClassStrike.Step phase,int t){return a!=null&&a.same(input(s,a.cue(),a.skill(),phase,t))&&(a.primary()==null||host.managed(actor,a.primary(),t));}
  public NativeStage33ClassStrike.Kind classify(NativeStage33ClassStrike.Scope s,PokemonEntity e,int t){return s!=null&&s.same(current(host.server,host.world,actor,t))&&(host.managed(actor,e,t)||CorrectedFieldCombatHost.observedClassTarget(host.server,actor,e,t))?NativeStage33ClassStrike.Kind.NORMAL:NativeStage33ClassStrike.Kind.EXCLUDED;}
  public boolean complete(NativeStage33ClassStrike.Scope s,NativeStage33ClassStrike.Skill skill,int t){return skill==kind.strike&&s!=null&&s.same(current(host.server,host.world,actor,t));}
  public Stage33GearCombatView.Verified gear(NativeStage33ClassStrike.Scope s,int t){return null;}
  public CorrectedGearCombatView.Verified correctedGear(NativeStage33ClassStrike.Scope s,int t){return s!=null&&s.same(current(host.server,host.world,actor,t))?host.gear(actor,t):null;}
  public NativeStage33ClassStrike.Motion motion(NativeStage33ClassStrike.Scope s,int t){return null;} // no original voluntary movement source yet
  public boolean exactMotion(NativeStage33ClassStrike.Scope s,NativeStage33ClassStrike.Motion m,int t){return false;}
  public boolean exactPace(NativeStage33ClassStrike.Scope s,NativeStage33ClassPaceBank p,int t){return p==host.pace&&complete(s,kind.strike,t);}
  public boolean exactGuard(NativeStage33ClassStrike.Scope s,Stage33ClassGuardBank g,int t){return g==host.guard&&complete(s,kind.strike,t);}
  public boolean exactGuardObservation(NativeStage33ClassStrike.Scope s,NativeStage33ClassGuardDebit.Hit hit,int t){return hit!=null&&host.exactHits.get(actor)==hit&&complete(s,kind.strike,t)&&hit.current(host.server,host.world,actor,t);}
  public boolean exactSlow(NativeStage33ClassStrike.Scope s,NativeF023SlowLeaseBank bank,int t){return bank==host.slow&&complete(s,kind.strike,t);}
  public NativeStage33ClassStrike.OrdinarySlow ordinarySlow(NativeStage33ClassStrike.Scope s,class_1293 actual,int t){return complete(s,kind.strike,t)?new NativeStage33ClassStrike.OrdinarySlow(actual,null,true,false):null;}
  public boolean exactRinse(NativeStage33ClassStrike.Scope s,NativeStage33ClassRinse.Plan p,int t){return false;}
  public boolean completeEffects(NativeStage33ClassStrike.Scope s,List<Stage33ClassTalentPlanner.Node> plan,int t){return complete(s,kind.strike,t)&&plan!=null&&plan.stream().allMatch(n->switch(n.kind()){case DIRECT_B,RECOVERY,WINDUP,SPEED_OWNER,SLOW_TARGET->true;case GUARD_OWNER,MITIGATION->host.defense!=null;default->false;});}
  public NativeStage33ClassStrike.Permit reserve(NativeStage33ClassStrike.Scope s,NativeStage33ClassStrike.Input input,NativeStage33ClassStrike.Contact c,int bonus,int gearBps,class_1282 src,float amount,int t){
   if(host.writes==null||!accepted(s,input,NativeStage33ClassStrike.Step.FINISH,t)||c==null||!host.managed(actor,c.original(),t)||src==null||src.method_5526()!=actor||src.method_5529()!=actor||amount<=0||!Float.isFinite(amount)||permits.size()>=64)return null;
   UUID id=UUID.randomUUID();var exact=new ClassFieldAction(host,gate,actor,c.original(),input.cue(),id,t,src,amount,kind,input.evaluator(),input.milliB(),bonus,gearBps);var grant=host.writes.reserve(host.world,actor,exact);
   if(grant==null||!exact.current(host.server,host.world,t)||!host.writes.retained(grant,exact))return null;var p=new NativeStage33ClassStrike.Permit(id,grant,input,c,bonus,gearBps,src,amount,t,true);permits.put(p,new Write(exact,grant));return p;
  }
  public boolean retained(NativeStage33ClassStrike.Permit p,int t){var w=permits.get(p);return w!=null&&p.tick()==t&&host.writes!=null&&host.writes.retained(w.permit,w.original);}
  public NativeStage33ClassStrike.Receipt settled(NativeStage33ClassStrike.Scope s,NativeStage33ClassStrike.Permit p,NativeWildDamageEvidence.Evidence proof,boolean accepted,int t){
   var w=permits.get(p);if(w==null||proof==null||!retained(p,t)||proof.fieldKey().entity()!=p.contact().original()||proof.fieldKey().tick()!=t||proof.battleHpProven()||proof.captureWeakeningProven()||proof.persistentPokemonHpProven()||!host.writes.settled(w.permit,w.original,accepted,proof.worldHealthBefore(),proof.worldHealthAfter(),proof.fieldKey().abs(),proof.worldAbsorptionAfter()))return null;
   return new NativeStage33ClassStrike.Receipt(observer,p,proof,t,p.amount(),accepted,true);
  }
 }
 private static final class Aid extends ActorAuthority implements NativeStage33PriestAid.Authority{
  private record Action(NativeStage33PriestAid.Input input,NativeStage33PriestAid.Target target,int due){}
  private record Heal(NativeStage33PriestAid.Scope scope,NativeStage33PriestAid.Target target,NativeStage33PriestAid.Input input,int bonus,int gear,float before,float max,float grant,int tick){}
  final Map<Object,Action> actions=new IdentityHashMap<>();final Map<Object,Heal> heals=new IdentityHashMap<>();final Object observer=new Object();
  Aid(Source h,class_3222 p,PrivateNativeCombatInputGate g){super(h,p,g);}
  public NativeStage33PriestAid.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t){if(s!=host.server||w!=host.world||p!=actor)return null;var b=binding(t);var r=room(b,t);if(b==null||r==null||b.profile().role()!=5)return null;var group=party(t);return new NativeStage33PriestAid.Scope(b.session(),b.life(),b.combatProfile(),group==null?null:group.party(),group==null?b.combatProfile():group.revision(),r,b.profile());}
  NativeStage33PriestAid.Target targetFor(NativeStage33PriestAid.Scope s,int t){var other=ally(s.room(),t,NativeStage33PriestAid.RANGE);if(other!=null&&other.original().method_6032()<other.original().method_6063())return new NativeStage33PriestAid.Target(other.original(),other.session(),other.life(),other.party(),other.revision(),other.consent(),other.room(),true);return new NativeStage33PriestAid.Target(actor,s.session(),s.life(),s.party(),s.revision(),null,s.room().generation(),true);}
  private boolean sameTarget(NativeStage33PriestAid.Target a,NativeStage33PriestAid.Target b){return a!=null&&b!=null&&a.actor()==b.actor()&&a.session()==b.session()&&a.life()==b.life()&&a.party()==b.party()&&a.revision()==b.revision()&&a.consent()==b.consent()&&a.room()==b.room()&&a.willing()&&b.willing();}
  private boolean legal(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,int t){return a!=null&&s!=null&&a.party()==s.party()&&a.revision()==s.revision()&&a.room()==s.room().generation()&&(a.actor()==actor?a.session()==s.session()&&a.life()==s.life():host.consent(actor,new PartyMember(a.actor(),a.session(),a.life(),a.party(),a.revision(),a.consent(),a.room()),t));}
  public NativeStage33PriestAid.Input input(NativeStage33PriestAid.Scope s,Object cue,int t,NativeStage33PriestAid.Step step){
   var v=value(cue,ClassSkill.PRIEST_AID,step==NativeStage33PriestAid.Step.FINISH,t);if(v==null||s==null||!s.same(current(host.server,host.world,actor,t)))return null;
   actions.values().removeIf(x->x.due<t);heals.values().removeIf(x->x.tick!=t);var old=actions.get(cue);
   if(old!=null)return old.input.evaluator()==v.evaluator()&&old.input.milliH()==v.milliH()&&legal(s,old.target,t)?old.input:null;
   if(step!=NativeStage33PriestAid.Step.AIM||actions.size()>=16)return null;var target=targetFor(s,t);if(!legal(s,target,t))return null;
   var a=new NativeStage33PriestAid.Input(event(cue),cue,target.actor()==actor?NativeStage33PriestAid.Mode.SELF:NativeStage33PriestAid.Mode.ALLY,v.milliH(),v.evaluator(),true,true);actions.put(cue,new Action(a,target,due(cue)));return a;
  }
  public NativeStage33PriestAid.Target target(NativeStage33PriestAid.Scope s,Object cue,int t,NativeStage33PriestAid.Step step){var a=input(s,cue,t,step);var row=actions.get(cue);return a!=null&&row!=null&&legal(s,row.target,t)?row.target:null;}
  public boolean exactAccepted(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,NativeStage33PriestAid.Input input,NativeStage33PriestAid.Step step,int t){return input!=null&&input.same(input(s,input.cue(),t,step))&&sameTarget(a,target(s,input.cue(),t,step));}
  public boolean exactRecipient(class_3218 w,NativeStage33PriestAid.Target a,int t){var b=a==null?null:host.currentBinding(w,a.actor(),t);return b!=null&&b.session()==a.session()&&b.life()==a.life()&&b.room()==a.room()&&(a.actor()==actor||host.consent(actor,new PartyMember(a.actor(),a.session(),a.life(),a.party(),a.revision(),a.consent(),a.room()),t));}
  public boolean completeNativeClassAid(NativeStage33PriestAid.Scope s,int t){return s!=null&&s.same(current(host.server,host.world,actor,t));}
  public Stage33GearCombatView.Verified gear(NativeStage33PriestAid.Scope s,int t){return null;}
  public CorrectedGearCombatView.Verified correctedGear(NativeStage33PriestAid.Scope s,int t){return completeNativeClassAid(s,t)?host.gear(actor,t):null;}
  public boolean completeEffectPlan(NativeStage33PriestAid.Scope s,List<Stage33ClassTalentPlanner.Node> plan,int t){return completeNativeClassAid(s,t)&&plan!=null&&plan.stream().allMatch(n->switch(n.kind()){case HEAL_H,SPEED_ALLY->true;case GUARD_ALLY->host.defense!=null;default->false;});}
  public boolean exactPace(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,NativeStage33ClassPaceBank p,int t){return p==host.pace&&legal(s,a,t);}
  public boolean exactGuard(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,Stage33ClassGuardBank g,int t){return g==host.guard&&legal(s,a,t);}
  public boolean exactRinse(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,NativeStage33ClassRinse.Plan p,int t){return false;}
  public NativeStage33PriestAid.Terrain terrainSlow(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,class_1293 actual,int t){return legal(s,a,t)?new NativeStage33PriestAid.Terrain(actual,null,true,false):null;}
  public NativeStage33PriestAid.Motion motion(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,int t){return null;}
  public boolean exactMotion(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,NativeStage33PriestAid.Motion m,int t){return false;}
  public Object reserve(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,NativeStage33PriestAid.Input input,int bonus,int gear,float grant,int t){
   if(!exactAccepted(s,a,input,NativeStage33PriestAid.Step.FINISH,t)||!exactRecipient(host.world,a,t)||grant<=0||!Float.isFinite(grant)||heals.size()>=16)return null;
   var proof=new Object();heals.put(proof,new Heal(s,a,input,bonus,gear,a.actor().method_6032(),a.actor().method_6063(),grant,t));return proof;
  }
  public boolean retained(Object op,int t){var h=heals.get(op);return h!=null&&h.tick==t&&exactAccepted(h.scope,h.target,h.input,NativeStage33PriestAid.Step.FINISH,t)&&exactRecipient(host.world,h.target,t);}
  public NativeStage33PriestAid.Receipt settled(NativeStage33PriestAid.Scope s,NativeStage33PriestAid.Target a,NativeStage33PriestAid.Input input,Object op,int bonus,int gear,int t,float before,float after,float max,float grant){
   var q=heals.get(op);if(q==null||!retained(op,t)||!s.same(q.scope)||!sameTarget(a,q.target)||q.input!=input||q.bonus!=bonus||q.gear!=gear||q.before!=before||q.max!=max||q.grant!=grant||a.actor().method_6032()!=after||a.actor().method_6063()!=max||!NativeSeelDivingRescue.exactHeal(before,after,max,grant))return null;
   return new NativeStage33PriestAid.Receipt(observer,op,input,a,t,input.mode()==NativeStage33PriestAid.Mode.SELF?NativeStage33PriestAid.SELF_PCT:NativeStage33PriestAid.BASE_PCT,bonus,gear,before,after,max,grant,true);
  }
 }
 private static final class Guardian extends ActorAuthority implements NativeStage33GuardianAction.Authority{
  private record Action(NativeStage33GuardianAction.Input input,int due){}
  private record Reserved(NativeStage33GuardianAction.Scope scope,NativeStage33GuardianAction.Input input,NativeStage33GuardianAction.ShieldCustody shield,Object seat,int tick){}
  final Map<Object,Action> actions=new IdentityHashMap<>();final Map<Object,Reserved> operations=new IdentityHashMap<>();
  Guardian(Source h,class_3222 p,PrivateNativeCombatInputGate g){super(h,p,g);}
  private ClassSkill k(NativeStage33GuardianAction.Skill skill){return switch(skill){case BRACE->ClassSkill.GUARDIAN_BRACE;case LINK->ClassSkill.GUARDIAN_LINK;case LINE->ClassSkill.GUARDIAN_LINE;case SHELTER->ClassSkill.GUARDIAN_SHELTER;case CHALLENGE->ClassSkill.GUARDIAN_CHALLENGE;};}
  public NativeStage33GuardianAction.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t){
   if(s!=host.server||w!=host.world||p!=actor)return null;var b=binding(t);var r=room(b,t);if(b==null||r==null||b.profile().role()!=6)return null;var group=party(t);return new NativeStage33GuardianAction.Scope(b.session(),b.life(),b.combatProfile(),group==null?null:group.party(),group==null?b.combatProfile():group.revision(),r,b.profile());
  }
  public NativeStage33GuardianAction.Input input(NativeStage33GuardianAction.Scope s,Object cue,NativeStage33GuardianAction.Skill skill,NativeStage33GuardianAction.Step step,int t){
   if(s==null||skill==null||!s.same(current(host.server,host.world,actor,t))||!cast(cue,k(skill),step==NativeStage33GuardianAction.Step.FINISH,t))return null;
   actions.values().removeIf(x->x.due<t);operations.values().removeIf(x->x.tick!=t);var old=actions.get(cue);
   if(old!=null)return old.input.skill()==skill&&(old.input.ally()==null||exactAlly(s,old.input.ally(),t))&&(old.input.hostile()==null||exactHostile(s,old.input.hostile(),t))?old.input:null;
   if(step!=NativeStage33GuardianAction.Step.AIM||actions.size()>=16)return null;
   NativeStage33GuardianAction.Ally ally=null;NativeStage33GuardianAction.Hostile target=null;
   if(skill==NativeStage33GuardianAction.Skill.LINK||skill==NativeStage33GuardianAction.Skill.SHELTER){var a=ally(s.room(),t,3);if(a==null)return null;ally=new NativeStage33GuardianAction.Ally(a.original(),a.session(),a.life(),a.party(),a.revision(),a.consent(),a.room());}
   if(skill==NativeStage33GuardianAction.Skill.CHALLENGE){var hit=CorrectedNativeFirstContact.first(host.world,actor,s.room(),4);var room=CorrectedFieldCombatHost.room(host.server,actor,t);if(hit==null||room==null||!host.managed(actor,hit.target(),t)||host.defense==null||!host.defense.focusCurrent(host.world,actor,hit.target(),s.room().generation(),t))return null;var e=hit.target();target=new NativeStage33GuardianAction.Hostile(e,e.method_5667(),e.getPokemon().getUuid(),room.collider(),s.room().generation(),true,false);}
   var x=new NativeStage33GuardianAction.Input(event(cue),cue,skill,ally,target,true);actions.put(cue,new Action(x,due(cue)));return x;
  }
  public boolean accepted(NativeStage33GuardianAction.Scope s,NativeStage33GuardianAction.Input a,NativeStage33GuardianAction.Step step,int t){return a!=null&&a.same(input(s,a.cue(),a.skill(),step,t));}
  public boolean complete(NativeStage33GuardianAction.Scope s,NativeStage33GuardianAction.Skill skill,int t){return skill!=null&&s!=null&&s.same(current(host.server,host.world,actor,t));}
  public CorrectedGearCombatView.Verified gear(NativeStage33GuardianAction.Scope s,int t){return s!=null&&s.same(current(host.server,host.world,actor,t))?host.gear(actor,t):null;}
  public boolean exactAlly(NativeStage33GuardianAction.Scope s,NativeStage33GuardianAction.Ally a,int t){return a!=null&&s!=null&&s.same(current(host.server,host.world,actor,t))&&a.room()==s.room().generation()&&host.consent(actor,new PartyMember(a.original(),a.session(),a.life(),a.party(),a.revision(),a.consent(),a.room()),t);}
  public boolean exactHostile(NativeStage33GuardianAction.Scope s,NativeStage33GuardianAction.Hostile h,int t){var room=CorrectedFieldCombatHost.room(host.server,actor,t);return s!=null&&h!=null&&h.same(h)&&room!=null&&h.managed()==room.collider()&&h.room()==s.room().generation()&&host.managed(actor,h.original(),t)&&host.defense!=null&&host.defense.focusCurrent(host.world,actor,h.original(),h.room(),t);}
  public boolean exactGuard(NativeStage33GuardianAction.Scope s,Stage33GuardianGuardBank g,int t){return s!=null&&s.same(current(host.server,host.world,actor,t))&&g==host.guardianGuard;}
  public boolean exactFocus(NativeStage33GuardianAction.Scope s,NativeStage33GuardianFocus f,int t){return s!=null&&s.same(current(host.server,host.world,actor,t))&&f==host.focus;}
  public Object reserve(NativeStage33GuardianAction.Scope s,NativeStage33GuardianAction.Input a,NativeStage33GuardianAction.ShieldCustody shield,Object seat,int t){
   if(!accepted(s,a,NativeStage33GuardianAction.Step.FINISH,t)||host.defense==null||shield==null||seat==null||operations.size()>=16)return null;
   var proof=new Object();
   if(seat instanceof NativeStage33GuardianFocus.Seat focusSeat){
    if(host.focusWrites.size()>=128||a.hostile()==null||focusSeat.target()!=a.hostile().original())return null;
    var exact=new ClassFocusAction(host,gate,actor,focusSeat.target(),s,a.cue(),a.id(),t);var permit=host.defense.reserveFocus(exact);
    if(permit==null||!exact.originalCurrent(host.server,host.world,t)||!host.defense.focusRetained(permit,exact,t))return null;host.focusWrites.put(proof,new Source.FocusWrite(exact,permit));
   }
   operations.put(proof,new Reserved(s,a,shield,seat,t));return proof;
  }
  public boolean retained(NativeStage33GuardianAction.Scope s,NativeStage33GuardianAction.Input a,Object operation,int t){var r=operations.get(operation);if(r==null||r.tick!=t||!r.scope.same(s)||r.input!=a||!r.shield.current(host.world,actor,host.world.method_8510(),gear(s,t))||!accepted(s,a,NativeStage33GuardianAction.Step.FINISH,t))return false;
   if(r.seat instanceof NativeStage33GuardianFocus.Seat){var f=host.focusWrites.get(operation);return f!=null&&host.defense!=null&&host.defense.focusRetained(f.permit,f.action,t);}return true;}
 }
}
