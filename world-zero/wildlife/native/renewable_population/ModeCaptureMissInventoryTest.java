package origins.nativeproof;
import java.util.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_7923;
import net.minecraft.class_9279;
import net.minecraft.class_9334;
/** Actual detached vanilla ItemStacks exercise conservation. No native capture
 * or returned item is fabricated; only the opaque proof wire is a test fixture. */
public final class ModeCaptureMissInventoryTest {
    private static int n;
    private static void check(boolean b){n++;if(!b)throw new AssertionError("miss case "+n);}
    private static UUID u(int i){return new UUID(0,i);}
    private static String d(char c){return String.valueOf(c).repeat(64);}
    private static SecretKeySpec key(char c){return new SecretKeySpec(d(c).substring(0,32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
    private static class_1799 item(String name,int count){
        return new class_1799(class_7923.field_41178.method_10223(class_2960.method_60654("minecraft:"+name)),count);
    }
    private static class_1799[] empty(){var a=new class_1799[41];Arrays.fill(a,class_1799.field_8037);return a;}
    private static class_1799[] plus(class_1799[] a,int i,class_1799 value){var b=a.clone();b[i]=value;return b;}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();
        var registry=class_7887.method_46817();
        var unit=item("iron_ingot",1);var empty=empty();var after=plus(empty,12,unit);
        check(ModeCaptureMissInventory.singleReturn(empty,after,unit)==12);
        var beforeMerge=plus(empty,0,item("iron_ingot",63));var afterMerge=plus(beforeMerge,0,item("iron_ingot",64));
        check(ModeCaptureMissInventory.singleReturn(beforeMerge,afterMerge,unit)==0);
        check(ModeCaptureMissInventory.singleReturn(empty,plus(empty,40,unit),unit)==-1);
        check(ModeCaptureMissInventory.singleReturn(empty,plus(empty,39,unit),unit)==-1);
        check(ModeCaptureMissInventory.singleReturn(empty,plus(after,13,unit),unit)==-1);
        check(ModeCaptureMissInventory.singleReturn(empty,plus(after,2,item("gold_ingot",1)),unit)==-1);
        check(ModeCaptureMissInventory.singleReturn(empty,plus(empty,12,item("iron_ingot",2)),unit)==-1);
        check(ModeCaptureMissInventory.singleReturn(empty,plus(empty,12,item("gold_ingot",1)),unit)==-1);
        check(ModeCaptureMissInventory.singleReturn(after,after,unit)==-1);
        check(ModeCaptureMissInventory.singleReturn(beforeMerge,plus(beforeMerge,0,item("iron_ingot",65)),unit)==-1);
        var changed=item("iron_ingot",1);var tag=new class_2487();tag.method_10582("faked","return");
        changed.method_57379(class_9334.field_49628,class_9279.method_57456(tag));
        check(ModeCaptureMissInventory.singleReturn(empty,plus(empty,12,changed),unit)==-1);
        var wrong=plus(after,8,null);check(ModeCaptureMissInventory.singleReturn(empty,wrong,unit)==-1);
        check(ModeCaptureMissInventory.same(plus(empty,12,unit.method_7972()),after));
        check(!ModeCaptureMissInventory.same(empty,after));
        String prior=ModeCaptureMissInventory.digest(empty,0,registry),next=ModeCaptureMissInventory.digest(after,0,registry);
        check(prior!=null&&next!=null&&!prior.equals(next));
        check(next.equals(ModeCaptureMissInventory.digest(plus(empty,12,unit.method_7972()),0,registry)));
        check(!next.equals(ModeCaptureMissInventory.digest(after,1,registry)));
        check(!next.equals(ModeCaptureMissInventory.digest(plus(empty,12,changed),0,registry)));
        check(ModeCaptureMissInventory.digest(after,-1,registry)==null);
        var scope=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
        var q=new ModeCaptureNativeObserver.Seat(scope,"split-ice-wash/bed-01",1,u(3),u(4),u(5),u(6),u(7),d('a'),d('b'),"cobblemon:poke_ball",d('c'));
        var ctor=ModeCaptureNativeObserver.MissToken.class.getDeclaredConstructors()[0];
        check(java.lang.reflect.Modifier.isPrivate(ctor.getModifiers()));ctor.setAccessible(true);
        var t=(ModeCaptureNativeObserver.MissToken)ctor.newInstance(q,u(8),u(9),100L,102L,103L,0,12,prior,next,d('d'),key('s'),key('w'));
        check(FiftyRegionalAdmission.digest(t.proofSha())&&t.seal(key('m')).length==32&&t.evidence().get("outcome").equals("MISSED_NATIVE_RETURN_PICKUP"));
        check(!t.evidence().containsKey("terminal")&&!t.evidence().containsKey("refund")&&!t.evidence().containsKey("reward"));
        try{t.seal(key('s'));throw new AssertionError();}catch(java.security.GeneralSecurityException expected){n++;}
        try{t.seal(key('w'));throw new AssertionError();}catch(java.security.GeneralSecurityException expected){n++;}
        System.out.println("PASS "+n+" native inventory conservation, opaque missed-return wire and key refusals; detached only");
    }
}
