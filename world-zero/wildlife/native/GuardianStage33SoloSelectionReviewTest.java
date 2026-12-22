package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
final class GuardianStage33SoloSelectionReviewTest{
 public static void main(String[] args)throws Exception{
    var selection=Files.readAllBytes(Path.of(args[0]));var five=Files.readAllBytes(Path.of(args[1]));var reed=Files.readAllBytes(Path.of(args[2]));
    assert GuardianStage33SoloSelectionReview.exact(selection);
    int n=0;
    for(var d:GuardianStage33SoloSelectionReview.DRAFTS){
      byte[] geo=d.site().equals("reedglass")?reed:five;assert GuardianStage33SoloSelectionReview.cells(d,geo).size()==d.witnesses();assert GuardianStage33SoloSelectionReview.cells(d,d.site().equals("reedglass")?five:reed).isEmpty();
      var slots=new ArrayList<GuardianLoadoutObservation.MoveRead>();for(var m:d.moves())slots.add(new GuardianLoadoutObservation.MoveRead(m.id(),m.pp(),m.pp()));while(slots.size()<4)slots.add(null);
      var hp=new GuardianLoadoutObservation.Readiness(10,10,false,false);
      assert GuardianStage33SoloSelectionReview.shape(d,d.species(),true,d.level(),d.ability(),hp,slots);
      assert !GuardianStage33SoloSelectionReview.shape(d,d.species(),true,d.level()+1,d.ability(),hp,slots);
      var legal=Set.copyOf(d.moves().stream().map(GuardianLoadoutSpec.MoveSpec::id).toList());assert GuardianStage33SoloSelectionReview.move(d,d.rhythm(),10,10,legal).equals(d.signature());
      assert GuardianStage33SoloSelectionReview.move(d,d.pressure(),3,10,legal).equals(d.signature());
      assert GuardianStage33SoloSelectionReview.move(d,1,10,10,Set.of())==null;
      var c=d.seat();assert GuardianStage33SoloSelectionReview.body(d,c.x()+.5,c.y(),c.z()+.5,c.x(),c.y(),c.z(),c.x()+1,c.y()+1,c.z()+1);
      n+=8;
    }
    assert GuardianStage33SoloSelectionReview.DRAFTS.stream().noneMatch(d->Set.of("whiteout","thunderhead","ashencrown").contains(d.site()));
    System.out.println("Exact six selected solo profiles, "+n+" strict source/geometry/move checks; no capstone solo or activation");
 }
}
