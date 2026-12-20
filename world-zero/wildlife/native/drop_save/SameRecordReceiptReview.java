package origins.wilddrops.save;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Pattern;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_7225;

/** Exact offline NbtIo/Fabric attachment comparison. No actual player-save path or grant implementation. */
final class SameRecordReceiptReview {
    static final String ATTACHMENT="origins:drop_save_receipt_review";
    static final String GUARD="origins_drop_save_review_only";
    static final int LIMIT=1_000_000;
    private static final int VERSION=3955;
    private static final Pattern HEX=Pattern.compile("[0-9a-f]{64}");
    private SameRecordReceiptReview(){}
    record Mark(String intent,String claim,String digest,long generation) {}
    record Record(UUID owner,UUID world,List<Mark> entries) {
        Record {entries=List.copyOf(entries);}
    }
    record Expected(UUID owner,UUID world,long generation,String bytesDigest) {}
    private static final Codec<Mark> MARK=RecordCodecBuilder.create(x->x.group(
        Codec.STRING.fieldOf("intent").forGetter(Mark::intent),
        Codec.STRING.fieldOf("claim").forGetter(Mark::claim),
        Codec.STRING.fieldOf("digest").forGetter(Mark::digest),
        Codec.LONG.fieldOf("generation").forGetter(Mark::generation)
    ).apply(x,Mark::new));
    private static final Codec<UUID> UUID_CODEC=Codec.STRING.comapFlatMap(raw->{
        try {
            var trial=UUID.fromString(raw);
            return present(trial)&&trial.toString().equals(raw)?DataResult.success(trial):DataResult.error(()->"bad UUID");
        } catch(IllegalArgumentException invalid){return DataResult.error(()->"bad UUID");}
    },UUID::toString);
    static final Codec<Record> CODEC=RecordCodecBuilder.<Record>create(x->x.group(
        UUID_CODEC.fieldOf("owner").forGetter(Record::owner),
        UUID_CODEC.fieldOf("world").forGetter(Record::world),
        MARK.listOf(1,64).fieldOf("entries").forGetter(Record::entries)
    ).apply(x,Record::new)).validate(r->valid(r)?DataResult.success(r):DataResult.error(()->"invalid ordered receipt history"));

    private static boolean present(UUID u){return u!=null&&(u.getLeastSignificantBits()!=0||u.getMostSignificantBits()!=0);}
    private static boolean h(String s){return s!=null&&HEX.matcher(s).matches();}
    static boolean valid(Record r){
        if(r==null||!present(r.owner())||!present(r.world())||r.entries().isEmpty()||r.entries().size()>64)return false;
        var used=new HashSet<String>();var claims=new HashSet<String>();
        long previous=0;
        for(var m:r.entries()){
            if(m==null||!h(m.intent())||!h(m.claim())||!h(m.digest())||m.generation()<=previous
                    ||!used.add(m.intent())||!claims.add(m.claim()))return false;
            previous=m.generation();
        }
        return true;
    }

    private static void need(boolean v,String why){
        if(!v)throw new IllegalStateException(why);
    }
    static String sha(byte[] raw){
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
        catch(NoSuchAlgorithmException expected){throw new AssertionError(expected);}
    }
    static class_2487 seal(class_2487 root,Record wanted,AttachmentType<Record> type,class_7225.class_7874 registry){
        need(valid(wanted)&&type!=null&&type.isPersistent()&&!type.isSynced()&&type.copyOnDeath()
              &&type.identifier().toString().equals(ATTACHMENT)&&type.persistenceCodec()==CODEC,
              "exact offline attachment descriptor required");
        verifyRoot(root,wanted.owner(),wanted.world(),registry);
        var prev=extract(root,type,registry);
        if(prev==null)need(wanted.entries().size()==1,"no genesis history");
        else need(prev.owner().equals(wanted.owner())&&prev.world().equals(wanted.world())
            &&wanted.entries().size()==prev.entries().size()+1
            &&wanted.entries().subList(0,prev.entries().size()).equals(prev.entries()),"history rewrite or replay");
        var work=root.method_10553();
        var encoded=new class_2487();
        var attachments=new IdentityHashMap<AttachmentType<?>,Object>();
        attachments.put(type,wanted);
        AttachmentSerializingImpl.serializeAttachmentData(encoded,registry,attachments);
        var n=encoded.method_10562("fabric:attachments");
        need(n.method_10541().equals(Set.of(ATTACHMENT))&&n.method_10573(ATTACHMENT,10),
             "Fabric skipped receipt codec");
        // Real serializer replaces the attachments compound on its target.
        // Merge into the cloned root without touching any unrelated attachment.
        var retained=work.method_10562("fabric:attachments");
        retained.method_10566(ATTACHMENT,n.method_10580(ATTACHMENT));
        work.method_10566("fabric:attachments",retained);
        need(wanted.equals(extract(work,type,registry)),"native Fabric attachment did not deserialize exactly");
        return work;
    }
    private static Record extract(class_2487 root,AttachmentType<Record> type,class_7225.class_7874 registry){
        if(!root.method_10545("fabric:attachments"))return null;
        need(root.method_10573("fabric:attachments",10),"invalid attachment root");
        var holder=root.method_10562("fabric:attachments");
        if(!holder.method_10545(ATTACHMENT))return null;
        need(holder.method_10573(ATTACHMENT,10),"missing native record type");
        // Read only the review key through the actual pinned Fabric deserializer.
        // It logs/skips unknown or invalid payloads, but this proof rejects a skipped key.
        var isolated=new class_2487();
        var only=new class_2487();
        only.method_10566(ATTACHMENT,holder.method_10580(ATTACHMENT));
        isolated.method_10566("fabric:attachments",only);
        var read=AttachmentSerializingImpl.deserializeAttachmentData(isolated,registry);
        Object value=read==null?null:read.get(type);
        need(value instanceof Record&&valid((Record)value),"Fabric skipped or malformed immutable receipt");
        return (Record)value;
    }
    private static void verifyRoot(class_2487 root,UUID owner,UUID world,class_7225.class_7874 registry){
        need(root!=null&&root.method_10573("DataVersion",3)&&root.method_10550("DataVersion")==VERSION
             &&root.method_25928("UUID")&&owner.equals(root.method_25926("UUID"))
             &&root.method_10573(GUARD,8)&&world.toString().equals(root.method_10558(GUARD))
             &&root.method_10573("Inventory",9),"not this offline review world/owner/player-shaped snapshot");
        var inventory=root.method_10554("Inventory",10);
        need(inventory.size()<=41,"too many saved inventory slots");
        // Do not mistake a wrong list element type for an empty native list.
        need(root.method_10580("Inventory").equals(inventory),"invalid saved inventory element type");
        var validSlots=new HashSet<Integer>();
        var nbt=registry.method_57093(class_2509.field_11560);
        for(int j=0;j<inventory.size();j++){
            var row=inventory.method_10602(j);
            int slot=row.method_10571("Slot");
            need(row.method_10573("Slot",1)&&((slot>=0&&slot<36)||(slot>=100&&slot<=103)||slot==-106)
                &&validSlots.add(slot),"invalid or duplicate native inventory slot");
            var item=class_1799.field_24671.parse(nbt,row).getOrThrow();
            need(!item.method_7960()&&item.method_7947()>=1&&item.method_7947()<=item.method_7914(),
                 "malformed native stack");
        }
    }
    static byte[] encode(class_2487 root)throws IOException{
        var output=new ByteArrayOutputStream();
        class_2507.method_10634(root,output);
        byte[] body=output.toByteArray();
        need(body.length<=LIMIT,"oversize offline archive");
        return body;
    }
    static Record recover(byte[] raw,Expected expected,AttachmentType<Record> type,class_7225.class_7874 registry)
        throws IOException{
        need(raw!=null&&raw.length>0&&raw.length<=LIMIT&&expected!=null
             &&present(expected.owner())&&present(expected.world())&&expected.generation()>0
             &&h(expected.bytesDigest())&&expected.bytesDigest().equals(sha(raw)),"unknown generation; no older-file fallback");
        var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(LIMIT));
        verifyRoot(root,expected.owner(),expected.world(),registry);
        var record=extract(root,type,registry);
        need(record!=null&&record.owner().equals(expected.owner())&&record.world().equals(expected.world())
           &&record.entries().getLast().generation()==expected.generation(),"missing or stale exact durable generation");
        return record;
    }
}
