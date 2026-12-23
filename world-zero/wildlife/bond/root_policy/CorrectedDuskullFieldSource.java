package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedFieldCombatHost;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** Concrete first F041 authority from exact current original cue + separately retained native field encounter.
 * Gaze only; no fabricated Grave Stand/Frisk incoming events, battle authority, or gear multiplier.
 */
final class CorrectedDuskullFieldSource implements NativeCorrectedDuskullGaze.Authority {
 private record ActionRow(NativeCorrectedDuskullGaze.Action exact,int first,int due){}
 private record Write(NativeFieldActionWitness witness,CorrectedFieldCombatHost.Permit nativePermit,NativeCorrectedDuskullGaze.Permit typed,int tick){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;
 private final IdentityHashMap<Object,ActionRow> actions=new IdentityHashMap<>();private final IdentityHashMap<NativeCorrectedDuskullGaze.Permit,Write> writes=new IdentityHashMap<>();private final Object observer=new Object();
 private CorrectedDuskullFieldSource(MinecraftServer s,class_3218 w,class_3222 a,PrivateNativeCombatInputGate g){server=s;world=w;actor=a;gate=g;}
 static NativeCorrectedDuskullGaze candidateOnly(MinecraftServer s,class_3218 w,class_3222 a,PrivateNativeCombatInputGate gate,CorrectedDuskullCooldownLedger ledger,UUID worldId,Path roots,Path catalog)throws IOException{
  if(s==null||w==null||a==null||gate==null||!s.method_18854()||!gate.boundTo(s,w,a)||!CorrectedFieldCombatHost.transformed())throw new IOException("exact separate field-combat source unavailable");
  var source=new CorrectedDuskullFieldSource(s,w,a,gate);return NativeCorrectedDuskullGaze.candidateOnly(true,s,w,a,gate,source,ledger,worldId,roots,catalog);
 }
 /** Immutable reviewed input preparation. No field host or game profile is manufactured. */
 static final class Prepared{
  private final Thread game;private final UUID world;private final RootBondPolicy roots;private final CorrectedDuskullCooldownLedger ledger;
  private Prepared(Thread game,UUID world,RootBondPolicy roots,CorrectedDuskullCooldownLedger ledger){this.game=game;this.world=world;this.roots=roots;this.ledger=ledger;}
  boolean currentThread(){return Thread.currentThread()==game;}
  UUID world(){return world;}CorrectedDuskullCooldownLedger ledger(){return ledger;}
  boolean sameRoots(RootBondPolicy other){return other!=null&&roots.entries().equals(other.entries());}
 }
 static Prepared prepare(boolean explicit,Thread game,UUID world,Path roots,Path catalog,CorrectedDuskullCooldownLedger ledger)throws IOException{
  if(!explicit||game==null||Thread.currentThread()==game||world==null||ledger==null||!ledger.boundWorld(world)||catalog==null||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("exact offline Duskull field preparation required");
  var r=RootBondPolicy.readExact(roots);return new Prepared(game,world,r,ledger);
 }
 static NativeCorrectedDuskullGaze candidatePrepared(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Prepared prepared,int t){
  if(s==null||w==null||p==null||g==null||prepared==null||!prepared.currentThread()||!s.method_18854()||s.method_3780()!=t||!g.fieldV2(t)||!CorrectedFieldCombatHost.transformed()||CorrectedFieldCombatHost.room(s,p,t)==null)return null;
  return NativeCorrectedDuskullGaze.fromFieldPrepared(s,w,p,g,new CorrectedDuskullFieldSource(s,w,p,g),prepared);
 }
 private boolean live(int t){return server.method_18854()&&server.method_3780()==t&&gate.boundTo(server,world,actor)&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&world.method_8503()==server;}
 public NativeCorrectedDuskullGaze.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t){
  if(s!=server||w!=world||p!=actor||!live(t))return null;var root=gate.selectedScopeRead(t);var selected=gate.selectedBond(t);var room=CorrectedFieldCombatHost.room(s,p,t);
  if(root==null||selected==null||room==null||selected.role()!=Role.GUARDIAN||!"F041".equals(selected.family())||!(root.affinity() instanceof CorrectedBondDeck.Affinity a)||!a.valid()||!a.name().equals("ghost"))return null;
  var geometry=new NativeLitwickWicklight.Room(root.room(),room.collider(),new V(room.minX(),room.minY(),room.minZ()),new V(room.maxX(),room.maxY(),room.maxZ()));
  return new NativeCorrectedDuskullGaze.Scope(root,geometry,true);
 }
 private boolean scope(NativeCorrectedDuskullGaze.Scope s,int t){return s!=null&&s.same(current(server,world,actor,t));}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private PokemonEntity first(NativeCorrectedDuskullGaze.Scope s,int t){
  if(!scope(s,t))return null;var eye=v(actor.method_33571());var look=v(actor.method_5828(1));if(!eye.valid()||!look.valid())return null;
  var end=new V(eye.x()+7*look.x(),eye.y()+7*look.y(),eye.z()+7*look.z());var box=new class_238(Math.min(eye.x(),end.x())-.001,Math.min(eye.y(),end.y())-.001,Math.min(eye.z(),end.z())-.001,Math.max(eye.x(),end.x())+.001,Math.max(eye.y(),end.y())+.001,Math.max(eye.z(),end.z())+.001);
  class_1297 first=null;double nearest=Double.POSITIVE_INFINITY;boolean tie=false;
  for(var e:world.method_8333(actor,box,x->x instanceof class_1309&&x.method_5805())){
   var b=e.method_5829();var at=NativeVanilliteIceBeam.contact(eye,look,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),7);
   if(at==null)continue;double d=eye.distance2(at);
   if(d<nearest){nearest=d;first=e;tie=false;}else if(d==nearest)tie=true;
  }
  return !tie&&first instanceof PokemonEntity p&&managedHostile(s,p,t)&&eye.equals(v(actor.method_33571()))&&look.equals(v(actor.method_5828(1)))?p:null;
 }
 private boolean dispatch(Object cue,NativeCorrectedDuskullGaze.Ability k,NativeCorrectedDuskullGaze.Step step,int t){return cue!=null&&k==NativeCorrectedDuskullGaze.Ability.GAZE&&step!=null&&gate.dispatchWitness(cue,Skill.CORRECTED_DUSKULL_GAZE,step==NativeCorrectedDuskullGaze.Step.AIM?Phase.START:Phase.FINISH,t);}
 public NativeCorrectedDuskullGaze.Action action(NativeCorrectedDuskullGaze.Scope s,Object cue,NativeCorrectedDuskullGaze.Ability k,NativeCorrectedDuskullGaze.Step step,int t){
  if(!scope(s,t)||!dispatch(cue,k,step,t))return null;actions.values().removeIf(v->t>v.due||t<v.first);writes.values().removeIf(w->w.tick!=t);
  var base=gate.bondBase(cue,Skill.CORRECTED_DUSKULL_GAZE,step==NativeCorrectedDuskullGaze.Step.AIM?Phase.START:Phase.FINISH,t);if(base==null||!base.policySha().equals(CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN))return null;
  var old=actions.get(cue);if(old!=null)return old.exact.evaluator()==base.evaluator()&&old.exact.milliB()==base.milliB()&&(step==NativeCorrectedDuskullGaze.Step.AIM?t==old.first:t==old.due)&&managedHostile(s,old.exact.target(),t)?old.exact:null;
  if(step!=NativeCorrectedDuskullGaze.Step.AIM||actions.size()>=16)return null;var target=first(s,t);if(target==null||!CorrectedFieldCombatHost.availableFor(server,actor,target,t,5))return null;
  var a=new NativeCorrectedDuskullGaze.Action(UUID.randomUUID(),cue,k,target,base.milliB(),base.evaluator(),true);actions.put(cue,new ActionRow(a,t,t+5));return a;
 }
 public boolean accepted(NativeCorrectedDuskullGaze.Scope s,NativeCorrectedDuskullGaze.Action a,NativeCorrectedDuskullGaze.Step phase,int t){if(a==null||!scope(s,t)||!dispatch(a.cue(),a.ability(),phase,t))return false;var row=actions.get(a.cue());return row!=null&&row.exact==a&&(phase==NativeCorrectedDuskullGaze.Step.AIM?row.first==t:row.due==t)&&managedHostile(s,a.target(),t);}
 public boolean managedHostile(NativeCorrectedDuskullGaze.Scope s,PokemonEntity e,int t){return s!=null&&e!=null&&CorrectedFieldCombatHost.controlled(server,actor,e,t)==e;}
 public NativeCorrectedDuskullGaze.Permit reserve(NativeCorrectedDuskullGaze.Scope s,NativeCorrectedDuskullGaze.Action a,NativeCorrectedDuskullGaze.Contact c,class_1282 src,float amount,int t){
  if(!accepted(s,a,NativeCorrectedDuskullGaze.Step.FINISH,t)||c==null||c.target()!=a.target()||writes.size()>=1)return null;var witness=NativeFieldActionWitness.gaze(gate,a.cue(),a.target(),amount,t);
  var nativePermit=witness==null?null:CorrectedFieldCombatHost.reserve(server,actor,a.target(),src,amount,witness,t);if(nativePermit==null)return null;
  var p=new NativeCorrectedDuskullGaze.Permit(UUID.randomUUID(),nativePermit,a,c,src,amount,t,true);writes.put(p,new Write(witness,nativePermit,p,t));return p;
 }
 public boolean retained(NativeCorrectedDuskullGaze.Permit p,int t){var w=writes.get(p);return w!=null&&w.typed==p&&w.tick==t&&CorrectedFieldCombatHost.retained(w.nativePermit,t);}
 public NativeCorrectedDuskullGaze.Receipt settled(NativeCorrectedDuskullGaze.Scope s,NativeCorrectedDuskullGaze.Permit p,NativeWildDamageEvidence.Evidence evidence,boolean accepted,int t){
  var w=writes.remove(p);if(w==null||w.typed!=p||w.tick!=t||!scope(s,t)||!CorrectedFieldCombatHost.settle(w.nativePermit,w.witness.proof(evidence),accepted,t))return null;
  actions.remove(p.action().cue());return new NativeCorrectedDuskullGaze.Receipt(observer,p,evidence,accepted,true,true);
 }
 public NativeCorrectedDuskullGaze.Incoming incoming(NativeCorrectedDuskullGaze.Scope s,class_1282 source,int t){return null;} // no actual original incoming observer mounted in this pilot
 public boolean inSight(NativeCorrectedDuskullGaze.Scope s,PokemonEntity e,int t){return false;}
 public boolean settledIncoming(NativeCorrectedDuskullGaze.Scope s,NativeCorrectedDuskullGaze.Incoming e,float stock,float adjusted,float before,float after,float absBefore,float absAfter,int t){return false;}
}
