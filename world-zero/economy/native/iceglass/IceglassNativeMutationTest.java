package origins.iceglass;

import java.util.Arrays;
import java.util.UUID;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_7887;

final class IceglassNativeMutationTest {
    private static void need(boolean b){if(!b)throw new AssertionError("native exact mutation preflight");}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        UUID owner=UUID.randomUUID(),serial=UUID.randomUUID();
        var pick=IceglassNativeReadTest.stack(IceglassNativeRead.pickText(owner,serial,18),reg);
        var worn=IceglassNativeReadTest.stack(IceglassNativeRead.pickText(owner,serial,15),reg);
        var ore=IceglassNativeReadTest.stack(IceglassNativeRead.materialText(2),reg);
        var original=new class_1799[41];Arrays.fill(original,class_1799.field_8037);original[0]=pick;
        var output=original.clone();output[0]=worn;output[7]=ore;
        var b=IceglassNativeRead.read(i->original[i],0,reg);var a=IceglassNativeRead.read(i->output[i],0,reg);
        var seat=new IceglassNativeRead.Seat(owner,UUID.randomUUID(),UUID.randomUUID(),100,1);
        var plan=new IceglassNativeMutation.Plan(UUID.randomUUID(),seat,0,"0".repeat(64),"1".repeat(64),b,a);
        var prepared=IceglassNativeMutation.prepare(plan,original,reg);
        need(prepared!=null&&class_1799.method_7973(prepared[0],worn)&&class_1799.method_7973(prepared[7],ore));
        need(class_1799.method_7973(original[0],pick)&&original[7].method_7960());
        var tampered=original.clone();tampered[7]=ore;
        need(IceglassNativeMutation.prepare(plan,tampered,reg)==null);
        var fake=new java.util.ArrayList<>(a);fake.set(7,new IceglassNativeRead.Cell("2".repeat(64),1,null,null));
        var bad=new IceglassNativeMutation.Plan(plan.nonce(),seat,0,plan.beforeSha(),plan.afterSha(),b,fake);
        need(IceglassNativeMutation.prepare(bad,original,reg)==null);
        var unrelated=IceglassNativeReadTest.stack("{id:'minecraft:stick',count:1}",reg);
        var extra=original.clone();extra[40]=unrelated;
        var extraCells=IceglassNativeRead.read(i->extra[i],0,reg);
        var malicious=new IceglassNativeMutation.Plan(plan.nonce(),seat,0,plan.beforeSha(),plan.afterSha(),extraCells,a);
        need(IceglassNativeMutation.prepare(malicious,extra,reg)==null); // cannot delete unrelated offhand
        var empty=new class_1799[41];Arrays.fill(empty,class_1799.field_8037);
        var issued=empty.clone();issued[0]=pick;
        var issuePlan=new IceglassNativeMutation.Plan(UUID.randomUUID(),seat,0,plan.beforeSha(),plan.afterSha(),
            IceglassNativeRead.read(i->empty[i],0,reg),IceglassNativeRead.read(i->issued[i],0,reg));
        need(IceglassNativeMutation.prepare(issuePlan,empty,reg)!=null);
        need(issuePlan.after().get(0).pick().hand().equals("mainhand"));
        need(IceglassNativeMutation.explicitReview(false,null).commit(null,null,plan)==null);
        var saved=new IceglassNativeRead.Saved(plan.nonce(),owner,seat.session(),seat.world(),2,plan.beforeSha(),plan.afterSha(),0,a);
        need(IceglassNativeMutation.matches(plan,new IceglassNativeMutation.DurableProof("3".repeat(64),saved)));
        need(!IceglassNativeMutation.matches(plan,new IceglassNativeMutation.DurableProof("3".repeat(64),
            new IceglassNativeRead.Saved(plan.nonce(),owner,seat.session(),seat.world(),2,plan.beforeSha(),plan.afterSha(),0,fake))));
        System.out.println("Iceglass native slot mutation preflight and exact readback gate passed");
    }
}
