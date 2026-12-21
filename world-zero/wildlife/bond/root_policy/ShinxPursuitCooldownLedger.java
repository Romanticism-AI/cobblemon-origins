package origins.partybond.root;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;


/** OFF F056 world-save clock cooldown custody. One cooldown per owner/root/lane, not per specimen, not per JVM instance. */
final class ShinxPursuitCooldownLedger {
    private static final String MAGIC="ORIGINS_F056_SHINX_PURSUIT_COOLDOWN_V1";
    enum Lane { RAKE(80), PURSUIT(300), SIGNAL(160), STATIC(160); final int cd; Lane(int cd){this.cd=cd;} }
    record Reservation(UUID owner,UUID specimen,Lane lane,long accepted,long until,UUID attempt){
        boolean valid(){return owner!=null&&specimen!=null&&!owner.equals(new UUID(0,0))&&!specimen.equals(new UUID(0,0))
            &&attempt!=null&&!attempt.equals(new UUID(0,0))&&lane!=null&&accepted>=0&&accepted<=Long.MAX_VALUE-lane.cd&&until==accepted+lane.cd;}
    }
    private record Key(UUID owner,Lane lane){}
    private record State(long highWater,Map<Key,Reservation> rows){}
    private final Path file,lock;private final UUID world;
    private ShinxPursuitCooldownLedger(Path file,UUID world){this.file=file.toAbsolutePath().normalize();lock=this.file.resolveSibling(this.file.getFileName()+".lock");this.world=world;}
    static ShinxPursuitCooldownLedger open(Path file,UUID world,boolean initialize)throws IOException{
        if(file==null||world==null||world.equals(new UUID(0,0)))throw new IOException("missing exact F056 world save identity");
        var x=new ShinxPursuitCooldownLedger(file,world);
        if(!Files.isDirectory(x.file.getParent())||Files.isSymbolicLink(x.file)||Files.isSymbolicLink(x.lock))throw new IOException("invalid cooldown storage");
        if(initialize)Files.createFile(x.lock); // atomic one-time custody sentinel; never recreate after file loss
        x.withLock(()->{
            if(initialize){
                if(Files.exists(x.file))throw new IOException("refuse cooldown ledger reinitialize");
                x.write(new State(-1,Map.of()));
            }else x.read();
            return null;
        });
        return x;
    }
    @FunctionalInterface private interface Task<T>{T run()throws IOException;}
    private <T>T withLock(Task<T> op)throws IOException{
        try(var channel=FileChannel.open(lock,StandardOpenOption.CREATE,StandardOpenOption.WRITE);
            var guard=channel.tryLock()){
            if(guard==null||!guard.isValid())throw new IOException("F056 concurrent ledger custody refused");
            return op.run();
        }catch(java.nio.channels.OverlappingFileLockException conflict){throw new IOException("F056 concurrent same-process custody refused",conflict);}
    }
    private State read()throws IOException{
        if(!Files.isRegularFile(file)||Files.isSymbolicLink(file)||Files.size(file)>16_000_000)throw new IOException("missing or invalid F056 cooldown ledger");
        var lines=Files.readAllLines(file,StandardCharsets.UTF_8);
        if(lines.size()<3||!MAGIC.equals(lines.get(0))||!world.toString().equals(lines.get(1)))throw new IOException("F056 ledger world/schema mismatch");
        try{
            long high=Long.parseLong(lines.get(2));if(high<-1)throw new IllegalArgumentException();
            var rows=new HashMap<Key,Reservation>();
            for(int i=3;i<lines.size();i++){
                var v=lines.get(i).split(",",-1);if(v.length!=6)throw new IllegalArgumentException();
                var r=new Reservation(UUID.fromString(v[0]),UUID.fromString(v[1]),Lane.valueOf(v[2]),Long.parseLong(v[3]),Long.parseLong(v[4]),UUID.fromString(v[5]));
                if(!r.valid()||r.accepted>high||rows.put(new Key(r.owner,r.lane),r)!=null)throw new IllegalArgumentException();
            }
            if(high==-1&&!rows.isEmpty())throw new IllegalArgumentException();
            return new State(high,Map.copyOf(rows));
        }catch(IllegalArgumentException corrupt){throw new IOException("corrupt F056 cooldown ledger",corrupt);}
    }
    private void write(State state)throws IOException{
        var value=new StringBuilder().append(MAGIC).append('\n').append(world).append('\n').append(state.highWater).append('\n');
        state.rows.values().stream().sorted(java.util.Comparator.comparing((Reservation x)->x.owner.toString()).thenComparing(x->x.lane.name())).forEach(r->value.append(r.owner).append(',').append(r.specimen).append(',').append(r.lane.name())
            .append(',').append(r.accepted).append(',').append(r.until).append(',').append(r.attempt).append('\n'));
        var temp=Files.createTempFile(file.getParent(),".shinx-pursuit-cooldown-",".tmp");
        try{
            try(var channel=FileChannel.open(temp,StandardOpenOption.WRITE)){
                var bytes=ByteBuffer.wrap(value.toString().getBytes(StandardCharsets.UTF_8));
                while(bytes.hasRemaining())channel.write(bytes);
                channel.force(true);
            }
            Files.move(temp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
            try(var parent=FileChannel.open(file.getParent(),StandardOpenOption.READ)){parent.force(true);}
        }finally{Files.deleteIfExists(temp);}
    }
    private static boolean ready(State s,UUID owner,Lane lane,long savedTick){
        if(owner==null||owner.equals(new UUID(0,0))||lane==null||savedTick<0||savedTick<s.highWater||savedTick>Long.MAX_VALUE-lane.cd)return false;
        var r=s.rows.get(new Key(owner,lane));return r==null||savedTick>=r.until;
    }
    boolean boundWorld(UUID id){return id!=null&&world.equals(id);}
    boolean ready(UUID owner,Lane lane,long savedTick)throws IOException{return withLock(()->ready(read(),owner,lane,savedTick));}
    Reservation reserve(UUID owner,UUID specimen,Lane lane,long savedTick)throws IOException{
        return withLock(()->{
            var s=read();
            if(!ready(s,owner,lane,savedTick)||specimen==null||specimen.equals(new UUID(0,0))||s.rows.size()>=100_000&&!s.rows.containsKey(new Key(owner,lane)))return null;
            var r=new Reservation(owner,specimen,lane,savedTick,savedTick+lane.cd,UUID.randomUUID());
            var rows=new HashMap<>(s.rows);rows.put(new Key(owner,lane),r);
            write(new State(savedTick,Map.copyOf(rows)));
            var persisted=read();
            if(!r.equals(persisted.rows.get(new Key(owner,lane)))||persisted.highWater!=savedTick)throw new IOException("ambiguous F056 cooldown write");
            return r;
        });
    }
    /** Only caller's exact known no-change native receipt may undo a reserved Static Coat window. */
    boolean releaseMiss(Reservation exact,long savedTick)throws IOException{
        if(exact==null||!exact.valid()||exact.lane!=Lane.STATIC||savedTick!=exact.accepted)return false;
        return withLock(()->{var state=read();var key=new Key(exact.owner,exact.lane);
            if(state.highWater!=savedTick||!exact.equals(state.rows.get(key)))return false;
            var rows=new HashMap<>(state.rows);rows.remove(key);write(new State(state.highWater,Map.copyOf(rows)));
            return !read().rows.containsKey(key)&&read().highWater==savedTick;});
    }
    boolean retains(Reservation exact,long savedTick)throws IOException{
        if(exact==null||!exact.valid())return false;
        return withLock(()->{
            var s=read();return savedTick>=s.highWater&&savedTick>=exact.accepted&&savedTick<exact.until&&exact.equals(s.rows.get(new Key(exact.owner,exact.lane)));
        });
    }
}
