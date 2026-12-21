package origins.partybond.root;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
/** OFF saved-world per owner + different ally Fleece credit cooldown, no charge inventory or native mutation. */
final class MareepFleeceHistory{
    private static final String MAGIC="ORIGINS_F048_DISTINCT_FLEECE_V1";static final int WINDOW=160;
    record Key(UUID owner,UUID recipient){boolean valid(){return owner!=null&&recipient!=null&&!owner.equals(recipient)&&!owner.equals(new UUID(0,0))&&!recipient.equals(new UUID(0,0));}}
    record Credit(Key key,long accepted,long until){boolean valid(){return key!=null&&key.valid()&&accepted>=0&&accepted<=Long.MAX_VALUE-WINDOW&&until==accepted+WINDOW;}}
    private record State(long high,Map<Key,Credit> rows){}
    private final Path file,lock;private final UUID world;
    private MareepFleeceHistory(Path f,UUID w){file=f.toAbsolutePath().normalize();lock=file.resolveSibling(file.getFileName()+".lock");world=w;}
    static MareepFleeceHistory open(Path file,UUID world,boolean init)throws IOException{
        if(file==null||world==null||world.equals(new UUID(0,0)))throw new IOException("missing F048 history custody");
        var x=new MareepFleeceHistory(file,world);
        if(!Files.isDirectory(x.file.getParent())||Files.isSymbolicLink(x.file)||Files.isSymbolicLink(x.lock))throw new IOException("invalid F048 storage");
        if(init)Files.createFile(x.lock);
        x.guard(()->{if(init){if(Files.exists(x.file))throw new IOException("refuse F048 history reinitialize");x.write(new State(-1,Map.of()));}else x.read();return null;});return x;}
    @FunctionalInterface interface Job<T>{T run()throws IOException;}
    private <T>T guard(Job<T> j)throws IOException{
        try(var c=FileChannel.open(lock,StandardOpenOption.CREATE,StandardOpenOption.WRITE);var g=c.tryLock()){if(g==null||!g.isValid())throw new IOException("F048 concurrent custody");return j.run();}
        catch(java.nio.channels.OverlappingFileLockException ex){throw new IOException("F048 concurrent custody",ex);}}
    private State read()throws IOException{
        if(!Files.isRegularFile(file)||Files.isSymbolicLink(file)||Files.size(file)>16_000_000)throw new IOException("missing F048 history");var lines=Files.readAllLines(file,StandardCharsets.UTF_8);
        if(lines.size()<3||!MAGIC.equals(lines.get(0))||!world.toString().equals(lines.get(1)))throw new IOException("F048 world/schema mismatch");
        try{long high=Long.parseLong(lines.get(2));if(high< -1)throw new IllegalArgumentException();var m=new HashMap<Key,Credit>();
            for(int i=3;i<lines.size();i++){var x=lines.get(i).split(",",-1);if(x.length!=4)throw new IllegalArgumentException();var k=new Key(UUID.fromString(x[0]),UUID.fromString(x[1]));
                var r=new Credit(k,Long.parseLong(x[2]),Long.parseLong(x[3]));if(!r.valid()||r.accepted>high||m.put(k,r)!=null)throw new IllegalArgumentException();}
            if(high==-1&&!m.isEmpty())throw new IllegalArgumentException();return new State(high,Map.copyOf(m));}
        catch(IllegalArgumentException ex){throw new IOException("invalid F048 history",ex);}}
    private void write(State s)throws IOException{
        var b=new StringBuilder().append(MAGIC).append('\n').append(world).append('\n').append(s.high).append('\n');
        s.rows.values().stream().sorted(Comparator.comparing((Credit x)->x.key.owner.toString()).thenComparing(x->x.key.recipient.toString())).forEach(x->b.append(x.key.owner).append(',').append(x.key.recipient).append(',').append(x.accepted).append(',').append(x.until).append('\n'));
        var tmp=Files.createTempFile(file.getParent(),".mareep-fleece-",".tmp");
        try{try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){var bytes=ByteBuffer.wrap(b.toString().getBytes(StandardCharsets.UTF_8));while(bytes.hasRemaining())c.write(bytes);c.force(true);}
            Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var parent=FileChannel.open(file.getParent(),StandardOpenOption.READ)){parent.force(true);}
        }finally{Files.deleteIfExists(tmp);}}
    private static boolean ready(State s,Key k,long t){if(k==null||!k.valid()||t<0||t<s.high||t>Long.MAX_VALUE-WINDOW)return false;var r=s.rows.get(k);return r==null||t>=r.until;}
    boolean ready(Key k,long t)throws IOException{return guard(()->ready(read(),k,t));}
    Credit reserve(Key k,long t)throws IOException{return guard(()->{var s=read();if(!ready(s,k,t)||s.rows.size()>=100_000&&!s.rows.containsKey(k))return null;
        var rows=new HashMap<>(s.rows);var r=new Credit(k,t,t+WINDOW);rows.put(k,r);write(new State(t,Map.copyOf(rows)));return r;});}
    boolean retains(Credit r,long t)throws IOException{return r!=null&&r.valid()&&t>=r.accepted&&t<r.until&&guard(()->{var s=read();return t>=s.high&&r.equals(s.rows.get(r.key));});}
    boolean boundWorld(UUID id){return id!=null&&world.equals(id);}
}
