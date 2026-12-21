package origins.nativeproof;

import java.util.*;

final class GuardianTacticsTest {
    static void need(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    public static void main(String[] args){
        for(String site:List.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass",
            "whiteout","thunderhead","ashencrown")){
            var profile=GuardianTactics.profile(site);
            var legal=new HashSet<String>();
            for(var move:GuardianLoadoutSpec.target(site).moves())legal.add(move.id());
            int utility=0;
            for(int turn=1;turn<=15;turn++){
                var choices=GuardianTactics.choices(site,turn,100,100,legal);
                need(!choices.isEmpty()&&choices.stream().allMatch(p->legal.contains(p.move())),site+" legal");
                if(Objects.equals(choices.getFirst().move(),profile.opening()))utility++;
                if(profile.opening()!=null&&turn==profile.openingTurn())
                    need(choices.getFirst().move().equals(profile.opening()),site+" once utility");
                var low=GuardianTactics.choices(site,turn,35,100,legal).getFirst();
                need(low.move().equals(turn%2==0?profile.signature():profile.basic())&&low.phase().equals("Pressured"),site+" threshold");
                need(low.targetOffset()==turn-1,site+" deterministic target rotation");
            }
            need(utility==(profile.opening()==null?0:1),site+" no repeated stat spam");
            var depleted=new HashSet<>(legal);depleted.remove(profile.signature());
            var fallback=GuardianTactics.choices(site,12,10,100,depleted);
            need(fallback.stream().noneMatch(p->p.move().equals(profile.signature())),site+" depleted signature");
            need(GuardianTactics.choices(site,12,10,100,Set.of("fissure")).isEmpty(),site+" foreign move");
            need(GuardianTactics.choices(site,0,10,100,legal).isEmpty(),site+" preturn");
            need(GuardianTactics.choices(site,1,0,100,legal).isEmpty(),site+" defeated");
        }
        System.out.println("PASS: nine proposed Guardian rotations, <=35% phase, one utility, legal fallback/target rotation");
    }
}
