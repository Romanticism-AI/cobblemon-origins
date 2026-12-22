package origins.partybond.root;
import static origins.partybond.root.NativeSouthernPaceStep.*;
import static origins.partybond.root.TideSlidePolicy.V;
final class NativeSouthernPaceStepTest{
 public static void main(String[] args)throws Exception{
  var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,Skill.DUNE);
  var z=new V(0,0,0);if(off.begin(new Object(),1)!=Result.OFF||off.advance(1)||!direction(Skill.DUNE,z,new V(2.5,0,0),0)||!direction(Skill.DUNE,z,new V(-2.5,0,0),0)||direction(Skill.DUNE,z,new V(0,0,2.5),0)||direction(Skill.DUNE,z,new V(2.49,0,0),0)||!direction(Skill.DUNE,z,new V(0,0,2.5),90)||!direction(Skill.SLIPSTREAM,z,new V(0,0,3.5),0)||direction(Skill.SLIPSTREAM,z,new V(0,0,3.51),0)||direction(Skill.SLIPSTREAM,z,new V(0,1,3),0)||!direction(Skill.RETREAT,z,new V(0,0,-3),0)||direction(Skill.RETREAT,z,new V(0,0,3),0)||direction(Skill.RETREAT,z,new V(1,0,-2),0)||!direction(Skill.WATCHFIRE,z,new V(0,0,3),0)||direction(Skill.WATCHFIRE,z,new V(0,0,-3),0)||Skill.WATCHFIRE.cast!=2||Skill.WATCHFIRE.cd!=180||Skill.RETREAT.cast!=5||Skill.RETREAT.speed!=15||Skill.RETREAT.cd!=240||Skill.DUNE.cast!=5||Skill.DUNE.cd!=160||Skill.DUNE.speed!=12||Skill.SLIPSTREAM.cast!=4||Skill.SLIPSTREAM.speed!=10)throw new AssertionError();
  System.out.println("PASS F082 Dune Sidestep and F088 Slipstream Step OFF exact lateral/maximum geometry and pace");
 }
}
