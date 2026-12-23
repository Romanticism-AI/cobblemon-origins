package origins.partybond.root;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedSupportFieldCatalog;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** Exact selected Guardian/Priest canonical root attacks, one reviewed field
 * target only. Native stock hit/readback, no generic permission, no gear,
 * reward, threat, capture or other proc. */
final class NativeSupportBondFieldStrike{
 enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
 interface Host{
  NativeLitwickWicklight.Room room(MinecraftServer s,class_3222 actor,int t);
  CorrectedSupportFieldCatalog.Root root(MinecraftServer s,class_3222 actor,int t);
  boolean managed(MinecraftServer s,class_3222 actor,PokemonEntity target,int t);
  boolean available(MinecraftServer s,class_3222 actor,PokemonEntity target,int t,int duration);
  Object reserve(MinecraftServer s,NativeSupportFieldActionWitness witness);
  boolean retained(Object permit,NativeSupportFieldActionWitness witness);
  boolean settle(Object permit,NativeSupportFieldActionWitness witness,NativeSupportFieldActionWitness.Readback evidence,boolean accepted);
 }
 private record Pending(Scope scope,NativeLitwickWicklight.Room room,Object cue,Object evaluator,PokemonEntity target,CorrectedSupportFieldCooldownBridge.Request grant,int due,long saved){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final NativeSupportFieldActionWitness.Ability ability;private final CorrectedSupportFieldCooldownBridge cd;private final Host host;
 private Pending pending;private boolean retired,busy;
 NativeSupportBondFieldStrike(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,NativeSupportFieldActionWitness.Ability a,CorrectedSupportFieldCooldownBridge cd,Host host){server=s;world=w;actor=p;gate=g;ability=a;this.cd=cd;this.host=host;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&s==server&&w==world&&p==actor&&gate.boundTo(s,w,p);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&actor.method_5805()&&!actor.method_31481()&&actor.method_37908()==world&&gate.fieldV2(t)&&t>=0&&t<Integer.MAX_VALUE-ability.cd;}
 private Scope exact(int t){if(!live(t))return null;var selected=gate.selectedBond(t);var b=gate.selectedScopeRead(t);var rule=host.root(server,actor,t);
  return b!=null&&ability.selected(selected)&&selected.matches(b,t)&&rule!=null&&rule.family().equals(ability.family)&&rule.species().equals(ability.species)&&rule.role()==ability.roleId&&rule.skill().equals(ability.skill.name())&&rule.affinity().equals(ability.affinity)&&rule.percent()==ability.percent&&rule.castTicks()==ability.cast&&rule.cooldownTicks()==ability.cd&&rule.range()==ability.range?b:null;}
 private boolean loaded(NativeLitwickWicklight.Room room,V eye,V end){var lo=new V(Math.min(eye.x(),end.x())-.7,Math.min(eye.y(),end.y())-.7,Math.min(eye.z(),end.z())-.7);var hi=new V(Math.max(eye.x(),end.x())+.7,Math.max(eye.y(),end.y())+.7,Math.max(eye.z(),end.z())+.7);if(!room.contains(lo)||!room.contains(hi))return false;
  for(int x=(int)Math.floor(lo.x())>>4;x<=((int)Math.floor(hi.x())>>4);x++)for(int z=(int)Math.floor(lo.z())>>4;z<=((int)Math.floor(hi.z())>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
 private PokemonEntity target(NativeLitwickWicklight.Room room,int t){
  if(room==null)return null;
  if(ability==NativeSupportFieldActionWitness.Ability.PEBBLE){var x=CorrectedNativeFirstContact.first(world,actor,room,ability.range);return x!=null&&host.managed(server,actor,x.target(),t)?x.target():null;}
  var eye=CorrectedNativeFirstContact.v(actor.method_33571());var gaze=CorrectedNativeFirstContact.v(actor.method_5828(1));var end=new V(eye.x()+6*gaze.x(),eye.y()+6*gaze.y(),eye.z()+6*gaze.z());if(!loaded(room,eye,end))return null;
  var box=new class_238(Math.min(eye.x(),end.x())-.7,Math.min(eye.y(),end.y())-.7,Math.min(eye.z(),end.z())-.7,Math.max(eye.x(),end.x())+.7,Math.max(eye.y(),end.y())+.7,Math.max(eye.z(),end.z())+.7);
  PokemonEntity found=null;for(var nativeEntity:world.method_8333(actor,box,e->e instanceof PokemonEntity)){var e=(PokemonEntity)nativeEntity;
   if(!CorrectedNativeFirstContact.wild(world,e))continue;var at=NativeCorrectedTurtwigRazorLeaf.contact(eye,gaze,CorrectedNativeFirstContact.body(e));
   if(at==null||!CorrectedNativeFirstContact.ray(world,actor,room,eye,at))continue;if(!host.managed(server,actor,e,t))continue;
   if(found!=null)return null;found=e;
  }return found;
 }
 int due(Object cue){return pending!=null&&pending.cue==cue?pending.due:-1;}
 State cast(Cue cue,Phase phase,int t){
  if(!live(t)||busy||cue==null||(phase!=Phase.START&&phase!=Phase.FINISH)||!gate.dispatchWitness(cue,ability.skill,phase,t))return State.OFF;busy=true;
  try{var s=exact(t);if(s==null)return State.REFUSED;var r=host.room(server,actor,t);var base=gate.bondBase(cue,ability.skill,phase,t);if(r==null||r.generation()!=s.room()||base==null||base.role()!=ability.roleId||!CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN.equals(base.policySha()))return State.REFUSED;
   var target=target(r,t);if(target==null)return State.REFUSED;long saved=world.method_8510();
   if(phase==Phase.START){if(pending!=null||!host.available(server,actor,target,t,ability.cast))return State.REFUSED;var grant=cd.reserve(cue.request().id(),actor.method_5667(),s.specimen(),saved);if(grant==null)return State.REFUSED;pending=new Pending(s,r,cue,base.evaluator(),target,grant,t+ability.cast,saved);return State.WINDUP;}
   var old=pending;pending=null;if(old==null)return State.REFUSED;
   if(old.cue!=cue||old.due!=t||old.saved+ability.cast!=saved||!old.scope.same(s)||!old.room.equals(r)||old.target!=target||old.evaluator!=base.evaluator()||!cd.ready(old.grant,saved)){cd.cancel(old.grant,false);return State.REFUSED;}
   var source=actor.method_48923().method_48802(actor);var witness=NativeSupportFieldActionWitness.exact(server,world,actor,gate,ability,s,cue,base.evaluator(),target,t,source);
   if(witness==null){cd.cancel(old.grant,false);return State.REFUSED;}var permit=host.reserve(server,witness);if(permit==null){cd.cancel(old.grant,false);return State.REFUSED;}
   if(!cd.claim(old.grant,saved)||!host.retained(permit,witness)){cd.cancel(old.grant,true);revoke();return State.UNKNOWN;}
   var before=NativeWildDamageEvidence.observe(world,target,t,true);if(before==null){cd.cancel(old.grant,true);revoke();return State.UNKNOWN;}
   boolean accepted=target.method_5643(source,witness.amount());var after=NativeWildDamageEvidence.observe(world,target,t,false);var evidence=NativeWildDamageEvidence.settle(before,after);
   if(evidence==null||!cd.retained(old.grant,saved)){cd.cancel(old.grant,true);revoke();return State.UNKNOWN;}
   boolean miss=!accepted&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
   if(!miss&&!NativeRattataSuckerPunch.confirmed(accepted,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),witness.amount())||!host.settle(permit,witness,NativeSupportFieldActionWitness.readback(witness,evidence),accepted)||!cd.finish(old.grant,saved)){cd.cancel(old.grant,true);revoke();return State.UNKNOWN;}
   return miss?State.CONSUMED:State.HIT;
  }catch(RuntimeException|LinkageError denied){revoke();return State.UNKNOWN;}finally{busy=false;}
 }
 void revoke(){if(server.method_18854()){retired=true;if(pending!=null){cd.cancel(pending.grant,false);pending=null;}}}
}
