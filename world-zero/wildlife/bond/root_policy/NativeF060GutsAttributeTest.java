package origins.partybond.root;

import net.minecraft.class_1322;
import net.minecraft.class_1324;
import net.minecraft.class_155;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_5134;

final class NativeF060GutsAttributeTest {
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] args){
        class_155.method_36208();class_2966.method_12851();
        for(int percent:new int[]{15}){
            var a=new class_1324(class_5134.field_23719,x->{});
            a.method_6192(.3);
            var foreign=new class_1322(class_2960.method_60654("origins_private:unrelated"),.5,class_1322.class_1323.field_6331);
            a.method_26837(foreign);
            var original=a.method_26839();double value=a.method_6194();
            var receipt=NativeF060GutsAttribute.add(a,percent);
            ok(receipt.result()==NativeF060GutsAttribute.Result.APPLIED&&receipt.lease()!=null);
            ok(Math.abs(a.method_6194()-value*(100+percent)/100.0)<1e-12);
            ok(a.method_26839().equals(original)&&a.method_6199(foreign.comp_2447())==foreign);
            ok(NativeF060GutsAttribute.add(a,percent).result()==NativeF060GutsAttribute.Result.FOREIGN);
            ok(NativeF060GutsAttribute.remove(receipt.lease())==NativeF060GutsAttribute.Result.REMOVED&&a.method_6194()==value);
            ok(a.method_26839().equals(original)&&a.method_6199(foreign.comp_2447())==foreign);
            var foreignSame=new class_1322(NativeF060GutsAttribute.id(),percent/100.0,class_1322.class_1323.field_6331);
            a.method_26835(foreignSame);
            ok(NativeF060GutsAttribute.remove(receipt.lease())==NativeF060GutsAttribute.Result.FOREIGN
                &&a.method_6199(NativeF060GutsAttribute.id())==foreignSame);
        }
        var overlap=new class_1324(class_5134.field_23719,x->{});overlap.method_6192(.3);
        var rally=NativeF042RallyAttribute.add(overlap,18);ok(rally.result()==NativeF042RallyAttribute.Result.APPLIED&&NativeF060GutsAttribute.add(overlap,15).result()==NativeF060GutsAttribute.Result.FOREIGN);NativeF042RallyAttribute.remove(rally.lease());
        var coat=NativeF056StaticAttribute.add(overlap,12);ok(coat.result()==NativeF056StaticAttribute.Result.APPLIED&&NativeF060GutsAttribute.add(overlap,15).result()==NativeF060GutsAttribute.Result.FOREIGN);NativeF056StaticAttribute.remove(coat.lease());
        var guts=NativeF060GutsAttribute.add(overlap,15);ok(guts.result()==NativeF060GutsAttribute.Result.APPLIED&&NativeF042RallyAttribute.add(overlap,18).result()==NativeF042RallyAttribute.Result.FOREIGN&&NativeF056StaticAttribute.add(overlap,12).result()==NativeF056StaticAttribute.Result.FOREIGN);NativeF060GutsAttribute.remove(guts.lease());
        var fail=new boolean[]{false};
        var actual=new class_1324(class_5134.field_23719,x->{if(fail[0])throw new IllegalStateException("native callback refusal fixture");});
        actual.method_6192(.3);fail[0]=true;
        var unknown=NativeF060GutsAttribute.add(actual,15);
        ok(unknown.result()==NativeF060GutsAttribute.Result.UNKNOWN);
        fail[0]=false;
        if(unknown.lease()!=null)NativeF060GutsAttribute.remove(unknown.lease());
        ok(actual.method_6199(NativeF060GutsAttribute.id())==null);
        ok(NativeF060GutsAttribute.add(null,15).result()==NativeF060GutsAttribute.Result.REFUSED);
        ok(NativeF060GutsAttribute.remove(null)==NativeF060GutsAttribute.Result.REFUSED);
        System.out.println("PASS F060 native movement attribute exact +15% total multipliers; exact temporary NBT absence, readback, no foreign overwrite/removal");
    }
}
