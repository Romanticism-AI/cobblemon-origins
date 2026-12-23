package origins.huntxp;

import java.security.GeneralSecurityException;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Actual separately signed read-only progression profiles. No synthetic XP,
 * stock inventory grants or scoreboard-only authority. Native actor identity
 * is retained privately; immutable bytes can be delivered to an off-thread
 * journal without exporting the native actor or its inventory. */
public final class CorrectedProgressionProfileSource {
 public record Wire(byte[] raw,String tag){public Wire{raw=raw.clone();if(raw.length<1||raw.length>8192||tag==null||!tag.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("exact signed progression wire");}@Override public byte[] raw(){return raw.clone();}}
 public record Frame(UUID owner,UUID session,long observed,Wire freshOrigin,Wire reward,Wire ordinaryXp){
  public Frame{if(owner==null||session==null||owner.equals(session)||observed<0||reward==null||(freshOrigin==null)==(ordinaryXp==null))throw new IllegalArgumentException("exact earned or first-service branch");}
 }
 static final class Snapshot{
  final class_3222 actor;final Object session,handler;final Frame frame;final FiftyHuntXpNativeSave.DurableProof before;final FiftyHuntXpNativeSave.FirstService first;
  Snapshot(class_3222 p,Frame f,FiftyHuntXpNativeSave.DurableProof b,FiftyHuntXpNativeSave.FirstService a){actor=p;session=p.method_45163();handler=p.field_13987;frame=f;before=b;first=a;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedCharacterTalentUnit character;private final CorrectedOriginPrivateAdmission origin;
 private final byte[] rewardKey,xpKey,freshKey;private final String freshPin;
 private CorrectedProgressionProfileSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedCharacterTalentUnit c,CorrectedOriginPrivateAdmission o,byte[] r,byte[] x,byte[] a,String pin){server=s;world=w;fence=f;this.code=code;character=c;origin=o;rewardKey=r.clone();xpKey=x.clone();freshKey=a.clone();freshPin=pin;}
 static boolean distinct(byte[]... keys){return keys!=null&&keys.length==3&&Arrays.stream(keys).allMatch(k->k!=null&&k.length==32&&!Arrays.equals(k,new byte[32]))&&Arrays.stream(keys).map(HexFormat.of()::formatHex).distinct().count()==3;}
 public static CorrectedProgressionProfileSource candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedCharacterTalentUnit c,CorrectedOriginPrivateAdmission o,byte[] r,byte[] x,byte[] a,String pin){
  try{return !explicit||s==null||w==null||f==null||code==null||c==null||o==null||!s.method_18854()||s.method_3788()!=0||!f.accepts(s,f.scope())||!distinct(r,x,a)||!DungeonRewardCommitWire.sha(a).equals(pin)||!code.matchesActualClassOrigin(CorrectedProgressionProfileSource.class)||!code.matchesActualClassOrigin(CorrectedTalentHost.class)||!code.matchesActualClassOrigin(DungeonRewardFirstServiceProof.class)?null:new CorrectedProgressionProfileSource(s,w,f,code,c,o,r,x,a,pin);}catch(GeneralSecurityException|RuntimeException|LinkageError denied){return null;}
 }
 boolean boundTo(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,CorrectedCharacterTalentUnit character,CorrectedOriginPrivateAdmission origin,byte[] r,byte[] x,byte[] a){return s==server&&w==world&&f==fence&&c==code&&character==this.character&&origin==this.origin&&Arrays.equals(r,rewardKey)&&Arrays.equals(x,xpKey)&&Arrays.equals(a,freshKey);}
 private boolean actor(class_3222 p){return p!=null&&fence.accepts(server,fence.scope())&&code.matchesActualClassOrigin(getClass())&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,p);}
 private static Wire wire(DungeonRewardCommitWire.Wire v){return new Wire(v.raw(),v.mac());}
 Snapshot observe(class_3222 p){
  if(!actor(p)||fence.frozen(p.method_5667()))return null;long now=world.method_8510();
  try{UUID id=p.method_5667(),session=p.method_45163().comp_1085();var earned=character.progression(world,p,rewardKey,xpKey);var early=origin.currentCombat(p);if(earned!=null&&early!=null)return null;
   if(earned!=null){var f=new Frame(id,session,now,null,wire(earned.reward()),wire(earned.xp()));return actor(p)&&world.method_8510()==now&&!fence.frozen(id)?new Snapshot(p,f,earned.original().durable(),null):null;}
   if(early==null||!early.emptyTalent()||!"PAID".equals(early.durable().marker().phase()))return null;
   var first=DungeonRewardFirstServiceProof.currentFresh(early.reader(),world,p,early.durable());var wires=DungeonRewardFirstServiceProof.freshProfile(early.reader(),world,p,early.durable(),freshKey,freshPin,rewardKey);
   if(first==null||wires==null||!first.originFreshSha().equals(DungeonRewardCommitWire.sha(wires.origin()))||!actor(p)||world.method_8510()!=now||fence.frozen(id))return null;
   return new Snapshot(p,new Frame(id,session,now,new Wire(wires.origin(),wires.originMac()),wire(wires.reward()),null),null,first);
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){return null;}
 }
 /** Public signed native projection, not a mutation or authority to write. */
 public Frame current(class_3222 p){var x=observe(p);return x==null?null:x.frame;}
 boolean exactActor(Snapshot q,CorrectedOwnerPermit.Plan p,CorrectedNativeOwnerFence.WriteToken write){
  if(q==null||p==null||!actor(q.actor)||q.actor.method_45163()!=q.session||q.actor.field_13987!=q.handler||!q.frame.owner().equals(p.owner())||!q.frame.session().equals(p.session())||!fence.scope().world().equals(p.world())||!fence.scope().deployment().equals(p.deployment())||!fence.scope().stage().equals(p.stage())||!fence.scope().geometry().equals(p.geometry())||!fence.scope().packset().equals(p.packset())||!Set.of("DUNGEON_REWARD","XP").contains(p.lane())||q.first!=null&&!"DUNGEON_REWARD".equals(p.lane()))return false;
  long now=world.method_8510();if(now<q.frame.observed()||now-q.frame.observed()>40||now>p.expires())return false;
  return write==null?(fence.reservedExact(q.actor,p)||fence.startedExactUnclaimed(q.actor,p)):write.plan().equals(p)&&fence.stillFrozen(write);
 }
 /** Validate same pre-write real saved marker after independent reservation.
  * Never turns a signed historic profile into authority for a different owner,
  * session, lane, native actor, or changed inventory/profile. */
 boolean retainedBefore(Snapshot q,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(!exactActor(q,plan,write))return false;
  try{
   if(q.before!=null){var current=character.retainedEarnedProof(world,q.actor,plan,write);return current!=null&&DungeonRewardCommitWire.profileSha(q.before.mark()).equals(current.fields().get("nativeProfileSha"))&&q.before.playerFileSha().equals(current.fields().get("playerFileSha"))&&exactActor(q,plan,write);}
   if(q.first==null||!q.first.validAt(world.method_8510()))return false;
   var b=origin.retainedRewardSource(q.actor,plan,write);if(b==null||!b.emptyTalent())return false;var d=b.durable();
   return "PAID".equals(d.marker().phase())&&d.marker().revision()==5&&q.first.profileSha().equals(d.marker().digest())&&q.first.fileSha().equals(d.fileSha())&&q.first.originWitness().equals(d.originWitness())&&exactActor(q,plan,write);
  }catch(GeneralSecurityException|RuntimeException|LinkageError denied){return false;}
 }
}
