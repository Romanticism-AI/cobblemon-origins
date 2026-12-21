package origins.nativeproof;
import java.util.*;
final class GuardianLimitedScenarioPairRosterTest {
    static int cases;
    static void need(boolean q,String m){cases++;if(!q)throw new AssertionError(m);}
    static UUID id(int n){return new UUID(0,n);}
    public static void main(String[] args){
        var originals=List.of(id(1),id(2),id(3),id(4));var clones=List.of(id(5),id(6));
        need(GuardianLimitedScenarioPairRoster.cloneIdentityFence(originals,clones),"all original and copy identities distinct");
        for(int i=0;i<4;i++){
            need(!GuardianLimitedScenarioPairRoster.cloneIdentityFence(originals,List.of(originals.get(i),id(6))),"first clone cannot alias any original");
            need(!GuardianLimitedScenarioPairRoster.cloneIdentityFence(originals,List.of(id(5),originals.get(i))),"second clone cannot alias any original");
        }
        need(!GuardianLimitedScenarioPairRoster.cloneIdentityFence(originals,List.of(id(5),id(5))),"clone pair must differ");
        need(!GuardianLimitedScenarioPairRoster.cloneIdentityFence(originals,List.of(id(0),id(6))),"zero clone");
        need(!GuardianLimitedScenarioPairRoster.cloneIdentityFence(List.of(id(1),id(2),id(3),id(3)),clones),"duplicate original");
        need(GuardianLimitedScenarioPairRoster.genuineSeparateScope(GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope),"only explicit exact scope");
        for(var m:GuardianMultiArena.FullMap.values())if(m!=GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS)
            need(!GuardianLimitedScenarioPairRoster.genuineSeparateScope(m.scope),"no other full map transfer");
        need(!GuardianLimitedScenarioPairRoster.genuineSeparateScope(GuardianMultiArena.ROOM_ONLY),"historical room scope refused");
        need(!GuardianLimitedScenarioPairRoster.genuineSeparateScope(new GuardianMultiArena.Scope("31db"+"0".repeat(60),
            GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope.manifest())),"late map not automatically approved");
        for(var stage:GuardianMultiLateInstalledWorldTrust.Stage.values()){
            need(GuardianLimitedScenarioPairRoster.scopeForStage(GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope,stage),"explicit late stage scope");
            need(!GuardianLimitedScenarioPairRoster.scopeForStage(GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope,stage),"late cannot reuse old world");
        }
        var old=List.of(new GuardianMagikarpScenarioAffordance.Stamp(0,"tackle",30,35,0),new GuardianMagikarpScenarioAffordance.Stamp(2,"growl",40,40,0));
        need(GuardianMagikarpScenarioAffordance.stockShape(old,old,false),"ordinary partner exact natural stock");
        var spent=List.of(new GuardianMagikarpScenarioAffordance.Stamp(0,"tackle",20,35,0),old.get(1));
        need(GuardianMagikarpScenarioAffordance.stockShape(old,spent,true),"copy stock PP decrease allowed");
        need(!GuardianMagikarpScenarioAffordance.stockShape(old,spent,false),"not fresh");
        need(!GuardianMagikarpScenarioAffordance.stockShape(old,List.of(old.get(0),
            new GuardianMagikarpScenarioAffordance.Stamp(2,"confusion",25,25,0)),true),"ordinary partner may not gain action");
        need(!GuardianMagikarpScenarioAffordance.stockShape(old,List.of(old.get(0),
            new GuardianMagikarpScenarioAffordance.Stamp(2,"growl",41,40,0)),true),"no stock PP recharge");
        need(!GuardianMagikarpScenarioAffordance.stockShape(old,List.of(old.get(0),old.get(0)),true),"no duplicate slot");
        need(GuardianMagikarpScenarioAffordance.packedStock("species|"+id(5)+"|tackle,growl|30,40",id(1),id(5),old),"exact stock packed");
        need(!GuardianMagikarpScenarioAffordance.packedStock("species|"+id(1)+"|tackle,growl",id(1),id(5),old),"original UUID refused");
        need(!GuardianMagikarpScenarioAffordance.packedStock("species|"+id(5)+"|tackle,growl,confusion",id(1),id(5),old),"extra action refused");
        need(!GuardianMagikarpScenarioAffordance.packedStock("species|"+id(5)+"|growl,tackle",id(1),id(5),old),"changed stock order refused");
        need(!GuardianMultiRoster.Prepared.class.isAssignableFrom(GuardianLimitedScenarioPairRoster.ScenarioPlan.class),"scenario cannot feed canonical prepared class");
        System.out.println("Limited root pair separate rehearsal roster "+cases+" pure scope/stock/identity/no-canonical-plan assertions PASS");
    }
}
