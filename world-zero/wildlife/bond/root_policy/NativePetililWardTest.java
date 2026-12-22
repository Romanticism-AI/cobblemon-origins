package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.NativePetililWard.*;
final class NativePetililWardTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    ok(Skill.AROMATIC.cast==7&&Skill.AROMATIC.cd==280&&Skill.AROMATIC.source.life==80&&Skill.INFUSION.cast==12&&Skill.INFUSION.cd==360&&Skill.INFUSION.source.life==100);
    ok(pct(Skill.AROMATIC,3)==95&&pct(Skill.INFUSION,0)==75&&pct(Skill.INFUSION,1)==110&&pct(Skill.INFUSION,2)==145&&pct(Skill.INFUSION,3)==180&&pct(Skill.INFUSION,4)==0);
    var w=new PetililNativeGrainBank.Window();long old=w.revision();w.gain(0);w.gain(60);w.gain(120);long cap=w.revision();w.gain(180);ok(w.count()==3&&cap>old&&w.revision()>cap);w.clear();ok(w.count()==0&&w.revision()>cap);
    var world=new Object();var bank=new SouthernSupportWardBank(world,new SouthernSupportWardBank.Authority(){public boolean current(SouthernSupportWardBank.Seat s,int t){return true;}public boolean exactExclusive(SouthernSupportWardBank.Seat s,int t){return true;}});
    var seat=new SouthernSupportWardBank.Seat(UUID.randomUUID(),UUID.randomUUID(),world,new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object());
    var a=new Object();int aromatic=SouthernSupportWardBank.wardUnits(10000,95),infused=SouthernSupportWardBank.wardUnits(10000,180);
    ok(bank.install(seat,SouthernSupportWardBank.Source.AROMATIC,a,aromatic,0)==SouthernSupportWardBank.Install.APPLIED);var head=bank.exact(seat,0);ok(head.expires()==80);
    ok(bank.install(seat,SouthernSupportWardBank.Source.INFUSION,new Object(),SouthernSupportWardBank.wardUnits(10000,75),0)==SouthernSupportWardBank.Install.KEPT&&bank.exact(seat,0)==head);
    ok(bank.install(seat,SouthernSupportWardBank.Source.INFUSION,new Object(),infused,0)==SouthernSupportWardBank.Install.APPLIED);var newer=bank.exact(seat,0);ok(newer.expires()==100&&newer.remaining()==infused);
    bank.discard(head);ok(bank.exact(seat,0)==newer);bank.discard(newer);ok(bank.exact(seat,0)==null);
    System.out.println("PASS F079 native ward OFF: 95%B/80t, 75/110/145/180%B/100t, revision-bound Grain strongest-only/no stack, exact discard");
 }
}
