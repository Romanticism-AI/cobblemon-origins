package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
final class GuardianStage33LowerRealmPairReviewTest {
    static int n;
    static void need(boolean x,String why){n++;if(!x)throw new AssertionError(why);}
    public static void main(String[] args)throws Exception{
        var m=GuardianStage33LowerRealmPairReview.MORAINE;var c=GuardianStage33LowerRealmPairReview.CINDERLINE;
        var profiles=Map.of(m,Files.readAllBytes(Path.of(args[0])),c,Files.readAllBytes(Path.of(args[1])));
        for(var d:List.of(m,c)){
            var raw=profiles.get(d);
            need(GuardianStage33LowerRealmPairReview.exactProfile(d,raw),"exact separate reviewed profile");
            need(!GuardianStage33LowerRealmPairReview.exactProfile(d==m?c:m,raw),"cross-realm candidate refused");
            for(var p:List.of(d.guardian(),d.support())){
                var cells=new ArrayList<GuardianLoadoutObservation.MoveRead>();
                for(var a:p.moves())cells.add(new GuardianLoadoutObservation.MoveRead(a.id(),a.pp(),a.pp()));
                while(cells.size()<4)cells.add(null);
                var hp=new GuardianLoadoutObservation.Readiness(16,16,false,false);
                need(GuardianStage33LowerRealmPairReview.shape(p,p.species(),true,p.level(),p.ability(),hp,cells),"exact candidate stock");
                need(!GuardianStage33LowerRealmPairReview.shape(p,p.species(),true,p.level()+1,p.ability(),hp,cells),"wrong level refused");
                need(!GuardianStage33LowerRealmPairReview.shape(p,p.species(),false,p.level(),p.ability(),hp,cells),"nonstandard refused");
                var g=p.seat();double x=g.x()+.5,y=g.y(),z=g.z()+.5;
                need(GuardianStage33LowerRealmPairReview.body(p,x,y,z,x-.5,y,z-.5,x+.5,y+.8,z+.5),"exact native contained body");
                need(!GuardianStage33LowerRealmPairReview.body(p,x,y,z,x-2,y,z-.5,x+2,y+.8,z+.5),"oversized refused");
            }
            var legal=Set.of(d.opening(),d.basic(),d.signature());
            need(GuardianStage33LowerRealmPairReview.choices(d,d.guardian(),1,16,16,legal).getFirst().move().equals(d.opening()),"opening");
            need(GuardianStage33LowerRealmPairReview.choices(d,d.guardian(),2,16,16,legal).getFirst().move().equals(d.basic()),"basic cadence");
            need(GuardianStage33LowerRealmPairReview.choices(d,d.guardian(),4,16,16,legal).getFirst().move().equals(d.signature()),"signature cadence");
            need(GuardianStage33LowerRealmPairReview.choices(d,d.guardian(),3,2,16,legal).getFirst().move().equals(d.signature()),"low HP signature cadence");
            need(GuardianStage33LowerRealmPairReview.choices(d,d.support(),2,16,16,Set.of(d.help())).getFirst().move().equals(d.help()),"distinct support");
            need(GuardianStage33LowerRealmPairReview.choices(d,d.guardian(),1,16,16,Set.of(d.basic())).isEmpty(),"refuse changed opening pressure");
            need(!GuardianStage33LowerRealmPairReview.nativeShape(d,raw,null,null,null,null),"no active host");
        }
        System.out.println("Separate lower realm pair profile "+n+" pure stock/body/cadence cases PASS; no native mount or battle");
    }
}
