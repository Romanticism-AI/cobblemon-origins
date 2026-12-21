package origins.nativeproof;

import java.time.Instant;
import java.util.*;

final class GuardianMultiSeatAuthorityTest {
    public static void main(String[] args){
        int cases=0;
        for(String site:List.of("moraine","cinderline","iceglass","fulgar","blackglass","whiteout","thunderhead","ashencrown")){
            var scope=GuardianMultiSeatAuthority.site(site);
            var ticket=new GuardianMultiSeatAuthority.Ticket("a".repeat(32),site,new UUID(0,1),new UUID(0,2),
                    scope.minimum(),10,50,100,200,Instant.ofEpochSecond(500));
            if(!GuardianMultiSeatAuthority.shape(ticket))throw new AssertionError(site);
            for(int role:List.of(1,2)){
                Map<String,Integer> scores=new HashMap<>(GuardianMultiSeatAuthority.exactScores(ticket,role));
                scores.put("owzp_class",1);scores.put("ocs_deaths",3);scores.put("ocs_dm",3);
                if(!GuardianMultiSeatAuthority.scoreMatch(ticket,role,k->scores.getOrDefault(k,Integer.MIN_VALUE)))
                    throw new AssertionError("expected exact role "+role);
                cases++;
                for(var key:GuardianMultiSeatAuthority.exactScores(ticket,role).keySet()){
                    int v=scores.get(key);scores.put(key,v+1);
                    if(GuardianMultiSeatAuthority.scoreMatch(ticket,role,k->scores.getOrDefault(k,Integer.MIN_VALUE)))
                        throw new AssertionError("accepted changed "+key);
                    scores.put(key,v);cases++;
                }
                for(var key:List.of("owzp_class","ocs_deaths","ocs_dm","ocs_exit")){
                    var old=scores.put(key,key.equals("ocs_exit")?ticket.nonce():-1);
                    if(GuardianMultiSeatAuthority.scoreMatch(ticket,role,k->scores.getOrDefault(k,Integer.MIN_VALUE)))
                        throw new AssertionError("accepted invalid "+key);
                    if(old==null)scores.remove(key);else scores.put(key,old);cases++;
                }
            }
        }
        if(GuardianMultiSeatAuthority.site("reedglass")!=null)throw new AssertionError("solo must stay separate");
        System.out.println("PASS: "+cases+" exact post-control score/role shape cases across eight native pair sites");
    }
}
