package origins.partybond.root;

import java.util.Set;
import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2520;
import net.minecraft.class_7225;
import java.util.UUID;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_3222;
import net.minecraft.class_9334;

/** OFF exact selected-hand Nozzle evidence. No issuer, grade assignment, equip authority or inferred display-name match. */
final class NativeF030WeaponCustody {
    static final String KEY=VanilliteIceBeam.NOZZLE;
    private static final Set<String> KEYS=Set.of("schema","owner","instance","item","slot","family","species","grade","custody_epoch");
    record Weapon(Object independentDurableTitle,UUID owner,UUID instance,UUID generation,long epoch,int approvedGrade,
                  class_1799 exactHand,class_1799 issuedReference,String issuedFingerprint,boolean verifiedTitle){
        boolean same(Weapon w){return w!=null&&independentDurableTitle==w.independentDurableTitle&&owner!=null&&owner.equals(w.owner)
            &&instance!=null&&instance.equals(w.instance)&&generation!=null&&generation.equals(w.generation)&&epoch==w.epoch
            &&approvedGrade==w.approvedGrade&&exactHand==w.exactHand&&issuedReference==w.issuedReference&&issuedFingerprint!=null&&issuedFingerprint.equals(w.issuedFingerprint)&&verifiedTitle&&w.verifiedTitle;}
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private static class_2487 marker(class_1799 item){
        if(item==null||item.method_7960())return null;
        var data=item.method_57824(class_9334.field_49628);if(data==null)return null;
        var nbt=data.method_57461();return nbt.method_10573("origins_equipment",10)?nbt.method_10562("origins_equipment"):null;
    }
    private static UUID serial(class_1799 item){var m=marker(item);return m!=null&&m.method_25928("instance")?m.method_25926("instance"):null;}
    private static boolean nozzle(class_1799 item){var m=marker(item);return m!=null&&KEY.equals(m.method_10558("item"));}
    static boolean markerExact(class_1799 item,Weapon w){
        var m=marker(item);
        return m!=null&&m.method_10541().equals(KEYS)&&m.method_10573("schema",3)&&m.method_10550("schema")==2
            &&m.method_10573("custody_epoch",4)&&m.method_10537("custody_epoch")==w.epoch
            &&m.method_25928("owner")&&w.owner.equals(m.method_25926("owner"))&&w.instance.equals(serial(item))
            &&m.method_10573("item",8)&&KEY.equals(m.method_10558("item"))&&m.method_10573("slot",8)&&"weapon".equals(m.method_10558("slot"))
            &&m.method_10573("family",8)&&"F030".equals(m.method_10558("family"))&&m.method_10573("species",8)&&"cobblemon:vanillite".equals(m.method_10558("species"))
            &&m.method_10573("grade",3)&&m.method_10550("grade")==w.approvedGrade&&item.method_7947()==1&&item.method_7914()==1;
    }
    static boolean verifies(class_3222 p,int selected,class_1799 hand,Weapon w){
        if(p==null||hand==null||selected<0||selected>8)return false;
        var inv=p.method_31548();
        if(inv.field_7545!=selected||inv.method_5438(selected)!=hand||p.method_6047()!=hand)return false;
        if(w==null)return !nozzle(hand); // independent slot-known proof is required by caller.
        if(!w.verifiedTitle||w.independentDurableTitle==null||w.independentDurableTitle==hand||!real(w.owner)||!p.method_5667().equals(w.owner)
            ||!real(w.instance)||!real(w.generation)||w.epoch<1||w.approvedGrade<1||w.exactHand!=hand||w.issuedReference==null||w.issuedReference==hand
            ||!markerExact(hand,w)||!markerExact(w.issuedReference,w)||!class_1799.method_31577(hand,w.issuedReference)
            ||w.issuedFingerprint==null||!w.issuedFingerprint.matches("^[a-f0-9]{64}$")
            ||!w.issuedFingerprint.equals(fingerprint(hand,p.method_37908().method_30349()))
            ||!w.issuedFingerprint.equals(fingerprint(w.issuedReference,p.method_37908().method_30349())))return false;
        int count=0;
        for(int i=0;i<41;i++){var stack=inv.method_5438(i);if(stack==null)return false;
            if(w.instance.equals(serial(stack))){if(i!=selected||stack!=hand)return false;count++;}}
        return count==1&&inv.field_7545==selected&&p.method_6047()==hand&&class_1799.method_31577(hand,w.issuedReference);
    }
    static String fingerprint(class_1799 stack,class_7225.class_7874 registry){
        if(stack==null||registry==null||stack.method_7960())return null;
        try{
            var ops=registry.method_57093(class_2509.field_11560);
            var encoded=class_1799.field_24671.encodeStart(ops,stack).getOrThrow();
            var bytes=new ByteArrayOutputStream(){
                @Override public synchronized void write(int b){if(count>=65536)throw new IllegalStateException("oversize gear");super.write(b);}
                @Override public synchronized void write(byte[] b,int o,int n){if(n<0||n>65536-count)throw new IllegalStateException("oversize gear");super.write(b,o,n);}
            };
            try(var out=new DataOutputStream(bytes)){out.writeUTF("origins/immutable-native-equipment/title-v2");tag(out,encoded,0);}
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes.toByteArray()));
        }catch(IOException|NoSuchAlgorithmException|RuntimeException|LinkageError denied){return null;}
    }
    private static void tag(DataOutputStream out,class_2520 v,int depth)throws IOException{
        if(depth>32)throw new IllegalStateException("excess NBT nesting");
        out.writeByte(v.method_10711());
        if(v instanceof class_2487 c){var keys=c.method_10541().stream().sorted().toList();out.writeInt(keys.size());
            for(var k:keys){out.writeUTF(k);tag(out,c.method_10580(k),depth+1);}}
        else if(v instanceof class_2499 l){out.writeInt(l.size());for(var i:l)tag(out,i,depth+1);}
        else v.method_10713(out);
    }
    private NativeF030WeaponCustody(){}
}
