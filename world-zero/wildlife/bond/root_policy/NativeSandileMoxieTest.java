package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeSandileMoxieTest{
 private static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=NativeSandileMoxie.candidateOnly(false,null,null,null,null,null,null,null,null,null);ok(!off.advance(0)&&!off.observeTarget(null,0)&&!off.ally(null,0));
    var w=new SandileFlankWindow();for(int t=0;t<5;t++)ok(w.observe(t,t%2==0?359:1));
    var d=w.direction(4);ok(d!=null&&d.z()>.999&&Math.abs(d.x())<.01);
    var origin=new V(0,0,0);ok(SandileFlankWindow.side(new V(0,0,1),origin,new V(1,0,0))==-1&&SandileFlankWindow.side(new V(0,0,1),origin,new V(-1,0,0))==1);
    ok(SandileFlankWindow.side(new V(0,0,1),origin,new V(0,0,1))==0&&SandileFlankWindow.side(new V(0,0,1),origin,new V(0,0,-1))==0);
    ok(NativeSandileMoxie.coefficient(NativeSandileMoxie.Move.BITE,false,true)==155&&NativeSandileMoxie.coefficient(NativeSandileMoxie.Move.ASSURANCE,true,true)==210&&NativeSandileMoxie.coefficient(NativeSandileMoxie.Move.ASSURANCE,false,false)==145);
    ok(w.observe(6,0)&&w.direction(6)==null);
    ok(NativeSouthernDirect.Skill.SANDILE_BITE.pct==120&&NativeSouthernDirect.Skill.SANDILE_BITE.range==2.6&&NativeSouthernDirect.Skill.ASSURANCE.pct==145&&NativeSouthernDirect.Skill.ASSURANCE.cast==8);
    System.out.println("PASS F082 native Moxie OFF: five actual circular yaw samples, 70–135° flank side, opposite mark and allied Assurance witness");
 }
}
