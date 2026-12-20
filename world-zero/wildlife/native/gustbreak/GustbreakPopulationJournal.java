package origins.gustbreak;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import java.util.zip.CRC32C;
import static java.nio.file.StandardOpenOption.*;

/** Owner-managed append journal; corruption, a torn suffix or I/O failure permanently fences this open handle. */
final class GustbreakPopulationJournal implements AutoCloseable {
    private static final long LIMIT=64L*1024*1024;
    private static final UUID ZERO=new UUID(0,0);
    private final FileChannel channel;
    private final FileLock lock;
    private final Thread owner=Thread.currentThread();
    private boolean failed,claimed;
    final UUID world;
    final State[] rows={new State(),new State()};
    final HashSet<UUID> entities=new HashSet<>(), pokemon=new HashSet<>();
    static final class State {
        long tick=-1,notBefore=-1;
        char phase='E';
        UUID entity,pokemon;
    }
    private GustbreakPopulationJournal(FileChannel channel,FileLock lock,UUID world) {
        this.channel=channel;this.lock=lock;this.world=world;
    }
    static GustbreakPopulationJournal open(Path path,UUID world,boolean initializeAbsent) throws IOException {
        if(path==null||world==null||ZERO.equals(world))throw new IOException("Exact durable world expected");
        path=path.toAbsolutePath();
        if(!initializeAbsent&&!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS))
            throw new IOException("Missing retained population journal");
        var f=initializeAbsent ? FileChannel.open(path,CREATE_NEW,READ,WRITE,LinkOption.NOFOLLOW_LINKS)
                                : FileChannel.open(path,READ,WRITE,LinkOption.NOFOLLOW_LINKS);
        try {
            var lk=f.tryLock();
            if(lk==null)throw new IOException("Population journal busy");
            var j=new GustbreakPopulationJournal(f,lk,world);
            String header="GUSTPOP1 "+world+" "+GustbreakPopulation.REGION;
            if(initializeAbsent){
                j.append(header);
                try(var dir=FileChannel.open(path.getParent(),READ)){dir.force(true);}
            } else {
                if(f.size()<1||f.size()>LIMIT)throw new IOException("Invalid population journal length");
                var buf=ByteBuffer.allocate(Math.toIntExact(f.size()));
                while(buf.hasRemaining())if(f.read(buf)<0)throw new IOException("Population journal truncated");
                var lines=new String(buf.array(),StandardCharsets.US_ASCII).split("\n",-1);
                if(lines.length<2||!lines[lines.length-1].isEmpty()||!checksum(lines[0]).equals(header))
                    throw new IOException("Wrong population world, format or incomplete suffix");
                for(int n=1;n<lines.length-1;n++){
                    String[] fields=checksum(lines[n]).split(" ",-1);
                    if(fields.length!=5||fields[0].length()!=1)throw new IOException("Invalid population row");
                    var site=GustbreakPopulation.Habitat.valueOf(fields[1]);
                    long tick=Long.parseLong(fields[2]);
                    UUID entity=UUID.fromString(fields[3]), specimen=UUID.fromString(fields[4]);
                    if(!fields[2].equals(Long.toString(tick))||!fields[3].equals(entity.toString())
                            ||!fields[4].equals(specimen.toString()))
                        throw new IOException("Noncanonical population row");
                    j.transition(fields[0].charAt(0),site,tick,entity,specimen,true);
                }
            }
            return j;
        } catch(IOException|RuntimeException e){
            try{f.close();}catch(IOException suppressed){e.addSuppressed(suppressed);}
            throw new IOException("Population journal unavailable",e);
        }
    }
    private static String crc(String body){
        var crc=new CRC32C();crc.update(body.getBytes(StandardCharsets.US_ASCII));
        return Long.toHexString(crc.getValue());
    }
    private static String checksum(String line) throws IOException {
        int split=line.lastIndexOf(' ');
        if(split<1)throw new IOException("Missing population checksum");
        String body=line.substring(0,split);
        if(!crc(body).equals(line.substring(split+1)))throw new IOException("Population checksum mismatch");
        return body;
    }
    private void append(String body) throws IOException {
        byte[] bytes=(body+" "+crc(body)+"\n").getBytes(StandardCharsets.US_ASCII);
        long size=channel.size();
        if(size>LIMIT-bytes.length)throw new IOException("Population journal capacity reached");
        channel.position(size);
        var buf=ByteBuffer.wrap(bytes);
        while(buf.hasRemaining())if(channel.write(buf)<=0)throw new IOException("Population write made no progress");
        channel.force(true);
    }
    boolean available(){return Thread.currentThread()==owner&&!failed&&channel.isOpen()&&lock.isValid();}
    /** Existing v1 B row only, no actor/session, no authority, and no disk I/O. */
    record BoundIdentity(UUID world,GustbreakPopulation.Habitat habitat,long boundTick,UUID entity,UUID pokemon) {
        @Override public String toString(){return "[private Gustbreak bound population evidence]";}
    }
    BoundIdentity boundIdentity(GustbreakPopulation.Habitat habitat){
        if(habitat==null||!available())return null;
        var row=rows[habitat.ordinal()];
        if(row.phase!='B'||row.entity==null||row.pokemon==null||row.tick<0
            ||!entities.contains(row.entity)||!pokemon.contains(row.pokemon))return null;
        return new BoundIdentity(world,habitat,row.tick,row.entity,row.pokemon);
    }
    /** v1 P intentionally has no native IDs. Absence of a witness cannot be repaired by lookup. */
    record PendingIdentity(UUID world,GustbreakPopulation.Habitat habitat,long savedTick) {
        @Override public String toString(){return "[private Gustbreak pending quarantine]";}
    }
    PendingIdentity pendingIdentity(GustbreakPopulation.Habitat habitat){
        if(habitat==null||!available())return null;
        var row=rows[habitat.ordinal()];
        return row.phase=='P'&&row.tick>=0&&row.entity==null&&row.pokemon==null
            ?new PendingIdentity(world,habitat,row.tick):null;
    }
    boolean claim(){
        if(!available()||claimed)return false;
        claimed=true;return true;
    }
    private void transition(char op,GustbreakPopulation.Habitat h,long tick,UUID e,UUID p,boolean replay) throws IOException {
        State s=rows[h.ordinal()];
        if(tick<0||tick<s.tick||tick>Long.MAX_VALUE-h.cooldown)throw new IOException("Population clock invalid");
        switch(op){
            case 'P' -> {
                if(s.phase!='E'||tick<s.notBefore||!ZERO.equals(e)||!ZERO.equals(p))
                    throw new IOException("Population already reserved");
            }
            case 'B' -> {
                if(s.phase!='P'||tick!=s.tick||ZERO.equals(e)||ZERO.equals(p)
                        ||entities.contains(e)||pokemon.contains(p))throw new IOException("Population identity replay");
            }
            case 'E' -> {
                if(s.phase!='B'||!e.equals(s.entity)||!p.equals(s.pokemon))
                    throw new IOException("Population end identity mismatch");
            }
            default -> throw new IOException("Unknown population phase");
        }
        if(!replay)append(op+" "+h+" "+tick+" "+e+" "+p);
        s.phase=op;s.tick=tick;
        if(op=='B'){
            s.entity=e;s.pokemon=p;
            entities.add(e);pokemon.add(p);
        } else if(op=='E'){
            s.notBefore=tick+h.cooldown;
            s.entity=null;s.pokemon=null;
        }
    }
    private boolean record(char op,GustbreakPopulation.Habitat h,long tick,UUID e,UUID p){
        if(!available())return false;
        try{transition(op,h,tick,e,p,false);return true;}
        catch(IOException|RuntimeException denied){failed=true;return false;}
    }
    boolean pending(GustbreakPopulation.Habitat h,long tick){return record('P',h,tick,ZERO,ZERO);}
    boolean bound(GustbreakPopulation.Habitat h,long tick,UUID e,UUID p){return record('B',h,tick,e,p);}
    boolean ended(GustbreakPopulation.Habitat h,long tick,UUID e,UUID p){return record('E',h,tick,e,p);}
    @Override public void close() throws IOException {channel.close();}
}
