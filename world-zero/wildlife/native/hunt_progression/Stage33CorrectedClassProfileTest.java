package origins.huntxp;
import java.util.*;
import origins.nativeproof.*;
final class Stage33CorrectedClassProfileTest{
 static UUID u(int i){return new UUID(0,i);}
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] a){
  var scope=new CorrectedOriginScope(u(2),u(3),"60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba","cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,FiftyHuntXpPersistentProfile.GEOMETRY,FiftyHuntXpPersistentProfile.SELECTED_PAIR,FiftyHuntXpPersistentProfile.SELECTED_SOLO);
  ok(scope.exact());var zeros=List.of(0,0,0,0);
  var early=new CorrectedOriginMarker(u(1),u(4),scope,"CLASS",1,5,0,1,0,zeros,2,20,"a".repeat(64),"b".repeat(64));
  var guardian=new CorrectedOriginMarker(u(1),u(4),scope,"CLASS",1,6,0,1,0,zeros,2,20,"a".repeat(64),"b".repeat(64));
  ok(Stage33CorrectedOriginCombatView.lineage(early,true,true,true,true,null)&&!Stage33CorrectedOriginCombatView.lineage(guardian,true,true,true,true,null)&&!Stage33CorrectedOriginCombatView.lineage(early,false,true,true,true,null));
  ok(!Stage33CorrectedOriginCombatView.lineage(early,true,false,true,true,null)&&!Stage33CorrectedOriginCombatView.lineage(early,true,true,false,true,null)&&!Stage33CorrectedOriginCombatView.lineage(early,true,true,true,false,null));
  ok(CorrectedOriginFactory.registerDormant(false,null,null)==null&&CorrectedEarlyOriginCombatFacade.candidate(false,null,null,null,null,null,null,null,null)==null);
  var selected=new FiftyHuntXpPersistentProfile(u(1),u(3),u(2),u(4),"c".repeat(64),"d".repeat(64),"migration/selected-scope",1,scope.archive(),scope.stage(),scope.packset(),scope.policy(),1,5,3,3,2,zeros,0,2,3,3,2,"SCOPE_MIGRATION");
  var selectedGuardian=new FiftyHuntXpPersistentProfile(u(1),u(3),u(2),u(4),"c".repeat(64),"d".repeat(64),"migration/selected-scope",1,scope.archive(),scope.stage(),scope.packset(),scope.policy(),1,6,3,3,2,zeros,0,2,3,3,2,"SCOPE_MIGRATION");
  ok(selected.valid()&&selectedGuardian.valid()&&Stage33SelectedEarnedCombatView.base(selected,true,true,true,null)&&!Stage33SelectedEarnedCombatView.base(selectedGuardian,true,true,true,null)&&!Stage33SelectedEarnedCombatView.base(selected,true,true,false,null));
  ok(!Stage33SelectedEarnedCombatView.exactTalent(null,null,0,selected,Map.of("nativeProfileSha","a".repeat(64)),null));
  System.out.println("PASS exact Woodland corrected origin/earned class shape, no old scope or role6 without real corrected Guardian durable class ancestry, no parallel talent authority");
 }
}
