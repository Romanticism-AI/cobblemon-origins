package origins.nativeproof;

import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_3222;
import net.minecraft.class_6903;
import net.minecraft.class_7225;

/** Detached entire inventory before/after pickup, not a credit or item writer. */
final class ModeCaptureMissInventory {
    static class_1799[] snapshot(class_3222 player){
        var inv=player.method_31548();var out=new class_1799[41];
        for(int i=0;i<out.length;i++){var s=inv.method_5438(i);if(s==null)return null;out[i]=s.method_7972();}
        return out;
    }
    static boolean same(class_1799 a,class_1799 b){
        if(a==null||b==null||a.method_7960()!=b.method_7960())return false;
        return a.method_7960()||a.method_7947()==b.method_7947()&&class_1799.method_31577(a,b);
    }
    static boolean same(class_1799[] a,class_1799[] b){
        if(a==null||b==null||a.length!=41||b.length!=41)return false;
        for(int i=0;i<41;i++)if(!same(a[i],b[i]))return false;return true;
    }
    static int singleReturn(class_1799[] before,class_1799[] after,class_1799 unit){
        if(before==null||after==null||before.length!=41||after.length!=41||unit==null||unit.method_7960()||unit.method_7947()!=1)return -1;
        int changed=-1;
        for(int i=0;i<41;i++){
            var a=before[i];var b=after[i];if(same(a,b))continue;
            if(changed!=-1||i>=36||a==null||b==null||b.method_7960()||!class_1799.method_31577(b,unit)
                ||!(a.method_7960()&&b.method_7947()==1||!a.method_7960()&&class_1799.method_31577(a,unit)
                    &&a.method_7947()>=1&&b.method_7947()==a.method_7947()+1&&b.method_7947()<=b.method_7914()))return -1;
            changed=i;
        }
        return changed;
    }
    static String digest(class_1799[] inventory,int selected,class_7225.class_7874 registry)throws Exception{
        if(inventory==null||inventory.length!=41||selected<0||selected>8||registry==null)return null;
        var raw=new StringBuilder("ORIGINS-STAGE33-MISS-PICKUP-INVENTORY-V1\n").append(selected).append('\n');
        var ops=class_6903.method_46632(JsonOps.INSTANCE,registry);
        for(int i=0;i<inventory.length;i++){
            var s=inventory[i];if(s==null)return null;raw.append(i).append('=');
            if(s.method_7960())raw.append('-');
            else raw.append(ModeCaptureBallFingerprint.canonical(class_1799.field_24671.encodeStart(ops,s).getOrThrow()));
            raw.append('\n');if(raw.length()>524288)return null;
        }
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw.toString().getBytes(StandardCharsets.UTF_8)));
    }
    private ModeCaptureMissInventory(){}
}
