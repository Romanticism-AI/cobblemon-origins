package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
final class GuardianStage33LaterSelectionReviewTest {
    public static void main(String[] args)throws Exception{
        var raw=Files.readAllBytes(Path.of(args[0]));
        assert GuardianStage33LaterSelectionReview.exact(raw);
        byte[] bad=raw.clone();bad[0]^=1;assert !GuardianStage33LaterSelectionReview.exact(bad);
        int n=0;
        for(var d:GuardianStage33LaterSelectionReview.DRAFTS){
            for(var p:List.of(d.guardian(),d.support())){
                var moves=new ArrayList<GuardianLoadoutObservation.MoveRead>();
                for(var m:p.moves())moves.add(new GuardianLoadoutObservation.MoveRead(m.id(),m.pp(),m.pp()));
                while(moves.size()<4)moves.add(null);
                var ready=new GuardianLoadoutObservation.Readiness(10,10,false,false);
                assert GuardianStage33LaterSelectionReview.shape(p,p.species(),true,p.level(),p.ability(),ready,moves);
                assert !GuardianStage33LaterSelectionReview.shape(p,p.species(),true,p.level()+1,p.ability(),ready,moves);
                assert !GuardianStage33LaterSelectionReview.shape(p,p.species(),true,p.level(),"wrong",ready,moves);
                var c=p.seat();assert GuardianStage33LaterSelectionReview.body(p,c.x()+.5,c.y(),c.z()+.5,c.x(),c.y(),c.z(),c.x()+1,c.y()+1,c.z()+1);
                assert !GuardianStage33LaterSelectionReview.body(p,c.x()+.5,c.y(),c.z()+.5,c.x(),c.y(),c.z(),c.x()+4,c.y()+1,c.z()+1);
                n+=5;
            }
            var g=d.guardian();var s=d.support();
            var legal=Set.copyOf(g.moves().stream().map(GuardianLoadoutSpec.MoveSpec::id).toList());
            assert GuardianStage33LaterSelectionReview.move(d,g,d.rhythm(),10,10,legal).equals(d.signature());
            assert GuardianStage33LaterSelectionReview.move(d,g,d.pressure(),3,10,legal).equals(d.signature());
            assert GuardianStage33LaterSelectionReview.move(d,g,1,10,10,Set.of())==null;
            assert GuardianStage33LaterSelectionReview.move(d,s,4,10,10,Set.of(d.help())).equals(d.help());
            if(d.opening()!=null){assert GuardianStage33LaterSelectionReview.move(d,g,d.openingTurn(),10,10,legal).equals(d.opening());n++;}
            n+=4;
        }
        System.out.println("Selected six later guardian profiles: "+n+" strict checks pass");
    }
}
