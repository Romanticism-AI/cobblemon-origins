package origins.partybond.root;
import java.util.Map;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.equipment.Stage33GearCombatView;
import origins.equipment.CorrectedGearCombatView;
import origins.huntxp.Stage33ClassProfileView;
/** Distinct immutable exact native gear carriers. A caller cannot pass historical gear for a corrected profile. */
final class Stage33ClassGearProof{
 private final Stage33GearCombatView.Verified legacy;
 private final CorrectedGearCombatView.Verified corrected;
 private Stage33ClassGearProof(Stage33GearCombatView.Verified a,CorrectedGearCombatView.Verified b){legacy=a;corrected=b;}
 static Stage33ClassGearProof exact(Stage33ClassProfileView profile,Stage33GearCombatView.Verified a,CorrectedGearCombatView.Verified b){
  if(profile==null||(profile.correctedSelected()?a!=null||b==null:a==null||b!=null))return null;
  var x=new Stage33ClassGearProof(a,b);return profile.sameLoadout(x.earnedProfile())&&profile.fields().equals(x.earnedFields())?x:null;
 }
 Map<String,Integer> basisPoints(){return legacy!=null?legacy.basisPoints():corrected.basisPoints();}
 Stage33ClassProfileView earnedProfile(){return legacy!=null?legacy.earnedProfile():corrected.earnedProfile();}
 Map<String,Object> earnedFields(){return legacy!=null?legacy.earnedFields():corrected.earnedProfile().fields();}
 boolean sameActor(class_3218 w,class_3222 p,long t){return legacy!=null?legacy.sameActor(w,p,t):corrected.sameActor(w,p,t);}
 Long project(class_3218 w,class_3222 p,long t,Stage33GearCombatView.Action a,long amount,boolean element,long missing){return legacy!=null?legacy.project(w,p,t,a,amount,element,missing):corrected.project(w,p,t,a,amount,element,missing);}
}
