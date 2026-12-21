package origins.partybond.root;
import static origins.partybond.root.NativeEkansDose.*;
final class NativeEkansDoseTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
    for(var k:Skill.values())ok(off.cast(new Object(),1,Step.AIM,k).state()==State.OFF);
    ok(Skill.NEEDLE.cast==4&&Skill.NEEDLE.cd==80&&Skill.CONSTRICT.cast==8&&Skill.CONSTRICT.cd==200&&Skill.TURN.cast==5&&Skill.TURN.cd==200);
    ok(percent(Skill.NEEDLE,0)==90&&percent(Skill.CONSTRICT,4)==115&&percent(Skill.TURN,-1)==80&&periodicPercent()==15);
    for(int i=0;i<=4;i++)ok(percent(Skill.TURN,i)==100+10*i);
    var d=new Dot(null,null,null,null,0,1,0,1000);ok(d.due(20)&&!d.due(19)&&d.until()==100);
    d=d.following(20,true);ok(d.applied()==1&&d.due(40));d=d.following(40,false);ok(d.applied()==1&&d.due(60));d=d.following(60,true);d=d.following(80,true);
    ok(d.validTime()&&d.ordinal()==5&&d.applied()==3&&!d.due(100)&&d.following(100,true)==null);
    ok(strongest(900,1000)==1000&&strongest(1100,1000)==1100&&strongest(900,0)==900);
    ok(slow(Kind.NORMAL)==35&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==15&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
    System.out.println("PASS F070 exact native OFF Needle90/4x15 pulse, actual applied count/mature marker, max potency refresh, Turn80/100-140, Constrict115/35-15");
 }
}
