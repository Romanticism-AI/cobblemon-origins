package origins.partybond.root;
import static origins.partybond.root.NativeBulbasaurSeedHarvest.*;
import static origins.partybond.root.BulbasaurSeedHarvest.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
final class NativeBulbasaurSeedHarvestTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeBulbasaurSeedHarvest.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.AIM,Skill.SEED_SHOT).state()==State.OFF&&off.due(new Object())==-1);
        ok(nominalMilli(1000,Skill.SEED_SHOT,false)==900&&nominalMilli(1000,Skill.HARVEST,true)==1350&&nominalMilli(1000,Skill.HARVEST,false)==800);
        ok(nominalMilli(1000,Skill.SEED_SHOT,true)==0&&unresolvedOvergrow(true,2)&&unresolvedOvergrow(true,10)
            &&!unresolvedOvergrow(true,1)&&!unresolvedOvergrow(false,20));
        for(int b:new int[]{1,1000,12345,1000000})for(Skill s:Skill.values())for(boolean seeded:new boolean[]{true,false}){
            double exact=(double)nominalMilli(b,s,seeded)/1000;float actual=nominal(b,s,seeded);ok(actual<=exact&&exact-actual<=Math.ulp(actual));}
        var center=new V(0,1,0);var edge=nearest(center,new Body(new V(3.5,0,-.3),new V(4,2,.3)));
        ok(center.distance2(edge)==12.25&&HARVEST_RADIUS==3.5&&!receipt(null,null,true,null)&&MARK_LIFE==160&&OVERGROW_CD==300);
        System.out.println("PASS typed native F036 OFF: exact Seed Shot 90%, safe Harvest 135/80%, radius3.5 and unresolved eligible multi-mark Overgrow refused before native hit");
    }
}
