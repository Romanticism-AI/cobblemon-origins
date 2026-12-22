package origins.nativeproof;
import java.nio.file.*;
import java.io.IOException;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.concurrent.atomic.AtomicBoolean;

/** Explicit read-only off-native-thread immutable frame polling. No native
 * API, writes, invented keys, or automatic launch. */
public final class ModeV2ControlFramePump implements AutoCloseable{
 private final Path root;private final ModeV2ControlCache cache;private final AtomicBoolean closed=new AtomicBoolean(),failed=new AtomicBoolean();
 private final Thread thread;private long latest=0;
 private ModeV2ControlFramePump(Path root,ModeV2ControlCache cache){this.root=root;this.cache=cache;thread=new Thread(this::run,"origins-stage33-native-control-frame-reader");thread.setDaemon(true);}
 public static ModeV2ControlFramePump open(boolean requested,Path root,ModeV2ControlCache cache)throws IOException{
  if(!requested||root==null||cache==null||!safe(root))return null;
  var p=new ModeV2ControlFramePump(root,cache);p.thread.start();return p;
 }
 private static boolean safe(Path p)throws IOException{
  return p.isAbsolute()&&p.equals(p.toRealPath())&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)&&Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS).permissions().equals(PosixFilePermissions.fromString("rwx------"));
 }
 private void run(){
  try{
   while(!closed.get()){
    if(!safe(root))throw new IOException("control source changed");
    latest=Math.max(latest,cache.latestRevision());Path best=null;long revision=latest;int n=0;
    try(var items=Files.newDirectoryStream(root,"control-*.frame")){
     for(var p:items){if(++n>8192)throw new IOException("bounded immutable control frame directory exceeded");String name=p.getFileName().toString();if(!name.matches("control-[1-9][0-9]{0,18}\\.frame"))continue;
      long seq;try{seq=Long.parseLong(name.substring(8,name.length()-6));}catch(NumberFormatException denied){continue;}
      if(seq>revision){revision=seq;best=p;}
     }
    }
    if(best!=null&&ModeV2ControlFrameReader.load(root,best,cache))latest=revision;
    // Temporary hard-link publication or invalid future frame is held; no
    // stale rollback. Poll independently; native current epoch expires.
    Thread.sleep(25);
   }
  }catch(InterruptedException stopped){Thread.currentThread().interrupt();}
  catch(Exception|LinkageError denied){failed.set(true);}
 }
 public boolean failed(){return failed.get();}
 @Override public void close(){closed.set(true);thread.interrupt();}
}
