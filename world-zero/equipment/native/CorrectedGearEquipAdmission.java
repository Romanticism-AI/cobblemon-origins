package origins.equipment;
import java.util.*;
import net.minecraft.*;
import origins.huntxp.Stage33ClassProfileView;
import origins.partybond.root.CorrectedSignatureAffinityWitness;

/** Only equip is role/earned-level constrained. Removing a titled owned item cannot be blocked
 * by class change, gear level, missing combat profile, or legacy incompatible loadout. */
final class CorrectedGearEquipAdmission{
 record Context(Stage33ClassProfileView profile,Object nativeSession,Object admittedSession,Object life,Object combatProfile,Object room,Object currentAuthority){}
 private CorrectedGearEquipAdmission(){}
 static boolean required(CorrectedGearReceipt.Mark m){return m!=null&&CorrectedGearReceipt.MOVE.equals(m.lane())&&m.move()!=null&&m.move().isPresent()&&m.move().get().equip();}
 static boolean eligibleStack(CorrectedGearRolePolicy roles,Stage33GearSlotProjection.Slot slot,class_1799 item,int role,int level){
  if(roles==null||slot==null||!CorrectedGearTitle.correctedOrdinary(item))return false;
  var id=Stage33GearSlotProjection.identity(item);if(id==null)return false;var mark=item.method_57824(class_9334.field_49628);if(mark==null)return false;
  int history=mark.method_57461().method_10562("origins_basic_equipment").method_10550("role_mask");
  return roles.eligible(id.item(),slot,history,role,level)&&(role!=6||CorrectedGearTitle.universalGuardianCandidate(item)||CorrectedGearTitle.historicalWarriorHandCandidate(item));
 }
 static boolean current(Context c,class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,class_1799 title,CorrectedGearRolePolicy roles){return current(c,w,p,m,title,roles,null,null);}
 static boolean current(Context c,class_3218 w,class_3222 p,CorrectedGearReceipt.Mark m,class_1799 title,CorrectedGearRolePolicy roles,CorrectedSignatureAffinityWitness affinity,Stage33CompleteSignatureVisualFactory.Seat visual){
  if(c==null||c.profile()==null||w==null||p==null||m==null||title==null||roles==null||!CorrectedGearReceipt.MOVE.equals(m.lane())||!m.move().orElseThrow().equip())return false;
  var a=c.profile();var scope=m.scope();var s=w.method_8503();long now=w.method_8510();
  if(s==null||!s.method_18854()||!s.method_3828()||!s.method_43500()||s.method_3724()||p.method_37908()!=w||!p.method_5805()||p.method_31481()||p.field_13974.method_14257()!=class_1934.field_9216||p.field_13987==null||p.field_13987.method_32311()!=p||p.method_45163()==null||p.method_45163().method_51466()||s.method_3760().method_14602(p.method_5667())!=p||!a.correctedSelected()||a.captureOnly()||!scope.owner().equals(p.method_5667())||!scope.owner().equals(a.account())||!scope.session().equals(p.method_45163().comp_1085())||c.nativeSession()!=p.method_45163()||c.admittedSession()==null||c.life()==null||c.combatProfile()==null||c.room()==null||c.currentAuthority()==null)return false;
  var f=a.fields();if(!(f.get("scope") instanceof Map<?,?> sc)||!scope.stage().equals(sc.get("stage"))||!scope.geometry().equals(sc.get("archive"))||!scope.packset().equals(sc.get("packset"))||!scope.world().toString().replace("-","").equals(sc.get("world"))||!scope.deployment().toString().replace("-","").equals(sc.get("deployment")))return false;
  if(!scope.owner().toString().replace("-","").equals(f.get("actor"))||!scope.session().toString().replace("-","").equals(f.get("session"))||!(f.get("observed") instanceof Long observed)||observed!=now||now<scope.observed()||now>scope.expires()||!CorrectedGearReceipt.hash(a.nativeProfileSha())||!a.nativeProfileSha().equals(f.get("nativeProfileSha")))return false;
  if(!(a.originOnly()?Set.of("CLASS","MOUTH","FIELD","PAID").contains(f.get("phase")):Set.of("HUNT_XP","DUNGEON_REWARD","SCOPE_MIGRATION").contains(f.get("phase"))))return false;
  if(!a.current(s,w,p,c.admittedSession(),c.life(),c.combatProfile(),c.room(),s.method_3780()))return false;
  if(CorrectedSignatureTitle.valid(title)){var id=Stage33GearSlotProjection.identity(title);var rule=CorrectedSignaturePilotPolicy.item(id.item(),id.grade());var slot=CorrectedGearReceipt.slot(m);
   return a.role()==3&&slot!=null&&slot.kind.equals(id.kind())&&CorrectedSignaturePilotPolicy.affinity(rule,affinity,w,p)&&a.nativeProfileSha().equals(affinity.nativeProfileSha())&&a.profileRevision()==affinity.profileRevision()&&a.level()==affinity.level()&&visual!=null&&visual.matches(scope.owner(),scope.session(),w.method_30349())&&CorrectedSignatureTitle.exact(visual,title);
  }
  return affinity==null&&visual==null&&eligibleStack(roles,CorrectedGearReceipt.slot(m),title,a.role(),a.level());
 }
 static boolean same(Context a,Context b){return a!=null&&b!=null&&a.profile().sameLoadout(b.profile())&&a.profile().fields().equals(b.profile().fields())&&a.nativeSession()==b.nativeSession()&&a.admittedSession()==b.admittedSession()&&a.life()==b.life()&&a.combatProfile()==b.combatProfile()&&a.room()==b.room()&&a.currentAuthority()==b.currentAuthority();}
}
