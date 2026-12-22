package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.NativeNumelPinArea.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeNumelPinAreaTest{
 private static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),0,Step.AIM,k).state()==State.OFF);
    ok(Skill.PIN.cast==7&&Skill.PIN.cd==140&&Skill.CHECK.cast==12&&Skill.CHECK.cd==180&&Skill.RELEASE.cast==14&&Skill.RELEASE.cd==380);
    ok(Skill.STEAM.cast==8&&Skill.STEAM.cd==220&&pct(Skill.STEAM,true)==36&&pct(Skill.STEAM,false)==36&&radius(Skill.STEAM,true)==2.25&&radius(Skill.STEAM,false)==2&&pulseDue(100,1)==120&&pulseDue(100,2)==140&&pulseDue(100,3)==160&&pulseDue(100,4)==-1);
    ok(pct(Skill.CHECK,true)==75&&pct(Skill.RELEASE,true)==150&&pct(Skill.RELEASE,false)==105&&radius(Skill.CHECK,true)==2&&radius(Skill.RELEASE,true)==2.5&&radius(Skill.RELEASE,false)==2);
    var center=new V(0,0,0);
    ok(within(center,new V(2.5,2,0),2.5)&&!within(center,new V(2.501,0,0),2.5)&&!within(center,new V(0,2.01,0),2.5));
    ok(slow(Kind.NORMAL)==25&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==10&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    var state=new NumelNativePins();ok(state.earn(0)&&!state.earn(1)&&state.heat(139)&&!state.heat(140));
    ok(state.earn(141));var a=state.install(UUID.randomUUID(),center,145);ok(a!=null&&a.expires()==345&&!state.heat(145));
    var b=state.install(UUID.randomUUID(),new V(1,0,0),146);ok(b.expires()==306);
    var c=state.install(UUID.randomUUID(),new V(2,0,0),147);var d=state.install(UUID.randomUUID(),new V(3,0,0),148);
    ok(state.pins(148).equals(List.of(b,c,d))&&!state.consume(List.of(a,b,c),148)&&state.consume(List.of(b,c,d),148)&&state.pins(148).isEmpty());
    var e=state.install(UUID.randomUUID(),center,150);ok(state.pins(309).equals(List.of(e))&&state.pins(310).isEmpty());
    System.out.println("PASS F078 native pin/area OFF: 3 FIFO, 160/200t, Heat140t, two finite disc skills75/105/150 and single dedup");
 }
}
