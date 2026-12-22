package origins.partybond.root;
import static origins.partybond.root.NativeSouthernHealing.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeSouthernHealingTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),1,Step.AIM,k).state()==State.OFF);
    ok(Skill.RINSE.cast==6&&Skill.RINSE.cd==120&&Skill.RINSE.range==11&&Skill.SUNLIT.cast==10&&Skill.SUNLIT.cd==160&&Skill.SUNLIT.range==10);
    ok(Skill.SPROUT.cast==6&&Skill.SPROUT.cd==240&&Skill.SPROUT.range==8&&pct(Skill.SPROUT,false)==45&&sproutPace(true)==8&&sproutPace(false)==12&&NativeStage33ClassPaceBank.Source.F079_SPROUT.duration==60);
    ok(Skill.STERILE.cast==11&&Skill.STERILE.cd==300&&Skill.STERILE.range==10&&pct(Skill.STERILE,false)==55&&amount(10000,20000,Skill.STERILE,false)==5500);
    ok(pct(Skill.RINSE,true)==85&&pct(Skill.SUNLIT,false)==95&&pct(Skill.SUNLIT,true)==115);
    ok(amount(10000,20000,Skill.RINSE,true)==8500&&amount(10000,20000,Skill.SUNLIT,false)==9500&&amount(10000,20000,Skill.SUNLIT,true)==11500&&amount(10000,1000,Skill.SUNLIT,true)==1000);
    ok(critical(7.99f,20)&&!critical(8,20)&&!critical(0,20)&&!critical(Float.NaN,20));
    ok(PetililNativeGrainBank.next(0)==1&&PetililNativeGrainBank.next(2)==3&&PetililNativeGrainBank.next(3)==3&&PetililNativeGrainBank.next(4)==-1);
    var w=new PetililNativeGrainBank.Window();w.gain(0);w.gain(60);w.gain(120);w.gain(180);w.advance(539);ok(w.count()==3);w.advance(540);ok(w.count()==0);w.gain(541);w.clear();ok(w.count()==0);
    var grain=new PetililNativeGrainBank();ok(!grain.advance(null,0)&&grain.count(null,0)==0);
    var eye=new V(0,0,0);ok(NativeSouthernDirect.rangeBonus(NativeSouthernDirect.Skill.CINDER_SHOT,eye,new V(0,0,9))==0&&NativeSouthernDirect.rangeBonus(NativeSouthernDirect.Skill.CINDER_SHOT,eye,new V(0,0,9.01))==10);
    ok(NativeSouthernDirect.Skill.SALT_FLICK.pct==95&&NativeSouthernDirect.Skill.SALT_FLICK.range==12&&NativeSouthernDirect.Skill.KILN_SHOT.pct==105&&NativeSouthernDirect.Skill.LEAF_DART.pct==115&&NativeSouthernDirect.Skill.CINDER_SHOT.cast==6&&NativeSouthernDirect.Skill.CINDER_SHOT.range==17);
    System.out.println("PASS F077–F080 native direct/healing OFF: Salt95, Kiln105, Leaf115, Cinder120/130; Rinse85%H, Sunlit95/115%H, shared Grain cap3/60t/360t");
 }
}
