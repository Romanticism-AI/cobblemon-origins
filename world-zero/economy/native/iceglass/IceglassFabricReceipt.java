package origins.iceglass;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.IdentityHashMap;
import java.util.UUID;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_2487;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;

/** Closed real Fabric attachment + native per-player save/readback candidate. */
final class IceglassFabricReceipt {
    static final String ID="origins:iceglass_commercial_receipt";
    static final int LIMIT=8*1024*1024;
    record Mark(int schema,UUID nonce,UUID owner,UUID session,UUID world,long revision,String before,String after,String geometry){}
    private static final Codec<UUID> UUID_CODEC=Codec.STRING.comapFlatMap(raw->{
        try{var u=UUID.fromString(raw);return IceglassNativeRead.uuid(u)&&u.toString().equals(raw)?DataResult.success(u):DataResult.error(()->"invalid UUID");}
        catch(IllegalArgumentException e){return DataResult.error(()->"invalid UUID");}
    },UUID::toString);
    static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(
        Codec.INT.fieldOf("schema").forGetter(Mark::schema),UUID_CODEC.fieldOf("nonce").forGetter(Mark::nonce),
        UUID_CODEC.fieldOf("owner").forGetter(Mark::owner),UUID_CODEC.fieldOf("session").forGetter(Mark::session),
        UUID_CODEC.fieldOf("world").forGetter(Mark::world),Codec.LONG.fieldOf("revision").forGetter(Mark::revision),
        Codec.STRING.fieldOf("before").forGetter(Mark::before),Codec.STRING.fieldOf("after").forGetter(Mark::after),Codec.STRING.fieldOf("geometry").forGetter(Mark::geometry)
    ).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid Iceglass receipt"));
    record SaveTicket(IceglassNativeMutation.Plan plan,Path directory,class_7225.class_7874 registry,Thread serverThread){}
    interface Host {
        /** Sole independent native admission. Must keep player and save path frozen. */
        boolean authorizedFrozen(class_3218 world,class_3222 player,IceglassNativeMutation.Plan plan);
        /** Exact configured native playerdata directory; never player-supplied. */
        Path playerDataDirectory(class_3218 world);
        /** Thread-safe independent freeze token check; must not read mutable Minecraft world off-thread. */
        boolean frozenTicket(SaveTicket ticket);
    }
    private final Host host;
    private final AttachmentType<Mark> type;
    private final Method save;
    private IceglassFabricReceipt(Host host,AttachmentType<Mark> type,Method save){this.host=host;this.type=type;this.save=save;}
    static IceglassFabricReceipt explicitReview(boolean enabled,Host host,AttachmentType<Mark> type)throws ReflectiveOperationException{
        if(!enabled)return new IceglassFabricReceipt(null,null,null);
        if(host==null||!descriptor(type))throw new IllegalArgumentException("exact persistent receipt authority required");
        var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);
        if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native per-player save ABI missing");
        return new IceglassFabricReceipt(host,type,save);
    }
    static boolean valid(Mark m){
        return m!=null&&m.schema()==1&&IceglassNativeRead.uuid(m.owner())&&IceglassNativeRead.uuid(m.nonce())
            &&IceglassNativeRead.uuid(m.world())&&IceglassNativeRead.uuid(m.session())&&m.revision()>0
            &&IceglassNativeRead.hash(m.before())&&IceglassNativeRead.hash(m.after())&&(IceglassAdmission.GEOMETRY.equals(m.geometry())||IceglassAdmission.CURRENT_GEOMETRY.equals(m.geometry()));
    }
    static boolean descriptor(AttachmentType<Mark> t){
        return t!=null&&t.identifier().toString().equals(ID)&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;
    }
    static Mark mark(IceglassNativeMutation.Plan p){
        var s=p.beforeSeat();return new Mark(1,p.nonce(),s.owner(),s.session(),s.world(),s.revision()+1,p.beforeSha(),p.afterSha(),s.geometry());
    }
    static class_2487 raw(Mark m){
        var c=new class_2487();c.method_10569("schema",m.schema());c.method_25927("nonce",m.nonce());c.method_25927("owner",m.owner());
        c.method_25927("session",m.session());c.method_25927("world",m.world());c.method_10544("revision",m.revision());
        c.method_10582("before",m.before());c.method_10582("after",m.after());c.method_10582("geometry",m.geometry());return c;
    }
    static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){
        if(root==null||!descriptor(type)||reg==null||!root.method_10573("fabric:attachments",10))return null;
        var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
        var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
        var decoded=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);
        Object value=decoded==null?null:decoded.get(type);
        return value instanceof Mark m&&valid(m)?m:null;
    }
    // Used only in detached native codec tests; runtime uses AttachmentTarget.setAttached.
    static class_2487 fixtureRoot(class_2487 root,Mark m,AttachmentType<Mark> type,class_7225.class_7874 reg){
        if(!descriptor(type)||!valid(m))throw new IllegalArgumentException("receipt fixture");
        var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);
        var encoded=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(encoded,reg,map);
        var holder=encoded.method_10562("fabric:attachments");
        if(!holder.method_10573(ID,10))throw new IllegalArgumentException("native serializer skipped receipt");
        var copy=root.method_10553();var retained=copy.method_10562("fabric:attachments");
        retained.method_10566(ID,holder.method_10580(ID));copy.method_10566("fabric:attachments",retained);
        if(!m.equals(extract(copy,type,reg)))throw new IllegalArgumentException("native serializer mismatch");
        return copy;
    }
    private static boolean safeDirectory(Path p)throws Exception{
        return p!=null&&p.isAbsolute()&&p.equals(p.normalize())&&p.getFileName().toString().equals("playerdata")&&p.toRealPath().equals(p)&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS);
    }
    private static byte[] boundedRead(FileChannel ch,long size)throws Exception{
        if(size<1||size>LIMIT||ch.size()!=size)return null;var buf=ByteBuffer.allocate((int)size);
        while(buf.hasRemaining())if(ch.read(buf)<0)return null;
        return ch.size()==size?buf.array():null;
    }
    static IceglassNativeMutation.DurableProof readback(Path directory,IceglassNativeMutation.Plan plan,
            AttachmentType<Mark> type,class_7225.class_7874 reg)throws Exception{
        if(!safeDirectory(directory)||!descriptor(type)||!IceglassNativeMutation.valid(plan))return null;
        Path file=directory.resolve(plan.beforeSeat().owner()+".dat");
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)
                ||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
        var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(before.fileKey()==null||before.size()<1||before.size()>LIMIT)return null;
        byte[] bytes;
        try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
            ch.force(true);bytes=boundedRead(ch,before.size());if(bytes==null)return null;
        }
        try(var dir=FileChannel.open(directory,StandardOpenOption.READ)){dir.force(true);}
        var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||
                !before.lastModifiedTime().equals(after.lastModifiedTime())||!java.util.Arrays.equals(bytes,Files.readAllBytes(file)))return null;
        var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(LIMIT));
        if(!root.method_10573("DataVersion",3)||root.method_10550("DataVersion")!=3955)return null;
        var received=extract(root,type,reg);
        if(!mark(plan).equals(received))return null;
        var record=IceglassNativeRead.readSavedWithReceipt(root,raw(received),reg);
        var proof=new IceglassNativeMutation.DurableProof(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)),record);
        return IceglassNativeMutation.matches(plan,proof)?proof:null;
    }
    SaveTicket beginNativeSave(class_3218 world,class_3222 player,IceglassNativeMutation.Plan plan){
        if(host==null||world==null||player==null||!IceglassNativeMutation.valid(plan))return null;
        try{
            var server=world.method_8503();
            if(!server.method_18854()||!player.method_5667().equals(plan.beforeSeat().owner())||player.method_37908()!=world
                    ||server.method_3760().method_14602(player.method_5667())!=player||!host.authorizedFrozen(world,player,plan)
                    ||!(player instanceof AttachmentTarget target))return null;
            var inv=player.method_31548();
            if(inv.field_7545!=plan.selected()||!plan.after().equals(IceglassNativeRead.read(i->inv.method_5438(i),plan.selected(),world.method_30349())))return null;
            var next=mark(plan);var prior=target.getAttached(type);
            if(prior!=null&&(!valid(prior)||!prior.owner().equals(next.owner())||!prior.world().equals(next.world())||!prior.geometry().equals(next.geometry())
                    ||prior.revision()>=next.revision()||prior.nonce().equals(next.nonce())))return null;
            Path directory=host.playerDataDirectory(world);
            if(directory==null||!directory.isAbsolute()||!directory.equals(directory.normalize())||directory.getFileName()==null
                    ||!directory.getFileName().toString().equals("playerdata")||!host.authorizedFrozen(world,player,plan))return null;
            target.setAttached(type,next);
            if(!next.equals(target.getAttached(type)))return null;
            save.invoke(server.method_3760(),player); // vanilla save is void, no success inference
            if(!host.authorizedFrozen(world,player,plan))return null;
            // Native vanilla save itself is synchronous. No extra file fsync,
            // decompression or double read occurs on this server thread.
            return new SaveTicket(plan,directory,world.method_30349(),Thread.currentThread());
        }catch(Exception|LinkageError uncertain){return null;}
    }
    IceglassNativeMutation.DurableProof verifyOffThread(SaveTicket ticket){
        if(host==null||ticket==null||Thread.currentThread()==ticket.serverThread()||!host.frozenTicket(ticket))return null;
        try{
            var proof=readback(ticket.directory(),ticket.plan(),type,ticket.registry());
            return host.frozenTicket(ticket)?proof:null;
        }catch(Exception|LinkageError refused){return null;}
    }
}
