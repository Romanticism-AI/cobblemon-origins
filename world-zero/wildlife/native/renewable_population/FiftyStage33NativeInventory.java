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
 static final class Witness{
   private final Path directory;private final Object dirKey;private final Map<String,Identity> identities;
   private Witness(Path d,Object k,Map<String,Identity> i){directory=d;dirKey=k;identities=Map.copyOf(i);}
   boolean current(MinecraftServer server){
      try{if(!server.method_18854()||!directory.equals(server.method_27050(class_5218.field_24186).toAbsolutePath().normalize())
           ||!directory.equals(directory.toRealPath())||!dirKey.equals(Files.readAttributes(directory,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())
           ||!names(directory).equals(FiftyStage33Roster.PACKS.keySet()))return false;
       for(var e:identities.entrySet())if(!e.getValue().equals(identity(directory.resolve(e.getKey()))))return false;
       return true;
      }catch(IOException|RuntimeException|LinkageError e){return false;}
   }
 }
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
   return new Witness(d,a.fileKey(),out);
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
