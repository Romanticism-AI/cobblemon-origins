package origins.nativeproof;

import java.util.*;

final class GuardianMultiEvidenceTest {
    private static int cases;
    private static void check(boolean expected,boolean got){
        ++cases;if(expected!=got)throw new AssertionError("case "+cases+" expected "+expected+" got "+got);
    }
    public static void main(String[] args){
        for(String site:List.of("whiteout","thunderhead","ashencrown")){
            var support=GuardianMultiEvidence.supportProfile(site);
            check(true,support!=null);
            check(true,!GuardianLoadoutSpec.target(site).species().equals(GuardianLoadoutSpec.target(support).species()));
            check(true,GuardianLoadoutSpec.target(site).nativeLevel()>GuardianLoadoutSpec.target(support).nativeLevel());
        }
        for(String site:List.of("moraine","cinderline","iceglass","fulgar","blackglass")){
            var support=GuardianMultiEvidence.supportProfile(site);
            check(true,support!=null);
            var firstProfile=GuardianLoadoutSpec.target(site);
            var supportProfile=GuardianLoadoutSpec.target(support);
            check(true,firstProfile.nativeLevel()>=supportProfile.nativeLevel());
            check(site.equals("moraine")||site.equals("cinderline"),firstProfile.species().equals(supportProfile.species()));
        }
        check(false,GuardianMultiEvidence.supportProfile("reedglass")!=null);
        Object a=new Object(), b=new Object(), g=new Object(), s=new Object(), stranger=new Object();
        check(true,GuardianMultiEvidence.exactMembers(List.of(a,b),a,b));
        check(true,GuardianMultiEvidence.exactMembers(List.of(b,a),a,b));
        check(false,GuardianMultiEvidence.exactMembers(List.of(a),a,b));
        check(false,GuardianMultiEvidence.exactMembers(List.of(a,a),a,b));
        check(false,GuardianMultiEvidence.exactMembers(List.of(a,b,stranger),a,b));
        var c=new GuardianMultiEvidence.Contributions(a,b,g,s);Object hit=new Object();
        check(false,c.complete());
        check(false,c.hit(hit,stranger,g,9,3));
        check(false,c.hit(hit,a,stranger,9,3));
        check(false,c.hit(hit,a,g,9,9));
        check(false,c.hit(hit,a,g,9,10));
        check(false,c.hit(hit,a,g,9,-1));
        check(true,c.hit(hit,a,g,9,3));
        check(false,c.hit(hit,b,s,9,3));
        check(false,c.complete());
        check(true,c.hit(new Object(),a,s,9,0));
        check(false,c.complete());
        check(true,c.hit(new Object(),b,s,6,3));
        check(true,c.complete());
        var duplicate=new GuardianMultiEvidence.Contributions(a,a,g,s);
        check(false,duplicate.hit(hit,a,g,8,1));
        var missingSupport=new GuardianMultiEvidence.Contributions(a,b,g,g);
        check(false,missingSupport.hit(hit,a,g,8,1));
        Object allyMon=new Object(),set=new Object(),heal=new Object();
        var healer=new GuardianMultiEvidence.Contributions(a,b,g,s);
        check(false,healer.heal(heal,b,allyMon,set,8,10,2,10));
        check(true,healer.wound(allyMon,a,set,10,8,2));
        check(false,healer.heal(heal,a,allyMon,set,8,10,2,10));
        check(true,healer.wound(allyMon,a,set,10,8,2));
        check(false,healer.heal(heal,b,allyMon,new Object(),8,10,2,10));
        check(true,healer.wound(allyMon,a,set,10,8,2));
        check(false,healer.heal(heal,b,allyMon,set,8,10,3,10));
        check(true,healer.wound(allyMon,a,set,10,8,2));
        healer.invalidate(allyMon);
        check(false,healer.heal(heal,b,allyMon,set,8,10,2,10));
        check(true,healer.wound(allyMon,a,set,10,8,2));
        check(false,healer.heal(heal,b,allyMon,set,8,8,2,10));
        check(true,healer.wound(allyMon,a,set,10,8,2));
        check(false,healer.heal(heal,b,allyMon,set,7,9,2,10));
        check(true,healer.wound(allyMon,a,set,10,8,2));
        check(true,healer.heal(heal,b,allyMon,set,8,9,2,10));
        check(false,healer.complete());
        check(false,healer.heal(heal,b,allyMon,set,8,9,2,10));
        check(true,healer.hit(new Object(),a,g,8,3));
        check(true,healer.complete());
        check(true,GuardianMultiEvidence.spreadAllyHeal("lifedew"));
        check(false,GuardianMultiEvidence.spreadAllyHeal("healpulse"));
        check(false,GuardianMultiEvidence.spreadAllyHeal("floralhealing"));
        check(false,GuardianMultiEvidence.spreadAllyHeal(null));
        var allied=Set.of("p1a","p3b");var all=Set.of("p1a","p2a","p3b","p4b");
        check(true,GuardianMultiEvidence.spreadMatches(List.of("p1a","p3b"),"p1a",allied,true));
        check(true,GuardianMultiEvidence.spreadMatches(List.of("p1a","p3b"),"p3b",allied,true));
        check(false,GuardianMultiEvidence.spreadMatches(List.of("p1a","p3b"),"p2a",allied,true));
        check(false,GuardianMultiEvidence.spreadMatches(List.of("p1a","p1a"),"p1a",allied,true));
        check(false,GuardianMultiEvidence.spreadMatches(List.of("p1a","p2a"),"p1a",allied,true));
        check(false,GuardianMultiEvidence.spreadMatches(List.of("p1a"),"p1a",allied,true));
        check(false,GuardianMultiEvidence.spreadMatches(List.of(),"p1a",allied,true));
        check(true,GuardianMultiEvidence.spreadMatches(List.of("p1a","p3b"),"p1a",all,false));
        check(true,GuardianMultiEvidence.spreadMatches(List.of("p1a"),"p1a",all,false));
        check(false,GuardianMultiEvidence.spreadMatches(List.of("p1a","p5a"),"p1a",all,false));
        System.out.println("Guardian symmetric candidate "+cases+" pure shape/contribution cases PASS");
    }
}
