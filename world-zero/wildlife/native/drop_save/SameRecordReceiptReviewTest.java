package origins.wilddrops.save;

import com.mojang.serialization.JsonOps;
import com.google.gson.JsonParser;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.lang.reflect.Proxy;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.IdentityHashMap;
import java.util.UUID;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentTargetImpl;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_6903;
import net.minecraft.class_7225;
import net.minecraft.class_7887;

final class SameRecordReceiptReviewTest {
    private SameRecordReceiptReviewTest(){}
    private static final UUID OWNER=UUID.fromString("12345678-90ab-cdef-0001-000000000001");
    private static final UUID WORLD=UUID.fromString("12345678-90ab-cdef-0001-000000000002");
    private static final String MANIFEST="15eaa3deaddef866535056cbfb053cef0416150b18f74338d1296044289aa52f";
    private static final String ONLY_SCRATCH="same_record_offline_only";

    private static void check(boolean v,String why){if(!v)throw new AssertionError(why);}
    interface Try { void run()throws Exception; }
    private static void refused(Try operation)throws Exception{
        try{operation.run();throw new AssertionError("fail-closed probe unexpectedly passed");}
        catch(IllegalStateException|IOException expected){/* no durable receipt exposed */}
    }
    private static class_2487 item(class_7225.class_7874 reg,class_1799 value,int slot){
        var row=class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),value).getOrThrow();
        if(!(row instanceof class_2487 c))throw new AssertionError("expected native item compound");
        c.method_10567("Slot",(byte)slot);return c;
    }
    private static class_2487 root(class_7225.class_7874 reg,class_1799 first,class_1799 second,int count){
        var out=new class_2487();
        out.method_10569("DataVersion",3955);
        out.method_25927("UUID",OWNER);
        out.method_10582(SameRecordReceiptReview.GUARD,WORLD.toString());
        out.method_10582("Dimension","minecraft:overworld");
        out.method_10569("XpLevel",8);
        var a=new class_2487();a.method_10582("othermod:private_claim","leave me byte-equivalent");
        out.method_10566("fabric:attachments",a);
        var slots=new class_2499();
        var stack=first.method_7972();stack.method_7939(count);
        slots.add(item(reg,stack,7));slots.add(item(reg,first,100));
        if(second!=null)slots.add(item(reg,second,35));
        out.method_10566("Inventory",slots);
        return out;
    }

    // Fixture-only publisher: only a new child of a self-owned disposable directory is allowed.
    // No playerdata path accepted; no replacement, no native world file, no receipt sink.
    private static void child(Path where,String fault)throws IOException{
        check(where.getFileName().toString().startsWith("origins-drop-record-review-")
            &&where.equals(where.toRealPath())&&Files.isRegularFile(where.resolve(ONLY_SCRATCH),LinkOption.NOFOLLOW_LINKS),
            "not the offline scratch workspace");
        Path raw=where.resolve("uncommitted-review.nbt");
        check(Files.isRegularFile(raw,LinkOption.NOFOLLOW_LINKS)&&Files.size(raw)<=SameRecordReceiptReview.LIMIT,
              "not the prepared fixture");
        byte[] bytes=Files.readAllBytes(raw);
        Path temp=Files.createTempFile(where,"scratch-generation-",".nbt");
        try(var c=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
            var b=ByteBuffer.wrap(bytes);
            while(b.hasRemaining())c.write(b);
            c.force(true);
        }
        if(fault.equals("before"))Runtime.getRuntime().halt(71);
        try{Files.createLink(where.resolve("exact-candidate-generation.nbt"),temp);}
        catch(java.nio.file.FileAlreadyExistsException refused){Runtime.getRuntime().halt(73);}
        try(var dir=FileChannel.open(where,StandardOpenOption.READ)){dir.force(true);}
        Runtime.getRuntime().halt(72);
    }
    private static byte[] publishSource(byte[] state,Path raw)throws IOException{
        Files.write(raw,state,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);
        return state;
    }
    private static int interrupted(Path dir,String mode)throws Exception{
        var launcher=Path.of(System.getProperty("java.home"),"bin","java").toString();
        var worker=new ProcessBuilder(launcher,"-Xmx40m","-XX:+UseSerialGC","-XX:ActiveProcessorCount=1","-cp",System.getProperty("java.class.path"),
              SameRecordReceiptReviewTest.class.getName(),"child",dir.toString(),mode).inheritIO().start();
        if(!worker.waitFor(15,java.util.concurrent.TimeUnit.SECONDS)){
            worker.destroyForcibly();throw new AssertionError("offline worker timed out");
        }
        return worker.exitValue();
    }
    private static AttachmentTargetImpl target(Map<AttachmentType<?>,Object> values){
        return (AttachmentTargetImpl)Proxy.newProxyInstance(SameRecordReceiptReviewTest.class.getClassLoader(),
            new Class<?>[]{AttachmentTargetImpl.class},(self,method,args)->switch(method.getName()){
                case "fabric_getAttachments" -> values;
                case "setAttached" -> values.put((AttachmentType<?>)args[0],args[1]);
                default -> throw new AssertionError("unexpected offline transfer method "+method.getName());
            });
    }
    public static void main(String[] args)throws Exception{
        if(args.length==3&&args[0].equals("child")){child(Path.of(args[1]),args[2]);return;}
        byte[] manifest=Files.readAllBytes(Path.of(args[0]));
        check(MANIFEST.equals(SameRecordReceiptReview.sha(manifest)),"not the exact canonical V5 descriptors");
        var items=JsonParser.parseString(new String(manifest,java.nio.charset.StandardCharsets.UTF_8))
            .getAsJsonObject().getAsJsonObject("items");
        class_155.method_36208();class_2966.method_12851();
        var reg=class_7887.method_46817();
        var j=class_6903.method_46632(JsonOps.INSTANCE,reg);
        var first=class_1799.field_24671.parse(j,items.get("origins:drop_f039_venom_seal")).getOrThrow();
        var second=class_1799.field_24671.parse(j,items.get("origins:drop_shared_marsh_hide")).getOrThrow();
        // Explicit offline-only registration. Core code does not register any attachment type.
        var type=AttachmentRegistry.<SameRecordReceiptReview.Record>create(
            class_2960.method_60654(SameRecordReceiptReview.ATTACHMENT),
            builder->builder.persistent(SameRecordReceiptReview.CODEC).copyOnDeath());
        var defaultType=AttachmentRegistry.createPersistent(class_2960.method_60654("origins:drop_save_default_control"),
                                                             SameRecordReceiptReview.CODEC);
        var previous=new SameRecordReceiptReview.Mark("a".repeat(64),"b".repeat(64),"c".repeat(64),7);
        var current=new SameRecordReceiptReview.Mark("d".repeat(64),"e".repeat(64),"f".repeat(64),8);
        var r1=new SameRecordReceiptReview.Record(OWNER,WORLD,List.of(previous));
        var r2=new SameRecordReceiptReview.Record(OWNER,WORLD,List.of(previous,current));
        var nativeBefore=root(reg,first,null,63);
        refused(()->SameRecordReceiptReview.seal(nativeBefore,r1,defaultType,reg));
        var source=new IdentityHashMap<AttachmentType<?>,Object>();source.put(type,r1);source.put(defaultType,r1);
        var respawn=new IdentityHashMap<AttachmentType<?>,Object>();
        AttachmentTargetImpl.transfer(target(source),target(respawn),true);
        check(respawn.get(type)==r1&&!respawn.containsKey(defaultType),
              "pinned Fabric transfer did not preserve only immutable copy-on-death receipt");
        var sealedBefore=SameRecordReceiptReview.seal(nativeBefore,r1,type,reg);
        var intended=root(reg,first,second,64);
        intended.method_10566("fabric:attachments",sealedBefore.method_10562("fabric:attachments").method_10553());
        var sealed=SameRecordReceiptReview.seal(intended,r2,type,reg);
        check(!sealedBefore.method_10554("Inventory",10).equals(sealed.method_10554("Inventory",10)),
              "control did not contain actual native new inventory");
        check(sealed.method_10562("fabric:attachments").method_10558("othermod:private_claim").equals("leave me byte-equivalent"),
              "unrelated real attachment was lost");
        check(sealed.method_10554("Inventory",10).equals(intended.method_10554("Inventory",10))
             &&sealed.method_10550("XpLevel")==8&&sealed.method_10558("Dimension").equals("minecraft:overworld"),
              "attachment codec modified player inventory or collateral");
        refused(()->SameRecordReceiptReview.seal(sealed,r2,type,reg));
        var forged=new SameRecordReceiptReview.Mark(current.intent(),previous.claim(),current.digest(),8);
        refused(()->SameRecordReceiptReview.seal(sealedBefore,
             new SameRecordReceiptReview.Record(OWNER,WORLD,List.of(previous,forged)),type,reg));
        byte[] before=SameRecordReceiptReview.encode(sealedBefore);
        byte[] after=SameRecordReceiptReview.encode(sealed);
        var expected=new SameRecordReceiptReview.Expected(OWNER,WORLD,8,SameRecordReceiptReview.sha(after));
        var expectedOld=new SameRecordReceiptReview.Expected(OWNER,WORLD,7,SameRecordReceiptReview.sha(before));
        check(r1.equals(SameRecordReceiptReview.recover(before,expectedOld,type,reg)),"prior receipt control");
        check(r2.equals(SameRecordReceiptReview.recover(after,expected,type,reg)),"non-atomic buffer check");
        refused(()->SameRecordReceiptReview.recover(before,expected,type,reg));
        byte[] mailboxKey=new byte[32];java.util.Arrays.fill(mailboxKey,(byte)'M');
        refused(()->DungeonMailboxSaveReceipt.review(before,expected,type,reg,current.claim(),current.intent(),current.digest(),mailboxKey));
        refused(()->DungeonMailboxSaveReceipt.review(after,expected,type,reg,previous.claim(),current.intent(),current.digest(),mailboxKey));

        refused(()->SameRecordReceiptReview.recover(after,new SameRecordReceiptReview.Expected(UUID.randomUUID(),WORLD,8,
             SameRecordReceiptReview.sha(after)),type,reg));
        var tampered=sealed.method_10553();
        var holder=tampered.method_10562("fabric:attachments");
        holder.method_10582(SameRecordReceiptReview.ATTACHMENT,"bad:actual fabric codec must not accept");
        byte[] malformed=SameRecordReceiptReview.encode(tampered);
        refused(()->SameRecordReceiptReview.recover(malformed,
              new SameRecordReceiptReview.Expected(OWNER,WORLD,8,SameRecordReceiptReview.sha(malformed)),type,reg));
        var decoded=class_2507.method_10629(new ByteArrayInputStream(after),class_2505.method_53899(SameRecordReceiptReview.LIMIT));
        check(sealed.equals(decoded),"native compressed NBT did not preserve committed record");
        Path dir=Files.createTempDirectory("origins-drop-record-review-").toRealPath();
        try{
            Files.createFile(dir.resolve(ONLY_SCRATCH));
            publishSource(after,dir.resolve("uncommitted-review.nbt"));
            Files.write(dir.resolve("valid-earlier-review.nbt"),before);
            Path file=dir.resolve("exact-candidate-generation.nbt");
            check(interrupted(dir,"before")==71&&!Files.exists(file),"pre-publish process exit exposed a candidate");
            refused(()->SameRecordReceiptReview.recover(Files.readAllBytes(file),expected,type,reg));
            check(interrupted(dir,"after")==72&&Files.exists(file),"post-fsync process exit lost candidate");
            check(interrupted(dir,"after")==73,"second offline publication clobbered existing candidate");
            check(r2.equals(SameRecordReceiptReview.recover(Files.readAllBytes(file),expected,type,reg)),
                  "exact committed same record not recovered after real child termination");
            var mail=DungeonMailboxSaveReceipt.review(Files.readAllBytes(file),expected,type,reg,
                current.claim(),current.intent(),current.digest(),mailboxKey);
            var mailBody=String.join("\n","ORIGINS-DUNGEON-MAIL-SAVE-1",OWNER.toString(),WORLD.toString(),
                current.claim(),current.intent(),current.digest(),Long.toString(expected.generation()),expected.bytesDigest());
            var mac=javax.crypto.Mac.getInstance("HmacSHA256");
            mac.init(new javax.crypto.spec.SecretKeySpec(mailboxKey,"HmacSHA256"));
            check(java.util.Arrays.equals(mail.payload(),mailBody.getBytes(java.nio.charset.StandardCharsets.US_ASCII))
                &&mail.mac().equals(java.util.HexFormat.of().formatHex(mac.doFinal(mail.payload()))),
                "canonical signed saved-record mailbox acknowledgement");
            System.out.println("DUNGEON_MAIL_SAVE_VECTOR "+java.util.HexFormat.of().formatHex(mail.payload())+" "+mail.mac());

            Files.delete(file);
            refused(()->SameRecordReceiptReview.recover(Files.readAllBytes(file),expected,type,reg));
            refused(()->SameRecordReceiptReview.recover(Files.readAllBytes(dir.resolve("valid-earlier-review.nbt")),expected,type,reg));
        }finally{
            try(var contents=Files.walk(dir)){
                for(var n:contents.sorted(Comparator.reverseOrder()).toList())Files.delete(n);
            }
        }
        System.out.println("Pinned Fabric same-record receipt codec and abrupt filesystem controls passed");
    }
}
