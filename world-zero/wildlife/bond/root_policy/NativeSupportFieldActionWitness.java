package origins.partybond.root;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
/** Sealed exact originally dispatched selected support-root direct hit.
 * No arbitrary skill, amount, target, role, or packet identity. */
public final class NativeSupportFieldActionWitness{
 enum Ability{
  RAZOR(Skill.CORRECTED_TURTWIG_RAZOR_LEAF,"F061","cobblemon:turtwig",Role.GUARDIAN,6,"grass",88,4,100,6),
  PEBBLE(Skill.SOUTH_PEBBLE_TAP,"F074","cobblemon:happiny",Role.PRIEST,5,"normal",85,4,80,11);
  final Skill skill;final String family,species,affinity;final Role role;final int roleId,percent,cast,cd;final double range;
  Ability(Skill k,String f,String s,Role r,int id,String a,int pct,int cast,int cd,double range){skill=k;family=f;species=s;role=r;roleId=id;affinity=a;percent=pct;this.cast=cast;this.cd=cd;this.range=range;}
  int nominal(int b){return b>0&&b<=2125?b*percent/100:0;}
  float amount(int b){double n=nominal(b)/1000.0;float x=(float)n;return x>n?Math.nextDown(x):x;}
  boolean selected(CorrectedRootBondEligibility.Verified a){var affinity=a==null?null:a.nativeAffinity();return a!=null&&a.role()==role&&family.equals(a.family())&&species.equals(a.species())&&affinity!=null&&this.affinity.equals(affinity.name());}
  static Ability of(Skill k){for(var a:values())if(a.skill==k)return a;return null;}
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final Ability ability;
 private final Scope original;private final Object cue,evaluator;private final PokemonEntity target;private final int tick,base,level;private final class_1282 source;
 private NativeSupportFieldActionWitness(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Ability a,Scope original,Object cue,Object evaluator,PokemonEntity target,int t,int base,int lv,class_1282 source){server=s;world=w;actor=p;gate=g;ability=a;this.original=original;this.cue=cue;this.evaluator=evaluator;this.target=target;tick=t;this.base=base;level=lv;this.source=source;}
 static NativeSupportFieldActionWitness exact(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Ability a,Scope original,Object cue,Object evaluator,PokemonEntity target,int t,class_1282 source){
  if(s==null||w==null||p==null||g==null||a==null||original==null||cue==null||evaluator==null||target==null||source==null)return null;var b=g.bondBase(cue,a.skill,Phase.FINISH,t);if(b==null||b.evaluator()!=evaluator||!CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN.equals(b.policySha())||b.role()!=a.roleId)return null;
  var v=new NativeSupportFieldActionWitness(s,w,p,g,a,original,cue,evaluator,target,t,b.milliB(),b.level(),source);return v.current(s,w,p,target,source,v.amount(),t)?v:null;
 }
 public boolean current(MinecraftServer s,class_3218 w,class_3222 p,PokemonEntity e,class_1282 src,float amount,int t){
  if(s!=server||w!=world||p!=actor||e!=target||src!=source||t!=tick||!s.method_18854()||s.method_3780()!=t||!gate.boundTo(s,w,p)||!gate.fieldV2(t)||!gate.dispatchWitness(cue,ability.skill,Phase.FINISH,t)||src.method_5526()!=p||src.method_5529()!=p||!src.method_49708(class_8111.field_42320)||amount!=amount())return false;
  var fresh=gate.selectedScopeRead(t);var selected=gate.selectedBond(t);var b=gate.bondBase(cue,ability.skill,Phase.FINISH,t);
  return fresh!=null&&original.same(fresh)&&ability.selected(selected)&&selected.matches(fresh,t)&&b!=null&&b.evaluator()==evaluator&&b.milliB()==base&&b.level()==level&&b.role()==ability.roleId;
 }
 public static final class Readback{
  private final NativeSupportFieldActionWitness original;private final NativeWildDamageEvidence.Evidence evidence;
  private Readback(NativeSupportFieldActionWitness original,NativeWildDamageEvidence.Evidence evidence){this.original=original;this.evidence=evidence;}
  public boolean same(NativeSupportFieldActionWitness a,PokemonEntity e,class_3218 w,int t,float before,float after,float absBefore,float absAfter,int pokemonBefore,int pokemonAfter){return a==original&&e==original.target&&w==original.world&&t==original.tick&&evidence.fieldKey().entity()==e&&evidence.fieldKey().tick()==t&&evidence.worldHealthBefore()==before&&evidence.worldHealthAfter()==after&&evidence.fieldKey().abs()==absBefore&&evidence.worldAbsorptionAfter()==absAfter&&evidence.pokemonHealthBefore()==pokemonBefore&&evidence.pokemonHealthAfter()==pokemonAfter&&!evidence.battleHpProven()&&!evidence.captureWeakeningProven()&&!evidence.persistentPokemonHpProven();}
 }
 static Readback readback(NativeSupportFieldActionWitness a,NativeWildDamageEvidence.Evidence e){return a!=null&&e!=null&&!e.battleHpProven()&&!e.captureWeakeningProven()&&!e.persistentPokemonHpProven()?new Readback(a,e):null;}
 public class_3222 actor(){return actor;}public PokemonEntity target(){return target;}public class_1282 source(){return source;}public int tick(){return tick;}
 public String family(){return ability.family;}public String species(){return ability.species;}public String affinity(){return ability.affinity;}public int role(){return ability.roleId;}public String skill(){return ability.skill.name();}public UUID specimen(){return original.specimen();}public int level(){return level;}public int baseMilliB(){return base;}public int nominalMilliDamage(){return ability.nominal(base);}public float amount(){return ability.amount(base);}
}
