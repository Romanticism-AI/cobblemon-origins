package origins.partybond.root;

import net.minecraft.class_1322;
import net.minecraft.class_1324;
import net.minecraft.class_155;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_5134;

final class NativeExactMovementSlowTest {
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] args){
        class_155.method_36208();class_2966.method_12851();
        for(int percent:new int[]{5,7,8,9,10,12,15,18,20,22,24,25,30,35}){
            var a=new class_1324(class_5134.field_23719,x->{});
            a.method_6192(.3);
            var foreign=new class_1322(class_2960.method_60654("origins_private:unrelated"),.5,class_1322.class_1323.field_6331);
            a.method_26837(foreign);
            var original=a.method_26839();double value=a.method_6194();
            var receipt=NativeExactMovementSlow.add(a,percent);
            ok(receipt.result()==NativeExactMovementSlow.Result.APPLIED&&receipt.lease()!=null);
            ok(Math.abs(a.method_6194()-value*(100-percent)/100.0)<1e-12);
            ok(a.method_26839().equals(original)&&a.method_6199(foreign.comp_2447())==foreign);
            ok(NativeExactMovementSlow.add(a,percent).result()==NativeExactMovementSlow.Result.FOREIGN);
            ok(NativeExactMovementSlow.remove(receipt.lease())==NativeExactMovementSlow.Result.REMOVED&&a.method_6194()==value);
            ok(a.method_26839().equals(original)&&a.method_6199(foreign.comp_2447())==foreign);
            var foreignSame=new class_1322(NativeExactMovementSlow.id(),-percent/100.0,class_1322.class_1323.field_6331);
            a.method_26835(foreignSame);
            ok(NativeExactMovementSlow.remove(receipt.lease())==NativeExactMovementSlow.Result.FOREIGN
                &&a.method_6199(NativeExactMovementSlow.id())==foreignSame);
        }
        var fail=new boolean[]{false};
        var actual=new class_1324(class_5134.field_23719,x->{if(fail[0])throw new IllegalStateException("native callback refusal fixture");});
        actual.method_6192(.3);fail[0]=true;
        var unknown=NativeExactMovementSlow.add(actual,22);
        ok(unknown.result()==NativeExactMovementSlow.Result.UNKNOWN);
        fail[0]=false;
        if(unknown.lease()!=null)NativeExactMovementSlow.remove(unknown.lease());
        ok(actual.method_6199(NativeExactMovementSlow.id())==null);
        ok(NativeExactMovementSlow.add(actual,6).result()==NativeExactMovementSlow.Result.REFUSED);
        ok(NativeExactMovementSlow.add(actual,11).result()==NativeExactMovementSlow.Result.REFUSED);
        ok(NativeExactMovementSlow.add(null,15).result()==NativeExactMovementSlow.Result.REFUSED);
        ok(NativeExactMovementSlow.remove(null)==NativeExactMovementSlow.Result.REFUSED);
        System.out.println("PASS native movement attribute 5/7/8/9/10/12/15/18/20/22/24/25/30/35% total multipliers; exact temporary NBT absence, readback, no foreign overwrite/removal");
    }
}
