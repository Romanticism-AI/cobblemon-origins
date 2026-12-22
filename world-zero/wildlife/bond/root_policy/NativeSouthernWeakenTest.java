package origins.partybond.root;
import static origins.partybond.root.NativeSouthernWeakenBank.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeSouthernWeakenTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var off=new NativeSouthernWeakenBank(false,null,null,null);ok(!off.advance(1)&&off.debit(null,10,1)==null);
  var z=new V(0,0,0);ok(NativeSouthernWeakenCast.cone(z,new V(0,0,4),0,1)&&!NativeSouthernWeakenCast.cone(z,new V(0,0,4.01),0,1)&&!NativeSouthernWeakenCast.cone(z,new V(3,0,2),0,1)&&NativeSouthernWeakenCast.cone(z,new V(1,0,2),0,1));
  ok(pct(Source.F082_SAND,Kind.NORMAL)==15&&pct(Source.F082_SAND,Kind.ELITE)==7&&pct(Source.F086_CONFUSE,Kind.NORMAL)==20&&pct(Source.F086_CONFUSE,Kind.ELITE)==10&&pct(Source.F086_CONFUSE,Kind.BOSS)==0&&pct(Source.F082_SAND,Kind.IMMUNE)==0&&reduce(100,15)==85&&reduce(100,7)==93&&reduce(100,20)==80&&reduce(100,10)==90&&reduce(100,0)==100);
  for(var k:NativeSouthernWeakenCast.Skill.values())ok(NativeSouthernWeakenCast.candidateOnly(false,null,null,null,null,null,null,null,null,null,null).cast(new Object(),1,NativeSouthernWeakenCast.Step.AIM,k).state()==NativeSouthernWeakenCast.State.OFF);
  System.out.println("PASS F082 Sand Attack & F086 Confuse Ray OFF cone80/range4, first ray12, normal/elite 15/7 20/10, bosses excluded and exact bounded stock operand");
 }
}
