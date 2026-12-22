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


/** OFF F072–F076 world-save clock cooldown custody. One cooldown per owner/root/lane, not per specimen, not per JVM instance. */
final class SouthernDirectCooldownLedger {
    private static final String MAGIC="ORIGINS_F072_F076_SOUTHERN_DIRECT_COOLDOWN_V1";
    enum Lane { CHOMP(80), SCENT(80), CAUTERIZE(200), PEBBLE(80), CALL(140), BOLT(80), GRAVEL(80), PATCH(100), POUCH(280), PACK_CUE(180), BRACE(160), MAUL(160), FISSURE(180), ROUGH_SKIN(180), KEEN_NOSE(140), TRAIL_SWEEP(160), KEEPER_VOLLEY(340), SALT_FLICK(80), KILN_SHOT(80), LEAF_DART(80), CINDER_SHOT(80), SUN_GRAIN(60), RINSE_STONE(120), SUNLIT_REMEDY(160), MAGMA_PIN(140), PRESSURE_CHECK(180), PRESSURE_RELEASE(380), MAGMA_HEAT(180), BRINE_DRAW(240), AROMATIC_GUARD(280), SUNLEAF_INFUSION(360), RUN_AWAY(140), HOOF_SPARK(180), TRAIL_GATE(260), SANDILE_BITE(80), ASSURANCE(220), DUNE_MARK(160), PECK(80), TORCHIC_HEAT(20), POUND(80), WATER_GUN(120), WATER_EDDY(160), EMBER_SALVO(180), HEARTH_KICK(320), BUBBLE_RING(220), EDDY_RUSH(340), SAND_SPIT(80), VULPIX_EMBER(80), LEECH_LIFE(100), POLLEN_PUFF(140), MUD_SLAP(80), DIGLETT_SCRATCH(100), MYCELIUM(180), PIT_MARKER(200), ARENA_TRAP(160), JAW_SIGNAL(180), SAND_TOMB(360), BRUSHFIRE(140), FOXFIRE(340), VULPIX_FLASH(200), BURROW_SLIP(160), SAND_FORCE(160), SPORE_PATCH(200), FUNGAL_BLOOM(400), DUSK_PEN(220), DUST_BANK(220), CROSSCUT(340), EDGE_LEAP(140), TRIAGE_WRAP(200), POCKET_RECOVERY(400), SCREE_BELLOW(220), CROSSING_BITE(320), STERILE_MYCELIUM(300), RIFT_SCRATCH(200), AFTERCUT(320), SPROUT_STEP(240), TRAVEL_CARE(240), STEAM_LEAK(220), DUNE_SIDESTEP(160), SLIPSTREAM_STEP(160), WHITE_SEAL(400), SAND_ATTACK(160), CONFUSE_RAY(240), GATHERING_VOICE(400), FLAME_WHEEL(160), BLAZE_RUN(340), FLAME_CHARGE(160), FLAME_FEINT(180), RETREAT_LINE(240), HEARTH_STANCE(240), WATCHFIRE_STEP(180), FENCE_FLARE(200), MOUNTAIN_BREAK(380), GRAIN_CIRCLE(240); final int cd; Lane(int cd){this.cd=cd;} }
    record Reservation(UUID owner,UUID specimen,Lane lane,long accepted,long until){
        boolean valid(){return owner!=null&&specimen!=null&&!owner.equals(new UUID(0,0))&&!specimen.equals(new UUID(0,0))
            &&lane!=null&&accepted>=0&&accepted<=Long.MAX_VALUE-lane.cd&&until==accepted+lane.cd;}
    }
    private record Key(UUID owner,Lane lane){}
    private record State(long highWater,Map<Key,Reservation> rows){}
    private final Path file,lock;private final UUID world;
    private SouthernDirectCooldownLedger(Path file,UUID world){this.file=file.toAbsolutePath().normalize();lock=this.file.resolveSibling(this.file.getFileName()+".lock");this.world=world;}
    static SouthernDirectCooldownLedger open(Path file,UUID world,boolean initialize)throws IOException{
        if(file==null||world==null||world.equals(new UUID(0,0)))throw new IOException("missing exact F072–F076 world save identity");
        var x=new SouthernDirectCooldownLedger(file,world);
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
            if(guard==null||!guard.isValid())throw new IOException("F072–F076 concurrent ledger custody refused");
            return op.run();
        }catch(java.nio.channels.OverlappingFileLockException conflict){throw new IOException("F072–F076 concurrent same-process custody refused",conflict);}
    }
    private State read()throws IOException{
        if(!Files.isRegularFile(file)||Files.isSymbolicLink(file)||Files.size(file)>16_000_000)throw new IOException("missing or invalid F072–F076 cooldown ledger");
        var lines=Files.readAllLines(file,StandardCharsets.UTF_8);
        if(lines.size()<3||!MAGIC.equals(lines.get(0))||!world.toString().equals(lines.get(1)))throw new IOException("F072–F076 ledger world/schema mismatch");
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
        }catch(IllegalArgumentException corrupt){throw new IOException("corrupt F072–F076 cooldown ledger",corrupt);}
    }
    private void write(State state)throws IOException{
        var value=new StringBuilder().append(MAGIC).append('\n').append(world).append('\n').append(state.highWater).append('\n');
        state.rows.values().stream().sorted(java.util.Comparator.comparing((Reservation x)->x.owner.toString()).thenComparing(x->x.lane.name())).forEach(r->value.append(r.owner).append(',').append(r.specimen).append(',').append(r.lane.name())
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
    Reservation reserve(UUID owner,UUID specimen,Lane lane,long savedTick)throws IOException{
        return withLock(()->{
            var s=read();
            if(!ready(s,owner,lane,savedTick)||specimen==null||specimen.equals(new UUID(0,0))||s.rows.size()>=100_000&&!s.rows.containsKey(new Key(owner,lane)))return null;
            var r=new Reservation(owner,specimen,lane,savedTick,savedTick+lane.cd);
            var rows=new HashMap<>(s.rows);rows.put(new Key(owner,lane),r);
            write(new State(savedTick,Map.copyOf(rows)));
            var persisted=read();
            if(!r.equals(persisted.rows.get(new Key(owner,lane)))||persisted.highWater!=savedTick)throw new IOException("ambiguous F072–F076 cooldown write");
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
