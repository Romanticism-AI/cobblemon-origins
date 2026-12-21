package origins.partybond.root;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
/** OFF atomic saved-world alternation and cooldown per owner, never reset by specimen/login. */
final class OddishPowderModeLedger{
    static final int CD=160;private static final String MAGIC="ORIGINS_F049_POWDER_MODE_V1";
    record Reservation(UUID owner,UUID root,long accepted,long until,boolean violet){boolean valid(){return owner!=null&&root!=null&&!owner.equals(new UUID(0,0))&&!root.equals(new UUID(0,0))
        &&accepted>=0&&accepted<=Long.MAX_VALUE-CD&&until==accepted+CD;}}
    private record State(long high,Map<UUID,Reservation> rows){}
    private final Path file,lock;private final UUID world;
    private OddishPowderModeLedger(Path path,UUID w){file=path.toAbsolutePath().normalize();lock=file.resolveSibling(file.getFileName()+".lock");world=w;}
    static OddishPowderModeLedger open(Path file,UUID world,boolean init)throws IOException{
        if(file==null||world==null||world.equals(new UUID(0,0)))throw new IOException("missing F049 mode custody");var x=new OddishPowderModeLedger(file,world);
        if(!Files.isDirectory(x.file.getParent())||Files.isSymbolicLink(x.file)||Files.isSymbolicLink(x.lock))throw new IOException("invalid F049 mode storage");
        if(init)Files.createFile(x.lock);x.guard(()->{if(init){if(Files.exists(x.file))throw new IOException("F049 no reset");x.write(new State(-1,Map.of()));}else x.read();return null;});return x;}
    @FunctionalInterface private interface Job<T>{T run()throws IOException;}
    private <T>T guard(Job<T> j)throws IOException{try(var c=FileChannel.open(lock,StandardOpenOption.CREATE,StandardOpenOption.WRITE);var g=c.tryLock()){
        if(g==null||!g.isValid())throw new IOException("F049 concurrent mode custody");return j.run();}catch(java.nio.channels.OverlappingFileLockException ex){throw new IOException("F049 concurrent mode custody",ex);}}
    private State read()throws IOException{
        if(!Files.isRegularFile(file)||Files.isSymbolicLink(file)||Files.size(file)>16_000_000)throw new IOException("missing F049 mode");var x=Files.readAllLines(file,StandardCharsets.UTF_8);
        if(x.size()<3||!MAGIC.equals(x.get(0))||!world.toString().equals(x.get(1)))throw new IOException("F049 wrong saved world/schema");
        try{long high=Long.parseLong(x.get(2));if(high< -1)throw new IllegalArgumentException();var rows=new HashMap<UUID,Reservation>();
            for(int i=3;i<x.size();i++){var a=x.get(i).split(",",-1);if(a.length!=5||!(a[4].equals("VIOLET")||a[4].equals("GREEN")))throw new IllegalArgumentException();
                var r=new Reservation(UUID.fromString(a[0]),UUID.fromString(a[1]),Long.parseLong(a[2]),Long.parseLong(a[3]),a[4].equals("VIOLET"));
                if(!r.valid()||r.accepted>high||rows.put(r.owner,r)!=null)throw new IllegalArgumentException();}
            if(high==-1&&!rows.isEmpty())throw new IllegalArgumentException();return new State(high,Map.copyOf(rows));}
        catch(IllegalArgumentException ex){throw new IOException("invalid F049 mode",ex);}}
    private void write(State s)throws IOException{
        var b=new StringBuilder().append(MAGIC).append('\n').append(world).append('\n').append(s.high).append('\n');
        s.rows.values().stream().sorted(Comparator.comparing(x->x.owner.toString())).forEach(x->b.append(x.owner).append(',').append(x.root).append(',').append(x.accepted).append(',').append(x.until).append(',').append(x.violet?"VIOLET":"GREEN").append('\n'));
        var tmp=Files.createTempFile(file.getParent(),".oddish-powder-",".tmp");
        try{try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){var buf=ByteBuffer.wrap(b.toString().getBytes(StandardCharsets.UTF_8));while(buf.hasRemaining())c.write(buf);c.force(true);}
            Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var parent=FileChannel.open(file.getParent(),StandardOpenOption.READ)){parent.force(true);}}
        finally{Files.deleteIfExists(tmp);}}
    private static boolean ready(State s,UUID u,long t){if(u==null||u.equals(new UUID(0,0))||t<0||t<s.high||t>Long.MAX_VALUE-CD)return false;var r=s.rows.get(u);return r==null||t>=r.until;}
    boolean ready(UUID owner,long t)throws IOException{return guard(()->ready(read(),owner,t));}
    boolean nextViolet(UUID owner,long t)throws IOException{return guard(()->{var s=read();if(!ready(s,owner,t))throw new IOException("F049 mode not ready");var r=s.rows.get(owner);return r==null||!r.violet;});}
    Reservation reserve(UUID owner,UUID root,long t)throws IOException{return guard(()->{var s=read();if(!ready(s,owner,t)||root==null||root.equals(new UUID(0,0))||s.rows.size()>=100_000&&!s.rows.containsKey(owner))return null;
        var old=s.rows.get(owner);var r=new Reservation(owner,root,t,t+CD,old==null||!old.violet);var rows=new HashMap<>(s.rows);rows.put(owner,r);write(new State(t,Map.copyOf(rows)));return r;});}
    boolean retains(Reservation r,long t)throws IOException{return r!=null&&r.valid()&&t>=r.accepted&&t<r.until&&guard(()->{var s=read();return t>=s.high&&r.equals(s.rows.get(r.owner));});}
    boolean boundWorld(UUID x){return x!=null&&world.equals(x);}
}
