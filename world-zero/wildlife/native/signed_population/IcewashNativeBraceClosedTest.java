package origins.population.signed;

import static origins.population.signed.IcewashBraceGeometry.*;
import static origins.population.signed.IcewashBraceContact.Step.*;

final class IcewashNativeBraceClosedTest {
    private static int n;
    private static void need(boolean ok){if(!ok)throw new AssertionError("brace case "+(n+1));n++;}
    public static void main(String[] args){
        need(IcewashNativeBrace.arm(false,null,null,null,null,null)==null);
        need(IcewashNativeBrace.arm(true,null,null,null,null,null)==null);
        need(IcewashNativeBrace.armReviewedCurrentMap(true,null,null,null,null,null)==null);
        need(IcewashNativeBrace.armReviewedLaterMap(true,null,null,null,null,null)==null);
        var host=(IcewashNativeBrace.PrivateHost)(a,b,c,d,e)->null;
        need(!host.approvedCurrentMap(null,null,null,null,null,null,null,0));
        need(!host.approvedLaterMap(null,null,null,null,null,null,null,0));
        for(var scope:IcewashNativeBrace.Scope.values())for(boolean later:new boolean[]{false,true})for(boolean current:new boolean[]{false,true})
            need(IcewashNativeBrace.scopeMatches(scope,later,current)==(scope==IcewashNativeBrace.Scope.HISTORICAL&&!later&&!current
                ||scope==IcewashNativeBrace.Scope.LATER&&later&&!current||scope==IcewashNativeBrace.Scope.CURRENT&&current&&!later));

        need(IcewashNativeBrace.armReviewedCommercialMap(true,null,null,null,null,null)==null);
        need(!host.approvedCommercialMap(null,null,null,null,null,null,null,0));
        for(var scope:IcewashNativeBrace.Scope.values())for(boolean later:new boolean[]{false,true})
            for(boolean current:new boolean[]{false,true})for(boolean commercial:new boolean[]{false,true})
                need(IcewashNativeBrace.scopeMatches(scope,later,current,commercial)==(
                    scope==IcewashNativeBrace.Scope.HISTORICAL&&!later&&!current&&!commercial
                    ||scope==IcewashNativeBrace.Scope.LATER&&later&&!current&&!commercial
                    ||scope==IcewashNativeBrace.Scope.CURRENT&&current&&!later&&!commercial
                    ||scope==IcewashNativeBrace.Scope.COMMERCIAL&&commercial&&!later&&!current));
        need(body(-1869.974,116,-1825.974,-1869.026,116.8,-1825.026));
        need(!body(-1870.11,116,-1826,-1868.98,116.8,-1825.05));
        need(!body(-1869.974,116,-1825.974,-1869.026,116.81,-1825.026));
        need(!body(-1869.4,116,-1825.974,-1868.452,116.8,-1825.026));
        need(!body(-1869.974,Double.NaN,-1825.974,-1869.026,116.8,-1825.026));
        need(contact(-1867.5,116,-1825.5,-1869.5,116,-1825.5));
        need(!contact(-1863.5,116,-1827.5,-1869.5,116,-1825.5)); // original observation square not hostile
        need(!contact(-1867.5,118,-1825.5,-1869.5,116,-1825.5));
        need(!contact(-1867.5,116,-1825.5,-1869.5,Double.POSITIVE_INFINITY,-1825.5));
        need(dry("minecraft:packed_ice")&&!dry("minecraft:water")&&!dry("minecraft:air"));
        Object p=new Object(),hit=new Object();
        var state=new IcewashBraceContact();
        need(state.sample(1,p,true)==WAIT);
        state.before(2,p,hit,10,2,true);state.after(2,p,hit,10,2,2,false,true);
        for(int t=2;t<12;t++)need(state.sample(t,p,true)==WAIT);
        state.before(12,p,hit,10,2,true);state.after(12,p,hit,8,2,2,false,true);
        for(int t=12;t<20;t++)need(state.sample(t,p,true)==WAIT);
        need(state.sample(20,p,true)==BRACE);
        need(state.sample(21,p,true)==WAIT);
        need(state.sample(22,p,false)==RETIRE);
        state.before(23,p,hit,8,2,true);state.after(23,p,hit,6,2,2,false,true);
        need(state.sample(23,p,true)==RETIRE); // not even a new direct hit can revive a retired controller.
        var broken=new IcewashBraceContact();
        broken.before(15,p,hit,10,2,true);broken.after(15,p,hit,8,2,2,false,true);
        need(broken.sample(17,p,true)==RETIRE);
        var gone=new IcewashBraceContact();
        gone.before(15,p,hit,10,2,true);gone.after(15,p,hit,0,2,2,false,true);
        need(gone.sample(15,p,true)==WAIT);
        System.out.println(n+" Icewash body/retreat, one brace and irreversible contact retirement cases passed; no live callbacks.");
    }
}
