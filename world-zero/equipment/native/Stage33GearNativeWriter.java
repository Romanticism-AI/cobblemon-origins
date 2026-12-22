package origins.equipment;

import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;

/** Real typed inventory + attachment + same player save transaction. Never registered by itself.
 * A shared host must freeze inventory/respawn/disconnect/transfer until durable readback is settled. */
final class Stage33GearNativeWriter {
    private static final String ACTIVE_RUNTIME=null;
    interface Host {
        boolean exactFrozenStarted(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m,String activeRuntime);
        boolean priorSettled(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark previous,Stage33GearOperationReceipt.Mark next);
        boolean freshVirtualInventory(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m);
        Stage33GearSlotProjection.Authority titles(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m);
        Path playerdata(class_3218 w);
        boolean stillFrozen(Ticket t);
        void quarantine(class_3218 w,class_3222 p,Stage33GearOperationReceipt.Mark m);
    }
    record Ticket(Stage33GearOperationReceipt.Mark mark,Stage33GearSlotProjection.Snapshot expected,Path directory,class_7225.class_7874 registry,Thread nativeThread,long committedTick){}
    static final class Proof {
        private final Stage33GearOperationReceipt.Mark mark;private final String fileSha;private final long committedTick;
        private Proof(Stage33GearOperationReceipt.Mark m,String f,long tick){mark=m;fileSha=f;committedTick=tick;}
        Stage33GearOperationReceipt.Mark mark(){return mark;}String fileSha(){return fileSha;}long committedTick(){return committedTick;}
    }
    private final Host host;private final AttachmentType<Map<String,class_1799>> gear;private final AttachmentType<Stage33GearOperationReceipt.Mark> operation;private final Method save;
    private Stage33GearNativeWriter(Host h,AttachmentType<Map<String,class_1799>> g,AttachmentType<Stage33GearOperationReceipt.Mark> o,Method s){host=h;gear=g;operation=o;save=s;}
    static boolean gearDescriptor(AttachmentType<Map<String,class_1799>> t){
        return t!=null&&Stage33GearSlotProjection.ATTACHMENT.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==Stage33GearSlotProjection.VIRTUAL_CODEC;
    }
    static boolean operationDescriptor(AttachmentType<Stage33GearOperationReceipt.Mark> t){
        return t!=null&&Stage33GearOperationReceipt.ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==Stage33GearOperationReceipt.CODEC;
    }
    static Stage33GearNativeWriter candidate(boolean enabled,Host h,AttachmentType<Map<String,class_1799>> g,AttachmentType<Stage33GearOperationReceipt.Mark> o)throws Exception{
        if(!enabled)return new Stage33GearNativeWriter(null,null,null,null);
        if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no reviewed active Stage33 gear host");
        if(h==null||!gearDescriptor(g)||!operationDescriptor(o))throw new IllegalArgumentException("exact persistent gear descriptors required");
        var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);
        if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI changed");
        return new Stage33GearNativeWriter(h,g,o,m);
    }
    private Stage33GearSlotProjection.Snapshot capture(class_3222 p,boolean absentAllowed){
        var a=(AttachmentTarget)p;var raw=a.getAttached(gear);if(raw==null&&!absentAllowed)return null;
        var virtual=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);
        try{
            if(raw!=null)for(var e:raw.entrySet())virtual.put(Stage33GearSlotProjection.Slot.valueOf(e.getKey()),e.getValue());
            var inv=p.method_31548();var items=new class_1799[41];for(int n=0;n<41;n++)items[n]=inv.method_5438(n);
            return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,items,virtual);
        }catch(RuntimeException|LinkageError invalid){return null;}
    }
    private static Map<String,class_1799> packed(Stage33GearSlotProjection.Snapshot s){
        var m=new TreeMap<String,class_1799>();s.virtual().forEach((k,v)->m.put(k.name(),v));return Collections.unmodifiableMap(m);
    }
    Ticket begin(class_3218 world,class_3222 p,Stage33GearOperationReceipt.Mark mark)throws Exception{
        if(host==null||world==null||p==null||!Stage33GearOperationReceipt.valid(mark)||!mark.scope().owner().equals(p.method_5667()))return null;
        var server=world.method_8503();
        if(!server.method_18854()||!server.method_3828()||!server.method_43500()||server.method_3724()||p.method_37908()!=world||
            server.method_3760().method_14602(p.method_5667())!=p||!p.method_5805()||p.method_45163()==null||
            !mark.scope().session().equals(p.method_45163().comp_1085())||world.method_8510()<mark.move().tick()||world.method_8510()-mark.move().tick()>40||
            !host.exactFrozenStarted(world,p,mark,ACTIVE_RUNTIME))return null;
        var actor=(AttachmentTarget)p;var previous=actor.getAttached(operation);
        if(!Stage33GearOperationReceipt.follows(previous,mark)||!host.priorSettled(world,p,previous,mark))return null;
        boolean fresh=previous==null&&actor.getAttached(gear)==null&&host.freshVirtualInventory(world,p,mark);
        var before=capture(p,fresh);
        if(before==null||previous==null&&!before.virtual().isEmpty())return null;
        var titles=host.titles(world,p,mark);
        var next=Stage33GearOperationReceipt.project(mark,before,titles,world.method_30349());
        Path dir=host.playerdata(world);
        if(next==null||dir==null||!host.exactFrozenStarted(world,p,mark,ACTIVE_RUNTIME))return null;
        var ticket=new Ticket(mark,next,dir,world.method_30349(),Thread.currentThread(),world.method_8510());
        if(!host.stillFrozen(ticket)||!Stage33GearSavedProjection.same(before,capture(p,fresh)))return null;
        try {
            var inv=p.method_31548();var slot=Stage33GearOperationReceipt.slot(mark);int bag=mark.move().bag();
            // Clear the source before filling the destination. The common owner fence prevents interleaved use.
            if(mark.move().equip()){
                inv.method_5447(bag,next.stack(bag));
                if(!slot.virtual())inv.method_5447(slot.physical(mark.move().selected()),next.slot(slot));
                actor.setAttached(gear,packed(next));
            }else{
                if(!slot.virtual())inv.method_5447(slot.physical(mark.move().selected()),next.slot(slot));
                actor.setAttached(gear,packed(next));inv.method_5447(bag,next.stack(bag));
            }
            inv.method_5431();
            if(!Stage33GearSavedProjection.same(next,capture(p,false))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain gear custody");
            actor.setAttached(operation,mark);
            if(!mark.equals(actor.getAttached(operation))||!host.stillFrozen(ticket))throw new IllegalStateException("uncertain gear receipt");
            save.invoke(server.method_3760(),p);return ticket;
        }catch(Exception|LinkageError fail){host.quarantine(world,p,mark);throw fail;}
    }
    Proof verify(Ticket t)throws Exception{
        if(host==null||t==null||Thread.currentThread()==t.nativeThread||!Stage33GearOperationReceipt.valid(t.mark)||t.committedTick<t.mark.move().tick()||t.committedTick-t.mark.move().tick()>40||!host.stillFrozen(t))return null;
        Path dir=t.directory;
        if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||
            !dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
        Path p=dir.resolve(t.mark.scope().owner()+".dat");
        if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.toRealPath().equals(p)||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
        var prior=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(prior.fileKey()==null||prior.size()<1||prior.size()>8*1024*1024)return null;
        byte[] raw;
        try(var file=FileChannel.open(p,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
            file.force(true);var data=ByteBuffer.allocate((int)prior.size());while(data.hasRemaining())if(file.read(data)<0)return null;
            if(file.size()!=prior.size())return null;raw=data.array();
        }
        try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}
        var after=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
        if(!prior.fileKey().equals(after.fileKey())||prior.size()!=after.size()||!prior.lastModifiedTime().equals(after.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(p))||!host.stillFrozen(t))return null;
        var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));
        return Stage33GearOperationReceipt.readback(t.mark,root,t.expected,t.registry)&&host.stillFrozen(t)?
            new Proof(t.mark,HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)),t.committedTick):null;
    }
}
