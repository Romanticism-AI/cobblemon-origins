package origins.partybond.root;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** Opaque exact actual selected F041 native FINISH cue, first separately reviewed field-combat pilot.
 * Independent native field admission must still supply a durable one-use ticket. No battle/capture authority.
 */
public final class NativeFieldActionWitness {
 private final PrivateNativeCombatInputGate gate;private final Object cue;private final PokemonEntity target;
 private final java.util.UUID specimen;private final CorrectedNativeCombatValueAuthority.Witness base;private final float amount;private final int tick;
 private NativeFieldActionWitness(PrivateNativeCombatInputGate gate,Object cue,PokemonEntity target,java.util.UUID specimen,CorrectedNativeCombatValueAuthority.Witness base,float amount,int tick){this.gate=gate;this.cue=cue;this.target=target;this.specimen=specimen;this.base=base;this.amount=amount;this.tick=tick;}
 static NativeFieldActionWitness gaze(PrivateNativeCombatInputGate gate,Object cue,PokemonEntity target,float amount,int tick){
  if(gate==null||cue==null||target==null)return null;var b=gate.bondBase(cue,Skill.CORRECTED_DUSKULL_GAZE,Phase.FINISH,tick);
  var selected=gate.selectedBond(tick);if(b==null||selected==null||!"F041".equals(selected.family())||!CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN.equals(b.policySha()))return null;
  double exact=NativeCorrectedDuskullGaze.nominal(b.milliB())/1000d;float expected=(float)exact;if(expected>exact)expected=Math.nextDown(expected);
  return expected>0&&expected==amount?new NativeFieldActionWitness(gate,cue,target,selected.specimen(),b,amount,tick):null;
 }
 public boolean current(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity target,float amount,int t){
  return this.target==target&&this.amount==amount&&tick==t&&gate.boundTo(s,w,actor)&&gate.dispatchWitness(cue,Skill.CORRECTED_DUSKULL_GAZE,Phase.FINISH,t)&&gate.bondBase(cue,Skill.CORRECTED_DUSKULL_GAZE,Phase.FINISH,t)==base;
 }
 public java.util.UUID specimen(){return specimen;}public String skill(){return "CORRECTED_DUSKULL_GAZE";}public String curve(){return base.policySha();}public int baseMilliB(){return base.milliB();}public int nominalMilliDamage(){return NativeCorrectedDuskullGaze.nominal(base.milliB());}public int level(){return base.level();}
 public static final class FieldProof{
  private final NativeFieldActionWitness owner;private final NativeWildDamageEvidence.Evidence nativeEvidence;
  private FieldProof(NativeFieldActionWitness w,NativeWildDamageEvidence.Evidence e){owner=w;nativeEvidence=e;}
  public boolean same(NativeFieldActionWitness w,PokemonEntity e,class_3218 world,int t,float before,float after,float absBefore,float absAfter,int hpBefore,int hpAfter){
   return w==owner&&nativeEvidence.sameField(e,t,before,absBefore,after,absAfter)&&nativeEvidence.fieldKey().world()==world&&nativeEvidence.pokemonHealthBefore()==hpBefore&&nativeEvidence.pokemonHealthAfter()==hpAfter&&!nativeEvidence.battleHpProven()&&!nativeEvidence.captureWeakeningProven()&&!nativeEvidence.persistentPokemonHpProven();
  }
 }
 FieldProof proof(NativeWildDamageEvidence.Evidence e){return e==null||e.fieldKey().entity()!=target||e.fieldKey().tick()!=tick?null:new FieldProof(this,e);}
}
