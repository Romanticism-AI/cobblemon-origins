package origins.partybond.root;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** Explicit selected F001 only. Actual final post-absorption loss is observed
 * by the required native hook; only a separately exclusive retained encounter
 * and already durable one-shot cooldown claim can change the operand.
 * No current field-v1 F041 admission, stock battle or generic damage authority. */
final class NativeCorrectedSturdy {
 record Encounter(UUID id,Object identity) {boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&identity!=null;}}
 interface Authority{
  Encounter current(MinecraftServer s,class_3218 w,class_3222 p,PokemonEntity attacker,int tick);
  /** Must atomically consume already durable one-shot account+encounter custody without game-thread I/O. */
  Object claim(Original exact,long savedTick);
  boolean retained(Object grant,Original exact,long savedTick);
  boolean settled(Object grant,Original exact,float resultingNativeHp,float resultingNativeAbsorption,long savedTick);
  void uncertain(Object grant,Original exact);
 }
 static final class Prepared{
  private Prepared(){}
 }
 static Prepared prepareOffThread(boolean explicit,Thread game,Path review,Path canonicalDesign)throws IOException{
  if(!explicit||game==null||Thread.currentThread()==game)throw new IOException("separate F001 review required");NativeSturdyFinalLossPolicy.requireReview(review);if(canonicalDesign==null||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(canonicalDesign)))throw new IOException("exact canonical F001 design required");return new Prepared();
 }
 static final class Original{
  private final NativeCorrectedSturdy owner;private final Scope scope;private final CorrectedRootBondEligibility.Verified bond;private final Encounter encounter;
  private final PokemonEntity attacker;private final class_1282 source;private final UUID action;private final int tick;private final long savedTick;private final float hp,max,abs,loss,adjusted;
  private Original(NativeCorrectedSturdy c,Scope s,CorrectedRootBondEligibility.Verified b,Encounter e,PokemonEntity attacker,class_1282 src,int tick,long saved,float hp,float max,float abs,float loss,float adjusted){owner=c;scope=s;bond=b;encounter=e;this.attacker=attacker;source=src;action=UUID.randomUUID();this.tick=tick;savedTick=saved;this.hp=hp;this.max=max;this.abs=abs;this.loss=loss;this.adjusted=adjusted;}
  UUID action(){return action;}UUID encounterId(){return encounter.id();}Object encounterIdentity(){return encounter.identity();}UUID account(){return scope.account();}UUID specimen(){return scope.specimen();}Object session(){return scope.session();}Object profile(){return scope.profile();}Object life(){return scope.life();}class_3222 actor(){return owner.actor;}PokemonEntity attacker(){return attacker;}int tick(){return tick;}long savedTick(){return savedTick;}float beforeHp(){return hp;}float finalLoss(){return loss;}float adjustedLoss(){return adjusted;}
  boolean current(int t,long saved){return owner.exact(this,t,saved);}
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final Authority authority;
 private Original pending;private Object claim;private boolean retired,busy;
 private NativeCorrectedSturdy(MinecraftServer s,class_3218 w,class_3222 actor,PrivateNativeCombatInputGate gate,Authority authority){server=s;world=w;this.actor=actor;this.gate=gate;this.authority=authority;}
 static NativeCorrectedSturdy candidate(boolean explicit,MinecraftServer s,class_3218 w,class_3222 actor,PrivateNativeCombatInputGate gate,Authority authority,Prepared prepared,Full43RuntimeCodeWitness.Witness code,int tick){
  if(!explicit||prepared==null||s==null||w==null||actor==null||gate==null||!(authority instanceof CorrectedSturdyChargeBridge bridge)||code==null||!bridge.reviewed(code)||!s.method_18854()||s.method_3780()!=tick||!CorrectedSturdyDamageHook.transformed()||!code.matchesActualClassOrigin(NativeCorrectedSturdy.class)||!code.matchesActualClassOrigin(authority.getClass())||!code.matchesActualClassOrigin(CorrectedSturdyDamageHook.class))return null;
  var c=new NativeCorrectedSturdy(s,w,actor,gate,authority);return c.selection(tick)!=null&&CorrectedSturdyDamageHook.mount(s,w,actor,c)?c:null;
 }
 boolean exactOwner(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&s==server&&w==world&&p==actor&&gate.boundTo(s,w,p);}
 private CorrectedRootBondEligibility.Verified selection(int t){
  if(!exactOwner(server,world,actor)||!server.method_18854()||server.method_3780()!=t||world.method_8503()!=server||actor.method_37908()!=world||!actor.method_5805()||actor.method_31481()||actor.method_7325()||actor.method_7337()||actor.field_13987==null||actor.field_13987.method_32311()!=actor||server.method_3760().method_14602(actor.method_5667())!=actor||!gate.fieldV2(t))return null;
  var b=gate.selectedBond(t);var scope=gate.selectedScopeRead(t);var a=b==null?null:b.nativeAffinity();
  return b!=null&&scope!=null&&b.matches(scope,t)&&b.role()==Role.GUARDIAN&&"F001".equals(b.family())&&"cobblemon:geodude".equals(b.species())&&a!=null&&("rock".equals(a.name())||"ground".equals(a.name()))?b:null;
 }
 private PokemonEntity attacker(class_1282 src){if(src==null||!(src.method_5526() instanceof PokemonEntity e)||src.method_5529()!=e||!CorrectedNativeFirstContact.wild(world,e)||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return null;return e;}
 private boolean totem(){return actor.method_6047().method_31574(class_1802.field_8288)||actor.method_6079().method_31574(class_1802.field_8288);}
 private boolean exact(Original a,int t,long saved){
  if(a==null||a.owner!=this||a.tick!=t||a.savedTick!=saved||world.method_8510()!=saved||attacker(a.source)!=a.attacker||totem())return false;
  var fresh=selection(t);var scope=gate.selectedScopeRead(t);var e=authority.current(server,world,actor,a.attacker,t);
  return fresh!=null&&a.bond.sameLoadout(fresh)&&scope!=null&&a.scope.same(scope)&&e!=null&&e.valid()&&e.id().equals(a.encounter.id())&&e.identity()==a.encounter.identity()&&scope.room()==e.identity();
 }
 float finalLoss(class_1282 src,float stock,int t){
  if(busy||retired||pending!=null)return stock;busy=true;
  try{var b=selection(t);var s=gate.selectedScopeRead(t);var e=attacker(src);if(b==null||s==null||e==null)return stock;
   var room=authority.current(server,world,actor,e,t);if(room==null||!room.valid()||room.identity()!=s.room())return stock;
   float health=actor.method_6032(),max=actor.method_6063(),abs=actor.method_6067(),out=NativeSturdyFinalLossPolicy.adjusted(health,max,stock,totem(),true);if(out==stock||!Float.isFinite(abs)||abs<0)return stock;
   long saved=world.method_8510();var a=new Original(this,s,b,room,e,src,t,saved,health,max,abs,stock,out);if(!a.current(t,saved)||actor.method_6032()!=health||actor.method_6063()!=max||actor.method_6067()!=abs)return stock;
   var g=authority.claim(a,saved);if(g==null)return stock;pending=a;claim=g;
   if(!authority.retained(g,a,saved)||!a.current(t,saved)||actor.method_6032()!=health||actor.method_6067()!=abs){uncertain();return stock;}
   return out;
  }catch(RuntimeException|LinkageError failure){uncertain();return stock;}finally{busy=false;}
 }
 void returned(class_1282 src,int t){
  if(pending==null)return;var a=pending;var g=claim;
  try{if(busy||retired||src!=a.source||!a.current(t,a.savedTick)||!authority.retained(g,a,a.savedTick)||actor.method_6032()!=NativeSturdyFinalLossPolicy.RESULTING_HP||actor.method_6063()!=a.max||actor.method_6067()!=a.abs||!authority.settled(g,a,actor.method_6032(),actor.method_6067(),a.savedTick)){uncertain();return;}pending=null;claim=null;}
  catch(RuntimeException|LinkageError failure){uncertain();}
 }
 void uncertain(){if(pending!=null){try{authority.uncertain(claim,pending);}catch(RuntimeException|LinkageError rejected){}finally{pending=null;claim=null;retired=true;}}}
 void close(){if(server.method_18854()){uncertain();retired=true;CorrectedSturdyDamageHook.remove(server,world,actor,this);}}
}
