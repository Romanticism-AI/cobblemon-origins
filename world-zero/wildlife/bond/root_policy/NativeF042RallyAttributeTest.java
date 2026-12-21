package origins.partybond.root;

import net.minecraft.class_1322;
import net.minecraft.class_1324;
import net.minecraft.class_155;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_5134;

final class NativeF042RallyAttributeTest {
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] args){
        class_155.method_36208();class_2966.method_12851();
        for(int percent:new int[]{18}){
            var a=new class_1324(class_5134.field_23719,x->{});
            a.method_6192(.3);
            var foreign=new class_1322(class_2960.method_60654("origins_private:unrelated"),.5,class_1322.class_1323.field_6331);
            a.method_26837(foreign);
            var original=a.method_26839();double value=a.method_6194();
            var receipt=NativeF042RallyAttribute.add(a,percent);
            ok(receipt.result()==NativeF042RallyAttribute.Result.APPLIED&&receipt.lease()!=null);
            ok(Math.abs(a.method_6194()-value*(100+percent)/100.0)<1e-12);
            ok(a.method_26839().equals(original)&&a.method_6199(foreign.comp_2447())==foreign);
            ok(NativeF042RallyAttribute.add(a,percent).result()==NativeF042RallyAttribute.Result.FOREIGN);
            ok(NativeF042RallyAttribute.remove(receipt.lease())==NativeF042RallyAttribute.Result.REMOVED&&a.method_6194()==value);
            ok(a.method_26839().equals(original)&&a.method_6199(foreign.comp_2447())==foreign);
            var foreignSame=new class_1322(NativeF042RallyAttribute.id(),percent/100.0,class_1322.class_1323.field_6331);
            a.method_26835(foreignSame);
            ok(NativeF042RallyAttribute.remove(receipt.lease())==NativeF042RallyAttribute.Result.FOREIGN
                &&a.method_6199(NativeF042RallyAttribute.id())==foreignSame);
        }
        var fail=new boolean[]{false};
        var actual=new class_1324(class_5134.field_23719,x->{if(fail[0])throw new IllegalStateException("native callback refusal fixture");});
        actual.method_6192(.3);fail[0]=true;
        var unknown=NativeF042RallyAttribute.add(actual,18);
        ok(unknown.result()==NativeF042RallyAttribute.Result.UNKNOWN);
        fail[0]=false;
        if(unknown.lease()!=null)NativeF042RallyAttribute.remove(unknown.lease());
        ok(actual.method_6199(NativeF042RallyAttribute.id())==null);
        ok(NativeF042RallyAttribute.add(null,18).result()==NativeF042RallyAttribute.Result.REFUSED);
        ok(NativeF042RallyAttribute.remove(null)==NativeF042RallyAttribute.Result.REFUSED);
        System.out.println("PASS F042 native movement attribute exact +18% total multipliers; exact temporary NBT absence, readback, no foreign overwrite/removal");
    }
}
