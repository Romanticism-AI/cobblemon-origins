package origins.huntxp;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
import origins.wilddrops.*;
/** Concrete actual native DROP source: current authenticated unified class
 * profile + exact original signed progression frame; separately signed worker
 * control already derived from native ordinary ingress and immutable roll.
 * No client claim, score, native reroll or generic owner permit. */
public final class CorrectedDropNativeSource implements CorrectedDropHostTransport.Authority{
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedOriginScope scope;private final UUID boot;
 private final CorrectedUnifiedProfileSource unified;private final CorrectedProgressionProfileSource progression;private final CorrectedDropNativeMailbox mailbox;private final byte[] progressionIngress;private final Thread game;private final Path playerdata;private final Map<UUID,Long> lastProfiles=new HashMap<>();
 private CorrectedDropNativeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedOriginScope sc,UUID boot,CorrectedUnifiedProfileSource unified,CorrectedProgressionProfileSource progression,CorrectedDropNativeMailbox mailbox,byte[] ingress){server=s;world=w;fence=f;this.code=code;scope=sc;this.boot=boot;this.unified=unified;this.progression=progression;this.mailbox=mailbox;progressionIngress=ingress.clone();game=Thread.currentThread();playerdata=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize();}
 public static CorrectedDropNativeSource candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedOriginScope sc,UUID boot,CorrectedUnifiedProfileSource unified,CorrectedProgressionProfileSource progression,CorrectedDropNativeMailbox mailbox,byte[] ingress,Map<String,String> hostPins){
  try{if(!explicit||s==null||w==null||f==null||code==null||sc==null||!sc.exact()||boot==null||unified==null||progression==null||mailbox==null||ingress==null||ingress.length!=32||Arrays.equals(ingress,new byte[32])||!s.method_18854()||s.method_3788()!=0||!f.accepts(s,f.scope())||!sc.world().equals(f.scope().world())||!sc.deployment().equals(f.scope().deployment())||!sc.stage().equals(f.scope().stage())||!sc.archive().equals(f.scope().geometry())||!sc.packset().equals(f.scope().packset())||!mailbox.exact(f.scope(),boot,Thread.currentThread(),hostPins)||Set.of(mailbox.ingressPin(),mailbox.controlPin()).contains(DungeonRewardCommitWire.sha(ingress))||hostPins.containsValue(DungeonRewardCommitWire.sha(ingress))||!code.matchesActualClassOrigin(CorrectedDropNativeSource.class)||!code.matchesActualClassOrigin(CorrectedDropNativeMailbox.class)||!code.matchesActualClassOrigin(CorrectedProgressionProfileSource.class)||!code.matchesActualClassOrigin(CorrectedUnifiedProfileSource.class))return null;return new CorrectedDropNativeSource(s,w,f,code,sc,boot,unified,progression,mailbox,ingress);}catch(Exception|LinkageError denied){return null;}
 }
 /** Attach once from independent native I/O constructor thread, never game. */
 public boolean attachTransport(CorrectedDropHostTransport transport){return mailbox.attach(transport);}
 public boolean reviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,Full43RuntimeCodeWitness.Witness proof,String book,String policy,Map<String,String> independentPins){return s==server&&w==world&&fence.scope().equals(exact)&&proof==code&&fence.accepts(s,exact)&&code.matchesActualClassOrigin(getClass())&&mailbox.exact(exact,boot,game,independentPins)&&book!=null&&book.matches("[a-f0-9]{64}")&&policy!=null&&policy.matches("[a-f0-9]{64}");}
 public boolean current(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,long tick){return s==server&&w==world&&Thread.currentThread()==game&&server.method_18854()&&world.method_8503()==server&&fence.accepts(server,exact)&&world.method_8510()==tick&&mailbox.touch(tick);}
 private record Profile(CorrectedCaptureActorGate.Profile exact,CorrectedProgressionProfileSource.Frame progression){}
 private Profile profile(class_3222 actor,long now){
  if(Thread.currentThread()!=game||actor==null||fence.frozen(actor.method_5667())||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,actor)||world.method_8510()!=now)return null;
  int t=server.method_3780();var a=unified.current(world,actor,t);var p=progression.current(actor);var b=unified.current(world,actor,t);
  if(a==null||b==null||p==null||!a.nativeProfile().sameLoadout(b.nativeProfile())||a.life()!=b.life()||a.admittedSession()!=b.admittedSession()||a.combatProfile()!=b.combatProfile()||a.room()!=b.room()||!p.owner().equals(actor.method_5667())||!p.session().equals(actor.method_45163().comp_1085())||p.observed()!=now||a.nativeProfile().originOnly()!=(p.freshOrigin()!=null))return null;
  var doc=JsonParser.parseString(new String(p.reward().raw(),StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();if(!a.nativeProfile().nativeProfileSha().equals(doc.get("nativeProfileSha").getAsString())||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,actor)||fence.frozen(actor.method_5667())||world.method_8510()!=now)return null;
  return new Profile(a,p);
 }
 @Override public void pumpNative(long tick){
  if(!current(server,world,fence.scope(),tick))return;
  for(var owner:mailbox.demand()){long last=lastProfiles.getOrDefault(owner,-1L);if(last>=0&&tick-last<5)continue;var p=server.method_3760().method_14602(owner);
   try{var a=profile(p,tick);if(a==null)continue;var wire=CorrectedProgressionWire.frame(scope,boot,a.progression,progressionIngress);if(wire==null)continue;
    Map<String,Object> detail=Map.of("owner",owner.toString(),"session",a.progression.session().toString(),"profileSha",a.exact.nativeProfile().nativeProfileSha(),"profileRevision",a.exact.nativeProfile().profileRevision(),"talentRevision",a.exact.nativeProfile().talentRevision(),"progression",Map.of("raw",HexFormat.of().formatHex(wire.raw()),"tag",wire.mac()));
    if(mailbox.publish("PROFILE",tick,detail,owner,true))lastProfiles.put(owner,tick);
   }catch(Exception|LinkageError denied){}
  }lastProfiles.keySet().retainAll(mailbox.demand());
 }
 @Override public boolean exactQuoteWire(UUID nonce,byte[] raw,byte[] tag){var r=mailbox.row(nonce);return Thread.currentThread()==game&&r!=null&&Set.of("QUOTED","PROJECTED").contains(r.state())&&Arrays.equals(raw,r.quote().raw())&&Arrays.equals(tag,r.quote().tag());}
 public boolean currentQuote(MinecraftServer s,class_3218 w,class_3222 actor,UUID owner,UUID session,UUID nonce,long tick){
  if(!current(s,w,fence.scope(),tick)||actor==null||actor.method_45163()==null||owner==null||session==null||!owner.equals(actor.method_5667())||!session.equals(actor.method_45163().comp_1085()))return false;
  try{var r=mailbox.row(nonce);var p=profile(actor,tick);return r!=null&&r.owner().equals(owner)&&r.session().equals(session)&&Set.of("QUOTED","PROJECTED").contains(r.state())&&p!=null&&r.profileSha().equals(p.exact.nativeProfile().nativeProfileSha());}catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean currentReservation(class_3222 actor,CorrectedOwnerPermit.Plan plan,long tick){
  if(plan==null||!current(server,world,fence.scope(),tick)||actor==null||actor.method_45163()==null||!plan.owner().equals(actor.method_5667())||!plan.session().equals(actor.method_45163().comp_1085()))return false;
  try{var r=mailbox.row(plan.nonce());var p=profile(actor,tick);return r!=null&&"RESERVED".equals(r.state())&&r.authority()!=null&&r.authority().plan().equals(plan)&&p!=null&&r.profileSha().equals(p.exact.nativeProfile().nativeProfileSha());}catch(RuntimeException|LinkageError denied){return false;}
 }
 public boolean priorSettled(UUID owner,String previousPlan,String nextPlan){var r=mailbox.owner(owner);return Thread.currentThread()==game&&r!=null&&Objects.equals(r.previousPlan(),previousPlan)&&r.authority()!=null&&r.authority().plan().intent().equals(nextPlan)&&Set.of("STARTED","QUARANTINED").contains(r.state());}
 public boolean durableFrozen(UUID owner,UUID nonce,String intent){var r=mailbox.row(nonce);return r!=null&&r.owner().equals(owner)&&r.authority()!=null&&r.authority().plan().intent().equals(intent)&&Set.of("STARTED","QUARANTINED").contains(r.state());}
 private boolean event(String kind,CorrectedOwnerPermit.Plan p,long nativeTick){if(Thread.currentThread()==game||p==null)return false;var r=mailbox.retained(p.nonce());if(r==null||r.authority()==null||!r.authority().plan().equals(p)||r.permit()==null)return false;
  return mailbox.publish(kind,nativeTick,Map.of("owner",p.owner().toString(),"nonce",p.nonce().toString(),"intent",p.intent(),"permit",Map.of("raw",HexFormat.of().formatHex(r.permit().raw()),"tag",HexFormat.of().formatHex(r.permit().tag()))),p.owner(),false);
 }
 public boolean reservedObserved(CorrectedOwnerPermit.Plan p,long nativeTick){var r=mailbox.row(p.nonce());return r!=null&&r.authority()!=null&&"RESERVED".equals(r.authority().phase())&&p.observed()<=nativeTick&&nativeTick<=p.expires()&&event("FROZEN",p,nativeTick);}
 @Override public boolean unstartedObserved(CorrectedOwnerPermit.Plan p,long nativeTick){var r=mailbox.retained(p.nonce());return r!=null&&r.authority()!=null&&"RESERVED".equals(r.authority().phase())&&nativeTick>p.expires()&&event("UNSTARTED",p,nativeTick);}
 @Override public boolean releasedObserved(CorrectedOwnerPermit.Plan p,long nativeTick){var r=mailbox.retained(p.nonce());return r!=null&&r.authority()!=null&&Set.of("SETTLED","EXPIRED").contains(r.authority().phase())&&event("RELEASED",p,nativeTick);}
 @Override public boolean neverInstalledObserved(CorrectedOwnerPermit.Plan p,long nativeTick){var r=mailbox.retained(p.nonce());return r!=null&&r.authority()!=null&&"RESERVED".equals(r.authority().phase())&&nativeTick>p.expires()&&event("UNSTARTED_NO_INSTALL",p,nativeTick);}
 @Override public boolean expiredQuote(UUID nonce){var r=mailbox.row(nonce);return Thread.currentThread()==game&&r!=null&&"EXPIRED".equals(r.state())&&r.permit()==null;}
 public Path playerdata(class_3218 w){return w==world?playerdata:null;}
 public void uncertain(UUID owner,UUID nonce){var r=mailbox.retained(nonce);if(r!=null&&r.owner().equals(owner)&&r.authority()!=null)event("UNCERTAIN",r.authority().plan(),Math.max(0,mailbox.nativeTick()));}
 @Override public void retireNative(){mailbox.close();lastProfiles.clear();}
}
