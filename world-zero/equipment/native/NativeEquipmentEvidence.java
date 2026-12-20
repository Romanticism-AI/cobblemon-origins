package origins.equipment;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.IntFunction;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2520;
import net.minecraft.class_7225;
import net.minecraft.class_9334;

/** Unregistered evidence builder on actual native ItemStacks. Never an issuer or equip provider. */
final class NativeEquipmentEvidence {
    private static final String TAG="origins_equipment";
    private static final int LIMIT=65536;
    private static final Set<String> FIELDS=Set.of("schema","owner","instance","item","slot","family","species","grade");
    private static final Set<String> TITLE_FIELDS=Set.of("schema","owner","instance","item","slot","family","species","grade","custody_epoch");
    private static final Map<String,Rule> PILOTS=Map.of(
        "origins_signature:f028/trackplate_greaves",new Rule("feet","F028","cobblemon:swinub",1),
        "origins_signature:f033/riveted_oreguard",new Rule("chest","F033","cobblemon:aron",2),
        "origins_signature:f075/pursuit_horn",new Rule("relic","F075","cobblemon:houndour",3));
    private record Rule(String slot,String family,String species,int grade) {}
    record Witness(UUID owner,UUID instance,String item,String slot,String family,String species,int grade,
                   String identityEvidence,int inventoryIndex) {}
    record CustodyWitness(long epoch,Witness evidence) {}
    private NativeEquipmentEvidence(){}

    private static boolean uuid(UUID v){return v!=null&&(v.getLeastSignificantBits()!=0||v.getMostSignificantBits()!=0);}
    private static class_2487 marker(class_1799 item){
        if(item==null||item.method_7960())return null;
        var data=item.method_57824(class_9334.field_49628);
        if(data==null)return null;
        var nbt=data.method_57461();
        return nbt.method_10573(TAG,10)?nbt.method_10562(TAG):null;
    }
    private static UUID serial(class_1799 item){
        var m=marker(item);
        return m!=null&&m.method_25928("instance")?m.method_25926("instance"):null;
    }
    private static Rule rule(class_1799 item,UUID owner,UUID instance,long epoch){
        if(!uuid(owner)||!uuid(instance)||item==null||item.method_7960()||item.method_7947()!=1
                ||item.method_7914()!=1)return null;
        var m=marker(item);
        if(m==null||!m.method_10541().equals(epoch==0?FIELDS:TITLE_FIELDS)
                ||!m.method_10573("schema",3)||m.method_10550("schema")!=(epoch==0?1:2)
                ||epoch!=0&&(!m.method_10573("custody_epoch",4)||m.method_10537("custody_epoch")!=epoch)
                ||!m.method_25928("owner")||!owner.equals(m.method_25926("owner"))
                ||!instance.equals(serial(item))||!m.method_10573("item",8)||!m.method_10573("slot",8)
                ||!m.method_10573("family",8)||!m.method_10573("species",8)||!m.method_10573("grade",3))return null;
        var r=PILOTS.get(m.method_10558("item"));
        return r!=null&&r.slot().equals(m.method_10558("slot"))&&r.family().equals(m.method_10558("family"))
                &&r.species().equals(m.method_10558("species"))&&r.grade()==m.method_10550("grade")?r:null;
    }

    /** The reference stack MUST come from a separately trusted durable issuance ledger.
     * This reads a copied snapshot supplied by the closed host, not packet/creative inventory evidence.
     * It supplies no role, Bond, aspect affinity, paid custody, authenticated session or equip permission. */
    static Witness observe(IntFunction<class_1799> closedSlots,UUID owner,UUID instance,
            class_1799 issuedDefinition,class_7225.class_7874 registry){
        return observeEpoch(closedSlots,owner,instance,issuedDefinition,registry,0);
    }

    /** Only the closed durable title ledger can supply the exact current epoch and issued reference.
     * Neither a marker nor this returned observation can settle a transfer. */
    static CustodyWitness observeCustody(IntFunction<class_1799> closedSlots,UUID owner,UUID instance,long epoch,
            class_1799 issuedDefinition,class_7225.class_7874 registry){
        if(epoch<1)return null;
        var proof=observeEpoch(closedSlots,owner,instance,issuedDefinition,registry,epoch);
        return proof==null?null:new CustodyWitness(epoch,proof);
    }

    private static Witness observeEpoch(IntFunction<class_1799> closedSlots,UUID owner,UUID instance,
            class_1799 issuedDefinition,class_7225.class_7874 registry,long epoch){
        if(closedSlots==null||registry==null||!uuid(owner)||!uuid(instance))return null;
        try {
            var expected=rule(issuedDefinition,owner,instance,epoch);
            if(expected==null)return null;
            int found=-1;
            class_1799 nativeStack=null;
            for(int n=0;n<41;n++){
                var stack=closedSlots.apply(n);
                if(stack==null)return null; // incomplete inventory is not absence
                if(!instance.equals(serial(stack)))continue;
                if(found>=0)return null; // even a malformed/shadow serial is ambiguous
                found=n;nativeStack=stack;
            }
            if(found<0||nativeStack==null||!expected.equals(rule(nativeStack,owner,instance,epoch))
                ||!class_1799.method_31577(issuedDefinition,nativeStack))return null;
            var type=marker(nativeStack).method_10558("item");
            var ops=registry.method_57093(class_2509.field_11560);
            var state=class_1799.field_24671.encodeStart(ops,nativeStack).getOrThrow();
            var bytes=new ByteArrayOutputStream(){
                @Override public synchronized void write(int b){if(count>=LIMIT)throw new IllegalStateException("oversize stack");super.write(b);}
                @Override public synchronized void write(byte[] data,int off,int len){
                    if(len<0||len>LIMIT-count)throw new IllegalStateException("oversize stack");
                    super.write(data,off,len);
                }
            };
            try(var out=new DataOutputStream(bytes)){
                out.writeUTF(epoch==0?"origins/immutable-native-equipment/v1":"origins/immutable-native-equipment/title-v2");
                tag(out,state,0);
            }
            var fingerprint=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes.toByteArray()));
            return new Witness(owner,instance,type,expected.slot(),expected.family(),expected.species(),expected.grade(),fingerprint,found);
        } catch(IOException|NoSuchAlgorithmException|RuntimeException|LinkageError refused){return null;}
    }
    private static void tag(DataOutputStream out,class_2520 v,int depth)throws IOException{
        if(depth>32)throw new IllegalStateException("excess NBT nesting");
        out.writeByte(v.method_10711());
        if(v instanceof class_2487 c){
            var keys=c.method_10541().stream().sorted().toList();
            out.writeInt(keys.size());
            for(var k:keys){out.writeUTF(k);tag(out,c.method_10580(k),depth+1);}
        }else if(v instanceof class_2499 l){
            out.writeInt(l.size());
            for(var i:l)tag(out,i,depth+1);
        }else{
            // Native primitive/array serialization preserves the exact numeric tag widths.
            v.method_10713(out);
        }
    }
}
