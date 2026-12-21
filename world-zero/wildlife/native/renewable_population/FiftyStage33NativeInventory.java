package origins.nativeproof;
import java.io.*;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.*;
import java.util.*;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;
/** Exact independent disk and real loaded registry proof. Never enable/reload. */
final class FiftyStage33NativeInventory {
 record Identity(Object key,long size,long modified){}
 static final long FRESH_NANOS=5_000_000_000L;
 static final class Witness{
   private final Path directory,root;private final Object dirKey,rootKey;private final String rootPathSha,rootDevice,rootInode;private final Map<String,Identity> identities;
   private volatile long checked;private volatile boolean invalid;private Object nativeResources;
   private Witness(Path d,Object k,Map<String,Identity> i,Path root,Object rootKey,String sha,String dev,String ino){
     directory=d;dirKey=k;identities=Map.copyOf(i);this.root=root;this.rootKey=rootKey;rootPathSha=sha;rootDevice=dev;rootInode=ino;checked=System.nanoTime();
   }
   /** Exact on-disk scan only on an explicit non-native worker. */
   void refreshOffThread()throws IOException,GeneralSecurityException{
      if(invalid)throw new IOException("invalidated stage33 witness");
      try{
        var next=scanOffThread(directory);
        if(!dirKey.equals(next.dirKey)||!identities.equals(next.identities)||!root.equals(next.root)||!rootKey.equals(next.rootKey)
          ||!rootPathSha.equals(next.rootPathSha)||!rootDevice.equals(next.rootDevice)||!rootInode.equals(next.rootInode))throw new IOException("exact stage disk identity changed");
        checked=System.nanoTime();
      }catch(IOException|GeneralSecurityException|RuntimeException e){invalid=true;throw e;}
   }
   boolean rootMatches(FiftyRegionalAdmission.StageReview r){return r!=null&&rootPathSha.equals(r.rootPathSha())&&rootDevice.equals(r.rootDevice())&&rootInode.equals(r.rootInode());}
   /** Native path has no filesystem or blocking worker calls. A reload changes
    * native ResourceManager object identity and permanently fences this witness. */
   synchronized boolean current(MinecraftServer server){
      if(invalid||!fresh(checked,System.nanoTime())||!server.method_18854()||!directory.equals(server.method_27050(class_5218.field_24186).toAbsolutePath().normalize())
        ||!root.equals(server.method_27050(class_5218.field_24188).toAbsolutePath().normalize()))return false;
      Object resources=server.method_34864();
      if(resources==null)return false;
      if(nativeResources==null)nativeResources=resources;
      else if(nativeResources!=resources){invalid=true;return false;}
      return true;
   }
 }
 static boolean fresh(long then,long now){return now-then>=0&&now-then<=FRESH_NANOS;}
 static final class Monitor implements AutoCloseable{
   private final Witness witness;private final java.util.concurrent.atomic.AtomicBoolean stop=new java.util.concurrent.atomic.AtomicBoolean();
   private final Thread worker;
   private Monitor(Witness w){witness=w;worker=new Thread(this::run,"origins-stage33-file-witness");worker.setDaemon(true);}
   private void run(){while(!stop.get())try{witness.refreshOffThread();Thread.sleep(1000);}catch(InterruptedException e){return;}catch(IOException|GeneralSecurityException|RuntimeException e){return;}}
   @Override public void close(){stop.set(true);worker.interrupt();}
 }
 static Monitor monitorOffThread(boolean explicit,Witness w){if(!explicit||w==null||w.invalid)return null;var m=new Monitor(w);m.worker.start();return m;}
 static String sha(byte[] b)throws GeneralSecurityException{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 private static String hash(Path p)throws IOException,GeneralSecurityException{
   var md=MessageDigest.getInstance("SHA-256");
   try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS);var stream=new DigestInputStream(in,md)){stream.transferTo(OutputStream.nullOutputStream());}
   return HexFormat.of().formatHex(md.digest());
 }
 private static Identity identity(Path p)throws IOException{
   var a=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!a.isRegularFile()||a.fileKey()==null||!p.equals(p.toRealPath())||((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)throw new IOException("noncanonical pack");
   return new Identity(a.fileKey(),a.size(),a.lastModifiedTime().toMillis());
 }
 private static Set<String> names(Path p)throws IOException{try(var l=Files.list(p)){return Set.copyOf(l.map(x->x.getFileName().toString()).toList());}}
 static Witness scanOffThread(Path d)throws IOException,GeneralSecurityException{
   if(d==null||!d.isAbsolute()||!d.equals(d.toRealPath())||!names(d).equals(FiftyStage33Roster.PACKS.keySet()))throw new IOException("wrong exact pack roster");
   var a=Files.readAttributes(d,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!a.isDirectory()||a.fileKey()==null)throw new IOException("noncanonical pack directory");
   var out=new TreeMap<String,Identity>();
   for(var e:FiftyStage33Roster.PACKS.entrySet()){Path p=d.resolve(e.getKey());var i=identity(p);if(!e.getValue().equals(hash(p))||!i.equals(identity(p)))throw new IOException("wrong exact pack");out.put(e.getKey(),i);}
   if(!a.fileKey().equals(Files.readAttributes(d,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())||!names(d).equals(out.keySet()))throw new IOException("pack directory changed");
   for(var e:out.entrySet())if(!e.getValue().equals(identity(d.resolve(e.getKey()))))throw new IOException("pack changed");
   Path root=d.getParent();if(root==null||!root.equals(root.toRealPath()))throw new IOException("canonical world root required");
   var rootAttrs=Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!rootAttrs.isDirectory()||rootAttrs.fileKey()==null)throw new IOException("wrong world root");
   return new Witness(d,a.fileKey(),out,root,rootAttrs.fileKey(),sha(root.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8)),String.valueOf(Files.getAttribute(root,"unix:dev",LinkOption.NOFOLLOW_LINKS)),String.valueOf(Files.getAttribute(root,"unix:ino",LinkOption.NOFOLLOW_LINKS)));
 }
 static boolean exactOrder(Collection<String> available,Collection<String> enabled,List<String> actual,List<String> approved){
   if(available==null||enabled==null||actual==null||approved==null||!actual.equals(approved)||!actual.contains("vanilla")||actual.size()!=new HashSet<>(actual).size()
      ||enabled.size()!=actual.size()||!new HashSet<>(enabled).equals(new HashSet<>(actual))||!new HashSet<>(available).containsAll(actual)
      ||actual.stream().anyMatch(x->x==null||!x.matches("[A-Za-z0-9_.:/-]{1,180}")))return false;
   return actual.stream().filter(x->x.startsWith("file/")).toList().equals(FiftyStage33Roster.FILES)
       &&available.stream().filter(x->x.startsWith("file/")).collect(java.util.stream.Collectors.toSet()).equals(Set.copyOf(FiftyStage33Roster.FILES));
 }
 static boolean loaded(MinecraftServer s,Witness files,List<String> approved){
   if(files==null||!files.current(s))return false;
   var m=s.method_3836();return m!=null&&exactOrder(m.method_29206(),m.method_29210(),m.method_14444().stream().map(x->x.method_14463()).toList(),approved);
 }
 private FiftyStage33NativeInventory(){}
}
