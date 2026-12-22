package origins.equipment;

import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;
import origins.qa.lifecycle.Stage33NativeOwnerFence;

/** Concrete typed native basic crafting writer. Material debit and actual issued stack share one saved file.
 * Independently durable paid serial reservation/title adoption and common owner STARTED are mandatory. */
final class Stage33BasicCraftWriter {
    private static final String ACTIVE_RUNTIME=null;
    interface Host{
        boolean exactPaidCraftAtWorkshop(class_3218 w,class_3222 p,Stage33BasicCraftReceipt.Mark m,String intent);
        default Stage33BasicVisualStackFactory.Seat exactVisualSeat(class_3218 w,class_3222 p,Stage33BasicCraftReceipt.Mark m){return null;}
        default Stage33BasicCraftRankProof.Signed earnedRank(class_3218 w,class_3222 p,Stage33BasicCraftReceipt.Mark m){return null;}
        boolean priorSettled(class_3218 w,class_3222 p,Stage33BasicCraftReceipt.Mark prior,Stage33BasicCraftReceipt.Mark next);
        boolean freshVirtualInventory(class_3218 w,class_3222 p,Stage33BasicCraftReceipt.Mark m);
        Path playerdata(class_3218 w);
        boolean durableStillFrozen(Stage33BasicCraftReceipt.Mark m,String intent);
        boolean commitNativePaidCraft(Proof proof);
        void quarantine(Stage33BasicCraftReceipt.Mark m);
    }
    private final Stage33NativeOwnerFence shared;private final Host host;private final AttachmentType<Map<String,class_1799>> virtualType;
    private final AttachmentType<Stage33BasicCraftReceipt.Mark> craftType;private final Stage33BasicCraftProjection.Index recipes;private final Stage33BasicNativeGear.Index gear;
    private final SecretKey qualityKey,receiptKey,rankKey;private final Method save;private final boolean visualOnly;
    private Stage33BasicCraftWriter(Stage33NativeOwnerFence f,Host h,AttachmentType<Map<String,class_1799>> v,AttachmentType<Stage33BasicCraftReceipt.Mark> t,
        Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey quality,SecretKey receipt,SecretKey rank,Method save,boolean visualOnly){
        shared=f;host=h;virtualType=v;craftType=t;this.recipes=recipes;this.gear=gear;qualityKey=quality;receiptKey=receipt;rankKey=rank;this.save=save;this.visualOnly=visualOnly;
    }
    static boolean changedStack(class_1799 before,class_1799 after){return !class_1799.method_7973(before,after);}
    static boolean descriptor(AttachmentType<Stage33BasicCraftReceipt.Mark> type){
        return type!=null&&Stage33BasicCraftReceipt.ID.equals(type.identifier().toString())&&type.isPersistent()&&!type.isSynced()&&type.copyOnDeath()&&type.persistenceCodec()==Stage33BasicCraftReceipt.CODEC;
    }
    static Stage33BasicCraftWriter candidate(boolean requested,String runtime,Stage33NativeOwnerFence f,Host host,
        AttachmentType<Map<String,class_1799>> v,AttachmentType<Stage33BasicCraftReceipt.Mark> c,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey quality,SecretKey receipt)throws Exception{
        if(!requested)return null;throw new IllegalStateException("exact independent earned-rank proof key required");
    }
    static Stage33BasicCraftWriter candidate(boolean requested,String runtime,Stage33NativeOwnerFence f,Host host,
        AttachmentType<Map<String,class_1799>> v,AttachmentType<Stage33BasicCraftReceipt.Mark> c,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey quality,SecretKey receipt,SecretKey rank)throws Exception{
        return candidate(requested,runtime,f,host,v,c,recipes,gear,quality,receipt,rank,false);
    }
    static Stage33BasicCraftWriter candidate(boolean requested,String runtime,Stage33NativeOwnerFence f,Host host,
        AttachmentType<Map<String,class_1799>> v,AttachmentType<Stage33BasicCraftReceipt.Mark> c,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,SecretKey quality,SecretKey receipt,SecretKey rank,boolean visualOnly)throws Exception{
        if(!requested)return null;
        if(ACTIVE_RUNTIME==null||!ACTIVE_RUNTIME.equals(runtime)||f==null||host==null||!Stage33GearNativeWriter.gearDescriptor(v)||!descriptor(c)||
            recipes==null||gear==null||quality==null||receipt==null||rank==null||rank.getEncoded()==null||rank.getEncoded().length!=32||!"HmacSHA256".equals(rank.getAlgorithm())||Arrays.equals(rank.getEncoded(),new byte[32])||Arrays.equals(rank.getEncoded(),quality.getEncoded())||Arrays.equals(rank.getEncoded(),receipt.getEncoded())||quality.getEncoded()==null||receipt.getEncoded()==null||
            quality.getEncoded().length!=32||receipt.getEncoded().length!=32||!"HmacSHA256".equals(quality.getAlgorithm())||!"HmacSHA256".equals(receipt.getAlgorithm())||Arrays.equals(quality.getEncoded(),new byte[32])||Arrays.equals(receipt.getEncoded(),new byte[32])||Arrays.equals(quality.getEncoded(),receipt.getEncoded()))throw new IllegalStateException("no reviewed active basic gear craft host");
        var method=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(!method.trySetAccessible()||method.getReturnType()!=Void.TYPE)throw new IllegalStateException("native player save ABI changed");
        return new Stage33BasicCraftWriter(f,host,v,c,recipes,gear,quality,receipt,rank,method,visualOnly);
    }
    private Stage33GearSlotProjection.Snapshot capture(class_3222 p,boolean absent){
        var a=(AttachmentTarget)p;var map=a.getAttached(virtualType);if(map==null&&!absent)return null;
        try{
            var v=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);
            if(map!=null)map.forEach((k,s)->v.put(Stage33GearSlotProjection.Slot.valueOf(k),s));
            var inv=p.method_31548();var items=new class_1799[41];for(int i=0;i<41;i++)items[i]=inv.method_5438(i);
            return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,items,v);
        }catch(RuntimeException|LinkageError fail){return null;}
    }
    private boolean held(Stage33NativeOwnerFence.WriteToken token,Stage33BasicCraftReceipt.Mark m,String intent){return shared.stillFrozen(token)&&host.durableStillFrozen(m,intent);}
    private void quarantine(Stage33NativeOwnerFence.WriteToken token,Stage33BasicCraftReceipt.Mark m){shared.quarantine(token);host.quarantine(m);}
    static final class Work{
        private final Stage33BasicCraftWriter writer;private final Stage33BasicCraftReceipt.Mark mark;private final Stage33BasicCraftReceipt.Projection expected;
        private final Stage33NativeOwnerFence.WriteToken token;private final String intent;private final Path directory;private final class_7225.class_7874 registry;private final Thread nativeThread;private final long committedTick;
        private boolean used;
        private Work(Stage33BasicCraftWriter w,Stage33BasicCraftReceipt.Mark m,Stage33BasicCraftReceipt.Projection p,Stage33NativeOwnerFence.WriteToken t,String i,Path d,class_7225.class_7874 r,long committedTick){
            writer=w;mark=m;expected=p;token=t;intent=i;directory=d;registry=r;nativeThread=Thread.currentThread();this.committedTick=committedTick;}
        private synchronized boolean beginVerify(){if(used)return false;used=true;return true;}
    }
    static final class Proof{
        private final Stage33BasicCraftReceipt.Mark mark;private final String nativeFile;private final byte[] payload,tag;
        private Proof(Stage33BasicCraftReceipt.Mark mark,String file,byte[] payload,byte[] tag){this.mark=mark;nativeFile=file;this.payload=payload.clone();this.tag=tag.clone();}
        Stage33BasicCraftReceipt.Mark mark(){return mark;}String nativeFile(){return nativeFile;}byte[] payload(){return payload.clone();}byte[] tag(){return tag.clone();}
    }
    Work dispatch(class_3218 world,class_3222 p,Stage33BasicCraftReceipt.Mark m)throws Exception{
        if(world==null||p==null||!Stage33BasicCraftReceipt.valid(m)||!p.method_5667().equals(m.scope().owner())||p.method_37908()!=world||!p.method_5805())return null;
        var server=world.method_8503();if(!server.method_18854()||server.method_3760().method_14602(p.method_5667())!=p||world.method_8510()<m.detail().tick()||world.method_8510()-m.detail().tick()>40)return null;
        var intent=Stage33BasicCraftReceipt.planSha(m);var rank=Stage33BasicCraftRankProof.verify(host.earnedRank(world,p,m),m,world.method_8510(),rankKey);if(rank==null)return null;
        if(intent==null||!host.exactPaidCraftAtWorkshop(world,p,m,intent)||!host.durableStillFrozen(m,intent))return null;
        var token=shared.claim(p,"GEAR_CRAFT",m.scope().nonce(),intent);if(token==null)return null;
        try{
            var actor=(AttachmentTarget)p;var previous=actor.getAttached(craftType);
            if(!Stage33BasicCraftReceipt.previous(previous,m)||!host.priorSettled(world,p,previous,m)){quarantine(token,m);return null;}
            boolean fresh=actor.getAttached(virtualType)==null&&host.freshVirtualInventory(world,p,m);
            var before=capture(p,fresh);var visuals=visualOnly?host.exactVisualSeat(world,p,m):null;var expected=visualOnly?Stage33BasicCraftReceipt.projectVisual(m,before,recipes,gear,world.method_30349(),qualityKey,visuals):Stage33BasicCraftReceipt.project(m,before,recipes,gear,world.method_30349(),qualityKey);var dir=host.playerdata(world);
            if(visualOnly){var repeat=Stage33BasicCraftReceipt.projectVisual(m,before,recipes,gear,world.method_30349(),qualityKey,host.exactVisualSeat(world,p,m));if(repeat==null||expected==null||!Stage33GearSavedProjection.same(expected.expected(),repeat.expected())){quarantine(token,m);return null;}}
            if(expected==null||dir==null||!held(token,m,intent)||!Stage33GearSavedProjection.same(before,capture(p,fresh))||!host.exactPaidCraftAtWorkshop(world,p,m,intent)||!rank.same(Stage33BasicCraftRankProof.verify(host.earnedRank(world,p,m),m,world.method_8510(),rankKey))){quarantine(token,m);return null;}
            var inv=p.method_31548();
            // Only changed bag slots. Armor, offhand, selected slot and actual virtual stacks remain exact.
            for(int n=0;n<36;n++)if(changedStack(before.stack(n),expected.expected().stack(n)))inv.method_5447(n,expected.expected().stack(n));
            if(fresh)actor.setAttached(virtualType,Map.of());
            inv.method_5431();
            if(!Stage33GearSavedProjection.same(expected.expected(),capture(p,false))||!held(token,m,intent))throw new IllegalStateException("native basic craft conservation uncertain");
            actor.setAttached(craftType,m);
            if(!m.equals(actor.getAttached(craftType))||!held(token,m,intent))throw new IllegalStateException("native basic craft marker uncertain");
            save.invoke(server.method_3760(),p);return new Work(this,m,expected,token,intent,dir,world.method_30349(),world.method_8510());
        }catch(Exception|LinkageError failure){quarantine(token,m);throw failure;}
    }
    private byte[] durableRead(Work w)throws Exception{
        Path dir=w.directory;
        if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
        Path file=dir.resolve(w.mark.scope().owner()+".dat");
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
        var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(before.fileKey()==null||before.size()<1||before.size()>8*1024*1024)return null;
        byte[] raw;
        try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
            ch.force(true);var buffer=ByteBuffer.allocate((int)before.size());while(buffer.hasRemaining())if(ch.read(buffer)<0)return null;
            if(ch.size()!=before.size())return null;raw=buffer.array();
        }
        try(var p=FileChannel.open(dir,StandardOpenOption.READ)){p.force(true);}
        var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        return before.fileKey().equals(after.fileKey())&&before.size()==after.size()&&before.lastModifiedTime().equals(after.lastModifiedTime())&&
            Arrays.equals(raw,Files.readAllBytes(file))&&held(w.token,w.mark,w.intent)?raw:null;
    }
    boolean verifyAndCommit(Work w)throws Exception{
        if(w==null||w.writer!=this||Thread.currentThread()==w.nativeThread||!w.beginVerify())return false;
        try{
            if(!held(w.token,w.mark,w.intent)){quarantine(w.token,w.mark);return false;}
            var raw=durableRead(w);
            if(raw==null||!Stage33BasicCraftReceipt.readback(w.mark,class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024)),w.expected,w.registry)){quarantine(w.token,w.mark);return false;}
            String hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));byte[] payload=Stage33BasicCraftReceipt.committedCanonical(w.mark,hash,w.committedTick);
            var hmac=Mac.getInstance("HmacSHA256");hmac.init(receiptKey);hmac.update("origins/stage33-basic-craft/1\0".getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            var proof=new Proof(w.mark,hash,payload,hmac.doFinal(payload));
            if(!held(w.token,w.mark,w.intent)||!host.commitNativePaidCraft(proof)){quarantine(w.token,w.mark);return false;}
            // The shared owner fence remains held until independent durable title adoption and coordinator release.
            return true;
        }catch(Exception|LinkageError failure){quarantine(w.token,w.mark);throw failure;}
    }
}
