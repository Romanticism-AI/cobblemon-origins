package origins.nativeproof;

import java.util.*;

final class GuardianMultiChoiceAITest {
    public static void main(String[] args){
        int cases=0;
        for(String site:List.of("moraine","iceglass","whiteout","fulgar","thunderhead","cinderline","blackglass","ashencrown")){
            var helper=GuardianMultiEvidence.supportProfile(site);
            var legal=new HashSet<String>();for(var m:GuardianLoadoutSpec.target(helper).moves())legal.add(m.id());
            var basic=GuardianTactics.profile(helper).basic();
            for(int turn=1;turn<=8;turn++){
                var picks=GuardianMultiChoiceAI.choices(site,true,turn,100,100,legal);
                if(picks.size()!=1||!picks.getFirst().move().equals(basic)||!picks.getFirst().phase().equals("Support")
                    ||picks.getFirst().targetOffset()!=turn)throw new AssertionError("support exact basic target offset");
                if(GuardianMultiChoiceAI.choices(site,true,turn,30,100,legal).size()!=1)throw new AssertionError("support no enrage move changes");
                if(!GuardianMultiChoiceAI.choices(site,true,turn,100,100,Set.of("invalid")).isEmpty())
                    throw new AssertionError("no illegal support choice");
                cases+=3;
                var guardLegal=new HashSet<String>();for(var m:GuardianLoadoutSpec.target(site).moves())guardLegal.add(m.id());
                for(var p:GuardianMultiChoiceAI.choices(site,false,turn,100,100,guardLegal)){
                    if(p.targetOffset()!=turn-1||!guardLegal.contains(p.move()))throw new AssertionError("guardian exact rotation");
                    if(Math.floorMod(p.targetOffset(),2)==Math.floorMod(picks.getFirst().targetOffset(),2))
                        throw new AssertionError("single-target wild actors should rotate opposite humans");
                    cases++;
                }
            }
        }
        if(!GuardianMultiChoiceAI.choices("reedglass",true,1,5,5,Set.of("watergun")).isEmpty())
            throw new AssertionError("solo preserver");
        System.out.println("PASS "+cases+" symmetric tactical rotation/legality/target offset cases (pure)");
    }
}
