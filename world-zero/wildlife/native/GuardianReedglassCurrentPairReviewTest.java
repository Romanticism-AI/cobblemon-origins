package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
final class GuardianReedglassCurrentPairReviewTest {
    static int n;
    static void need(boolean v,String why){n++;if(!v)throw new AssertionError(why);}
    public static void main(String[] args)throws Exception{
        var p=GuardianReedglassCurrentPairReview.GUARDIAN;var q=GuardianReedglassCurrentPairReview.SUPPORT;var raw=Files.readAllBytes(Path.of(args[0]));
        need(GuardianReedglassCurrentPairReview.exactProfile(raw),"distinct exact reviewed draft manifest");
        var wrong=raw.clone();wrong[0]=' ';need(!GuardianReedglassCurrentPairReview.exactProfile(wrong),"changed draft refusal");
        var ready=new GuardianLoadoutObservation.Readiness(16,16,false,false);
        for(var profile:List.of(p,q)){
            var moves=new ArrayList<GuardianLoadoutObservation.MoveRead>();
            for(var x:profile.moves())moves.add(new GuardianLoadoutObservation.MoveRead(x.id(),x.pp(),x.pp()));
            while(moves.size()<4)moves.add(null);
            need(GuardianReedglassCurrentPairReview.shape(profile,profile.species(),true,profile.level(),profile.ability(),ready,moves),"exact candidate shape");
            need(!GuardianReedglassCurrentPairReview.shape(profile,profile.species(),true,5,"waterabsorb",ready,moves),"historical pair profile cannot substitute");
            need(!GuardianReedglassCurrentPairReview.shape(profile,profile.species(),false,profile.level(),profile.ability(),ready,moves),"nonstandard form");
            var lost=new ArrayList<>(moves);var m=lost.getFirst();lost.set(0,new GuardianLoadoutObservation.MoveRead(m.id(),m.pp()-1,m.maxPp()));
            need(!GuardianReedglassCurrentPairReview.shape(profile,profile.species(),true,profile.level(),profile.ability(),ready,lost),"fresh PP exact");
            need(!GuardianReedglassCurrentPairReview.shape(profile,profile.species(),true,profile.level(),profile.ability(),new GuardianLoadoutObservation.Readiness(15,16,false,false),moves),"nonfresh HP");
            var c=profile.seat();double x=c.x()+.5,y=c.y(),z=c.z()+.5;
            need(GuardianReedglassCurrentPairReview.body(profile,x,y,z,x-.4,y,z-.4,x+.4,y+.8,z+.4),"actual contained body");
            need(!GuardianReedglassCurrentPairReview.body(profile,x,y,z,x-3,y,z-.4,x+3,y+.8,z+.4),"overscale refusal");
            need(!GuardianReedglassCurrentPairReview.body(profile,x,y+.5,z,x-.4,y+.5,z-.4,x+.4,y+1.3,z+.4),"hover refusal");
            need(!GuardianReedglassCurrentPairReview.body(profile,x,y,z,x-.4,y,z-.4,x+.4,y+4,z+.4),"headroom refusal");
        }
        need(GuardianReedglassCurrentPairReview.choices(p,1,16,16,Set.of("watersport","bubble")).getFirst().move().equals("watersport"),"opening actual stock move");
        need(GuardianReedglassCurrentPairReview.choices(p,1,16,16,Set.of("bubble")).isEmpty(),"missing opening cannot silently change measured profile");
        need(GuardianReedglassCurrentPairReview.choices(p,2,16,16,Set.of("watersport","bubble")).getFirst().move().equals("bubble"),"guardian current thereafter");
        need(GuardianReedglassCurrentPairReview.choices(q,1,16,16,Set.of("astonish")).getFirst().move().equals("astonish"),"support distinct attack");
        need(GuardianReedglassCurrentPairReview.choices(q,1,16,16,Set.of("watergun")).isEmpty(),"historical support refused");
        need(!GuardianReedglassCurrentPairReview.nativeShape(raw,null,null,null,null),"no native host");
        System.out.println("Separate Reed Current pair profile "+n+" pure loadout/body/choice cases PASS; no mount or battle");
    }
}
