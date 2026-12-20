package origins.lockbank;

import java.util.UUID;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2487;
import net.minecraft.class_2966;
import net.minecraft.class_9279;
import net.minecraft.class_9280;
import net.minecraft.class_9334;

final class LockbankNativeReadTest {
    private LockbankNativeReadTest(){}
    private static void check(boolean v){if(!v)throw new AssertionError("Lockbank native invariant");}
    private static void set(class_1799 item,String group,class_2487 parts,Integer cmd){
        var tag=new class_2487();
        tag.method_10566(group,parts);
        item.method_57379(class_9334.field_49628,class_9279.method_57456(tag));
        if(cmd!=null)item.method_57379(class_9334.field_49637,new class_9280(cmd));
    }
    private static class_2487 fiber(int quality,int realm){
        var s=new class_2487();s.method_10569("realm",realm);
        s.method_10569("quality",quality);s.method_10567("gather",(byte)1);return s;
    }
    private static class_2487 wrap(int quality){
        var s=new class_2487();s.method_10582("key","stormfern_wrap");
        s.method_10569("quality",quality);return s;
    }
    private static class_2487 pick(UUID owner,UUID serial,int uses){
        var s=new class_2487();s.method_10569("schema",1);
        s.method_10582("key",LockbankNativeRead.TOOL);s.method_25927("owner",owner);s.method_25927("serial",serial);
        s.method_10569("realm",2);s.method_10569("tier",1);s.method_10569("uses",uses);return s;
    }
    public static void main(String[] args) throws ReflectiveOperationException{
        // Only vanilla registry bootstrap; no server, world, connection, or callback is constructed.
        class_155.method_36208();
        class_2966.method_12851();
        var off=LockbankNativeRead.explicitReview(false,null);
        check(off.purchase(null,null,-1)==null&&off.purchase(null,null,36)==null
                &&off.purchase(null,null,3)==null&&off.stage(null,null)==null&&off.held(null,null)==null);
        try{LockbankNativeRead.explicitReview(true,null);throw new AssertionError("review accepted absent host");}
        catch(NullPointerException refused){/* expected */}
        var f=new class_1799(class_1802.field_8276,4);
        set(f,"origins_realm_harvest",fiber(1,2),423231);
        check(LockbankNativeRead.material(f)==LockbankNativeRead.Supply.FIBER&&f.method_7947()==4);
        set(f,"origins_realm_harvest",fiber(2,2),423231);
        check(LockbankNativeRead.material(f)==LockbankNativeRead.Supply.NONE);
        set(f,"origins_realm_harvest",fiber(1,3),423231);
        check(LockbankNativeRead.material(f)==LockbankNativeRead.Supply.NONE);
        set(f,"origins_realm_harvest",fiber(1,2),423230);
        check(LockbankNativeRead.material(f)==LockbankNativeRead.Supply.NONE);
        var w=new class_1799(class_1802.field_8407,2);
        set(w,"origins_craft",wrap(1),423241);
        check(LockbankNativeRead.material(w)==LockbankNativeRead.Supply.WRAP&&w.method_7947()==2);
        set(w,"origins_craft",wrap(3),423241);
        check(LockbankNativeRead.material(w)==LockbankNativeRead.Supply.NONE);
        set(w,"origins_craft",wrap(1),423231);
        check(LockbankNativeRead.material(w)==LockbankNativeRead.Supply.NONE);
        var x=new class_1799(class_1802.field_8647,1);
        var ba=UUID.randomUUID();var sn=UUID.randomUUID();
        set(x,"origins_lockbank_tool",pick(ba,sn,12),null);
        var identity=LockbankNativeRead.itemIdentity(x,ba);
        check(identity!=null&&identity.serial().equals(sn)&&identity.uses()==12);
        check(LockbankNativeRead.itemIdentity(x,UUID.randomUUID())==null);
        check(LockbankNativeRead.uniqueInventorySerial(i->i==7?x:class_1799.field_8037,identity));
        var clone=new class_1799(class_1802.field_8647,1);
        set(clone,"origins_lockbank_tool",pick(UUID.randomUUID(),sn,0),423232);
        check(!LockbankNativeRead.uniqueInventorySerial(i->i==7?x:i==40?clone:class_1799.field_8037,identity));
        check(!LockbankNativeRead.uniqueInventorySerial(i->class_1799.field_8037,identity));
        set(x,"origins_lockbank_tool",pick(ba,sn,0),null);
        check(LockbankNativeRead.itemIdentity(x,ba)==null);
        set(x,"origins_lockbank_tool",pick(ba,sn,12),423232);
        check(LockbankNativeRead.itemIdentity(x,ba)==null);
        check(LockbankNativeRead.level(3,3)&&LockbankNativeRead.level(10,45)
             &&!LockbankNativeRead.level(3,1)&&!LockbankNativeRead.level(3,6)&&!LockbankNativeRead.level(11,45));
        System.out.println("Lockbank native inventory codec and closed controls passed");
    }
}
