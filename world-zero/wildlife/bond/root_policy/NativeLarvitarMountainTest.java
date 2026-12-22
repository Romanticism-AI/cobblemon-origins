package origins.partybond.root;
import net.minecraft.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeLarvitarMountainTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] arg){
  var p=new V(0,.9,0);var end=new V(0,.9,6);
  ok(SouthernDashGeometry.mountainCorridor(p,end,new Body(new V(1.2,0,5.5),new V(1.6,1.5,6.5)))&&!SouthernDashGeometry.mountainCorridor(p,end,new Body(new V(1.26,0,2),new V(2,1.5,3)))&&!SouthernDashGeometry.mountainCorridor(p,end,new Body(new V(0,0,6.01),new V(1,1.5,7)))&&!SouthernDashGeometry.mountainCorridor(p,end,new Body(new V(0,0,-1),new V(1,1.5,-.01))));
  ok(NativeLarvitarMountain.Skill.MOUNTAIN.cast==15&&NativeLarvitarMountain.Skill.MOUNTAIN.cd==380);
  class_155.method_36208();class_2966.method_12851();var attr=new class_1324(class_5134.field_23719,x->{});attr.method_6192(.3);
  var foreign=new class_1322(class_2960.method_60654("origins_private:mountain_fixture"),.2,class_1322.class_1323.field_6331);attr.method_26837(foreign);var nbt=attr.method_26839();double before=attr.method_6194();
  var root=new class_1322(class_2960.method_60654("origins_private:larvitar_mountain_root"),-1,class_1322.class_1323.field_6331);attr.method_26835(root);ok(attr.method_6194()==0&&attr.method_6199(root.comp_2447())==root&&nbt.equals(attr.method_26839()));attr.method_6202(root);ok(attr.method_6194()==before&&attr.method_6199(root.comp_2447())==null&&attr.method_6199(foreign.comp_2447())==foreign&&nbt.equals(attr.method_26839()));
  System.out.println("PASS F076 Mountain Break OFF actual transient zero-speed root, exact rectangular corridor6x2.5, cast15t/380t");
 }
}
