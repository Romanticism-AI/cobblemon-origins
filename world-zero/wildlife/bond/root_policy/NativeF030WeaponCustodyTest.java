package origins.partybond.root;
import java.util.UUID;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2487;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_9279;
import net.minecraft.class_9280;
import net.minecraft.class_9334;
final class NativeF030WeaponCustodyTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static void marker(class_1799 stack,UUID owner,UUID serial,long epoch,int fixtureGrade){
        var m=new class_2487();m.method_10569("schema",2);m.method_10544("custody_epoch",epoch);
        m.method_25927("owner",owner);m.method_25927("instance",serial);m.method_10582("item",NativeF030WeaponCustody.KEY);
        m.method_10582("family","F030");m.method_10582("species","cobblemon:vanillite");m.method_10582("slot","weapon");m.method_10569("grade",fixtureGrade);
        var n=new class_2487();n.method_10566("origins_equipment",m);stack.method_57379(class_9334.field_49628,class_9279.method_57456(n));
    }
    public static void main(String[] args){
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var owner=UUID.randomUUID();var serial=UUID.randomUUID();var generation=UUID.randomUUID();
        // Fixture only; grade 2 is a test value, NOT a Nozzle approval, product or issuer.
        var stack=new class_1799(class_1802.field_8370,1);marker(stack,owner,serial,3,2);
        var ref=stack.method_7972();var hash=NativeF030WeaponCustody.fingerprint(stack,reg);
        ok(hash!=null&&hash.length()==64&&hash.equals(NativeF030WeaponCustody.fingerprint(ref,reg)));
        var weapon=new NativeF030WeaponCustody.Weapon(new Object(),owner,serial,generation,3,2,stack,ref,hash,true);
        ok(NativeF030WeaponCustody.markerExact(stack,weapon)&&NativeF030WeaponCustody.markerExact(ref,weapon));
        var changed=stack.method_7972();changed.method_57379(class_9334.field_49637,new class_9280(999));
        ok(!hash.equals(NativeF030WeaponCustody.fingerprint(changed,reg)));
        marker(changed,owner,serial,4,2);ok(!NativeF030WeaponCustody.markerExact(changed,weapon));
        marker(changed,owner,serial,3,1);ok(!NativeF030WeaponCustody.markerExact(changed,weapon));
        ok(!NativeF030WeaponCustody.verifies(null,0,stack,weapon));
        System.out.println("PASS F030 exact native title-v2 serialized fingerprint, owner/epoch/grade marker and absent actual selected player custody refused");
    }
}
