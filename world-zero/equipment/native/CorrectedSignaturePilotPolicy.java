package origins.equipment;

import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.partybond.root.CorrectedSignatureAffinityWitness;

/** Exact independently previously implemented paid signature pilot material rules; no speculative
 * new regional-frame recipe or reserved Guardian/title promotion. */
final class CorrectedSignaturePilotPolicy{
 static final String TRACK="origins_signature:f028/trackplate_greaves",HORN="origins_signature:f075/pursuit_horn";
 static final String DOMAIN="origins/corrected-signature-pilot-policy/1";
 record Charge(int definition,String key,int grade,int units){}
 record Rule(String recipe,String item,String family,String species,String role,String realm,String profession,int grade,int level,int rank,int paidPractice,List<Charge> debits,List<Integer> reserveDefinitions,int reserveCount){
  Rule{debits=List.copyOf(debits);reserveDefinitions=List.copyOf(reserveDefinitions);}
 }
 private static final List<Charge> TRACK_FRAME=List.of(new Charge(1,"material/frostpine_timber",1,2),new Charge(2,"material/frostiron_ingot",1,1));
 private static final List<Charge> HORN_FRAME=List.of(new Charge(8,"material/cistern_fitting",3,1),new Charge(9,"material/blackglass_rivet",3,1));
 private static Rule track(boolean rare){
  var lines=new ArrayList<Charge>();lines.add(new Charge(0,"origins:drop_shared_glacial_shard",0,rare?5:12));if(rare)lines.add(new Charge(5,"origins:drop_f028_scentstone_nodule",0,1));lines.addAll(TRACK_FRAME);
  return new Rule(rare?NativePilotSignatureDebits.F028_RARE:NativeSignatureDebitEvidence.SCOPE,TRACK,"F028","cobblemon:swinub","Hunter","Articuno","Artisan",1,3,1,0,lines,List.of(1,3,4),2);
 }
 private static Rule horn(boolean rare){
  var lines=new ArrayList<Charge>();lines.add(new Charge(6,"origins:drop_f075_dusk_soot",0,rare?4:11));if(rare)lines.add(new Charge(7,"origins:drop_f075_hollow_hornstone",0,1));lines.addAll(HORN_FRAME);
  return new Rule(rare?NativePilotSignatureDebits.F075_RARE:NativePilotSignatureDebits.F075_COMMON,HORN,"F075","cobblemon:houndour","Hunter","Moltres","Artisan",3,7,3,3,lines,List.of(10),1);
 }
 private static final Map<String,Rule> RULES;
 static{var list=List.of(track(false),track(true),horn(false),horn(true));var map=new TreeMap<String,Rule>();for(var r:list)map.put(r.recipe(),r);RULES=Map.copyOf(map);}
 static Set<String> recipes(){return RULES.keySet();}
 static Rule rule(String recipe){return RULES.get(recipe);}
 static Rule item(String id,int grade){return RULES.values().stream().filter(r->r.item().equals(id)&&r.grade()==grade).findFirst().orElse(null);}
 static boolean affinity(Rule r,CorrectedSignatureAffinityWitness proof,class_3218 w,class_3222 p){
  if(r==null||proof==null||w==null||p==null)return false;int t=w.method_8503().method_3780();return r.family().equals(proof.family())&&r.species().equals(proof.species())&&r.role().equalsIgnoreCase(proof.role())&&proof.level()>=r.level()&&CorrectedGearReceipt.hash(proof.nativeProfileSha())&&proof.specimen()!=null&&proof.current(w,p,t);
 }
 private CorrectedSignaturePilotPolicy(){}
}
