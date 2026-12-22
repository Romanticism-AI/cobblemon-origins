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


/** OFF stage33 class world-save clock cooldown custody. One class cooldown per owner/skill, not Bond specimen or connection. */
final class Stage33ClassCooldownLedger {
    private static final String MAGIC="ORIGINS_STAGE33_CLASS_COMBAT_COOLDOWN_V1";
    enum Lane{AID(140),INCISION(100),AIM(160),BURST(180),FRONT_GUARD(160),SIDESTEP(100),CLEANSE(160),RECOVERY(16),GUARDIAN_BRACE(160),GUARDIAN_LINK(240),GUARDIAN_LINE(280),GUARDIAN_SHELTER(480),GUARDIAN_CHALLENGE(220),GUARDIAN_RECOVERY(20);final int cd;Lane(int n){cd=n;}}
    record Reservation(UUID owner,UUID classOwner,Lane lane,long accepted,long until){
        boolean valid(){return owner!=null&&classOwner!=null&&!owner.equals(new UUID(0,0))&&owner.equals(classOwner)
            &&lane!=null&&accepted>=0&&accepted<=Long.MAX_VALUE-lane.cd&&(lane==Lane.RECOVERY?until>=accepted+4&&until<=accepted+16:lane==Lane.GUARDIAN_RECOVERY?until>=accepted+16&&until<=accepted+20:until==accepted+lane.cd);}
    }
    private record Key(UUID owner,Lane lane){}
    private record State(long highWater,Map<Key,Reservation> rows){}
    private final Path file,lock;private final UUID world;
    private Stage33ClassCooldownLedger(Path file,UUID world){this.file=file.toAbsolutePath().normalize();lock=this.file.resolveSibling(this.file.getFileName()+".lock");this.world=world;}
    static Stage33ClassCooldownLedger open(Path file,UUID world,boolean initialize)throws IOException{
        if(file==null||world==null||world.equals(new UUID(0,0)))throw new IOException("missing exact stage33 class world save identity");
        var x=new Stage33ClassCooldownLedger(file,world);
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
        try(var channel=FileChannel.open(lock,StandardOpenOption.WRITE,java.nio.file.LinkOption.NOFOLLOW_LINKS);
            var guard=channel.tryLock()){
            if(guard==null||!guard.isValid())throw new IOException("stage33 class concurrent ledger custody refused");
            return op.run();
        }catch(java.nio.channels.OverlappingFileLockException conflict){throw new IOException("stage33 class concurrent same-process custody refused",conflict);}
    }
    private State read()throws IOException{
        if(!Files.isRegularFile(file)||Files.isSymbolicLink(file)||Files.size(file)>16_000_000)throw new IOException("missing or invalid stage33 class cooldown ledger");
        var lines=Files.readAllLines(file,StandardCharsets.UTF_8);
        if(lines.size()<3||!MAGIC.equals(lines.get(0))||!world.toString().equals(lines.get(1)))throw new IOException("stage33 class ledger world/schema mismatch");
        try{
            long high=Long.parseLong(lines.get(2));if(high<-1)throw new IllegalArgumentException();
            var rows=new HashMap<Key,Reservation>();
            for(int i=3;i<lines.size();i++){
                var v=lines.get(i).split(",",-1);if(v.length!=5)throw new IllegalArgumentException();
                var r=new Reservation(UUID.fromString(v[0]),UUID.fromString(v[1]),Lane.valueOf(v[2]),Long.parseLong(v[3]),Long.parseLong(v[4]));
                if(!r.valid()||r.accepted>high||rows.put(new Key(r.owner,r.lane),r)!=null)throw new IllegalArgumentException();
            }
            if(high==-1&&!rows.isEmpty())throw new IllegalArgumentException();
            return new State(high,Map.copyOf(rows));
        }catch(IllegalArgumentException corrupt){throw new IOException("corrupt stage33 class cooldown ledger",corrupt);}
    }
    private void write(State state)throws IOException{
        var value=new StringBuilder().append(MAGIC).append('\n').append(world).append('\n').append(state.highWater).append('\n');
        state.rows.values().stream().sorted(java.util.Comparator.comparing((Reservation x)->x.owner.toString()).thenComparing(x->x.lane.name())).forEach(r->value.append(r.owner).append(',').append(r.classOwner).append(',').append(r.lane.name())
            .append(',').append(r.accepted).append(',').append(r.until).append('\n'));
        var temp=Files.createTempFile(file.getParent(),".southern-direct-cooldown-",".tmp");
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
    Reservation reserve(UUID owner,Lane lane,long savedTick)throws IOException{
        return lane==null||lane==Lane.RECOVERY||lane==Lane.GUARDIAN_RECOVERY?null:reserveSpan(owner,lane,lane.cd,savedTick);}
    Reservation reserveRecovery(UUID owner,int duration,long savedTick)throws IOException{
        return duration<4||duration>16?null:reserveSpan(owner,Lane.RECOVERY,duration,savedTick);}
    Reservation reserveGuardianRecovery(UUID owner,int duration,long savedTick)throws IOException{return duration<19||duration>20?null:reserveSpan(owner,Lane.GUARDIAN_RECOVERY,duration,savedTick);}
    /** Exact compare-and-swap after the real native guard/focus application. Cannot shorten twice. */
    Reservation settleGuardianRecovery(Reservation exact,int reduction,long savedTick)throws IOException{
        if(exact==null||exact.lane()!=Lane.GUARDIAN_RECOVERY||!exact.valid()||exact.accepted()!=savedTick||exact.until()-savedTick<19||reduction<2||reduction>3)return null;
        return withLock(()->{var state=read();var key=new Key(exact.owner(),exact.lane());if(state.highWater()!=savedTick||!exact.equals(state.rows().get(key)))return null;
            var revised=new Reservation(exact.owner(),exact.classOwner(),exact.lane(),savedTick,exact.until()-reduction);
            if(!revised.valid())return null;var rows=new HashMap<>(state.rows());rows.put(key,revised);write(new State(savedTick,Map.copyOf(rows)));
            var check=read();if(!revised.equals(check.rows().get(key))||check.highWater()!=savedTick)throw new IOException("ambiguous corrected Guardian recovery settlement");
            return revised;});
    }
    private Reservation reserveSpan(UUID owner,Lane lane,int duration,long savedTick)throws IOException{
        UUID classOwner=owner;
        return withLock(()->{
            var s=read();
            if(!ready(s,owner,lane,savedTick)||classOwner==null||!owner.equals(classOwner)||s.rows.size()>=100_000&&!s.rows.containsKey(new Key(owner,lane)))return null;
            var r=new Reservation(owner,classOwner,lane,savedTick,savedTick+duration);
            var rows=new HashMap<>(s.rows);rows.put(new Key(owner,lane),r);
            write(new State(savedTick,Map.copyOf(rows)));
            var persisted=read();
            if(!r.equals(persisted.rows.get(new Key(owner,lane)))||persisted.highWater!=savedTick)throw new IOException("ambiguous stage33 class cooldown write");
            return r;
        });
    }
    boolean retains(Reservation exact,long savedTick)throws IOException{
        if(exact==null||!exact.valid())return false;
        return withLock(()->{
            var s=read();return savedTick>=s.highWater&&savedTick>=exact.accepted&&savedTick<exact.until&&exact.equals(s.rows.get(new Key(exact.owner,exact.lane)));
        });
    }
}
