package origins.partybond.root;
import net.minecraft.*;
final class NativeTorchicHearthTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] a)throws Exception{
  var off=NativeTorchicHearth.candidateOnly(false,null,null,null,null,null,null,null,null,null,null);ok(off.cast(new Object(),1,false)==NativeTorchicHearth.State.OFF&&off.stance(1)==null);
  var w=new NativeChargeWindow(3,120);ok(w.gain(1)&&w.gain(3)&&w.gain(20));var hold=w.hold(120);ok(w.count(125)==1&&w.preserve(hold,125)&&w.count(125)==3&&w.count(126)==2&&w.count(128)==1&&w.count(140)==0);
  var changed=new NativeChargeWindow(3,120);ok(changed.gain(1));var start=changed.hold(120);ok(changed.gain(122)&&!changed.preserve(start,125));var noRefresh=new NativeChargeWindow(3,120);ok(noRefresh.gain(20));var h=noRefresh.hold(120);ok(noRefresh.preserve(h,125)&&noRefresh.count(139)==1&&noRefresh.count(140)==0);
  class_155.method_36208();class_2966.method_12851();var attr=new class_1324(class_5134.field_23719,x->{});attr.method_6192(.3);var foreign=new class_1322(class_2960.method_60654("origins_private:hearth_fixture"),.2,class_1322.class_1323.field_6331);attr.method_26837(foreign);
  var nbt=attr.method_26839();double before=attr.method_6194();var modifier=new class_1322(NativeTorchicHearth.id(),-.25,class_1322.class_1323.field_6331);attr.method_26835(modifier);ok(NativeTorchicHearth.exactRatio(before,attr.method_6194())&&nbt.equals(attr.method_26839())&&attr.method_6199(foreign.comp_2447())==foreign);attr.method_6202(modifier);ok(attr.method_6194()==before&&attr.method_6199(NativeTorchicHearth.id())==null&&nbt.equals(attr.method_26839()));
  ok(NativeTorchicHearthDebit.reduce(10)==8&&NativeTorchicHearthDebit.reduce(0)==0);
  System.out.println("PASS F084 Hearth OFF exact native -25% pace/20% postarmor and preservation only of original expiring Heat for exact 5t stationary Peck");
 }
}
