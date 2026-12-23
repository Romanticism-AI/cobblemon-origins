package origins.equipment;

import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.util.*;
import java.util.concurrent.*;

/** Private worker mailbox for actual native profile observation and signed
 * complete title-control frame. Only worker does filesystem operations. */
final class CorrectedGearReadSpool implements AutoCloseable{
 private final Thread game;private final Path profiles,controls;private final CorrectedGearReadControl reader;
 private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(64),r->{var t=new Thread(r,"origins-gear-read-control-worker");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private final Set<UUID> pending=ConcurrentHashMap.newKeySet();private volatile boolean closed;
 CorrectedGearReadSpool(Thread nativeThread,Path profiles,Path controls,Path actualWorld,CorrectedGearReadControl reader)throws Exception{
  if(nativeThread==null||Thread.currentThread()==nativeThread||reader==null||!valid(profiles)||!valid(controls)||actualWorld==null||!actualWorld.isAbsolute()||!actualWorld.equals(actualWorld.toRealPath())||profiles.equals(controls)||profiles.startsWith(controls)||controls.startsWith(profiles)||profiles.startsWith(actualWorld)||controls.startsWith(actualWorld)||actualWorld.startsWith(profiles)||actualWorld.startsWith(controls))throw new IllegalArgumentException("exact private gear read worker directories");game=nativeThread;this.profiles=profiles;this.controls=controls;this.reader=reader;
 }
 private static boolean valid(Path p)throws Exception{return p!=null&&p.isAbsolute()&&p.equals(p.toRealPath())&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)&&Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}
 boolean offer(UUID owner,CorrectedEquipmentNativeRead.ProfileWire profile,long tick){if(closed||Thread.currentThread()!=game||!CorrectedGearReadControl.uuid(owner)||profile==null||tick<0||!pending.add(owner))return false;try{io.execute(()->{try{if(!closed){publish(owner,profile);refresh(owner,tick);}}catch(Exception|LinkageError denied){/* prior frame naturally expires, do not invent read authority */}finally{pending.remove(owner);}});return true;}catch(RejectedExecutionException overflow){pending.remove(owner);return false;}}
 private void publish(UUID owner,CorrectedEquipmentNativeRead.ProfileWire frame)throws Exception{
  if(Thread.currentThread()==game||!valid(profiles))throw new IllegalStateException("gear profile worker only");byte[] raw=frame.raw(),tag=frame.tag();if(raw.length<1||raw.length>4096||tag.length!=32)throw new IllegalArgumentException("profile envelope");Path target=profiles.resolve(owner+".wire"),tmp=Files.createTempFile(profiles,"gear-observation-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
  try{if(Files.exists(target,LinkOption.NOFOLLOW_LINKS)&&(!Files.isRegularFile(target,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(target,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"))||!Integer.valueOf(1).equals(Files.getAttribute(target,"unix:nlink",LinkOption.NOFOLLOW_LINKS))))throw new IllegalStateException("unsafe profile destination");try(var ch=FileChannel.open(tmp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var b=ByteBuffer.allocate(32+raw.length);b.put(tag).put(raw).flip();while(b.hasRemaining())ch.write(b);ch.force(true);}if(!valid(profiles))throw new IllegalStateException("changed profile directory");Files.move(tmp,target,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var parent=FileChannel.open(profiles,StandardOpenOption.READ)){parent.force(true);}}finally{Files.deleteIfExists(tmp);}
 }
 private boolean refresh(UUID owner,long tick)throws Exception{
  if(Thread.currentThread()==game||!valid(controls))return false;Path p=controls.resolve(owner+".wire");if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS))return false;var dir=Files.readAttributes(controls,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);var before=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<33||before.size()>2_000_032||!before.owner().equals(dir.owner())||!before.permissions().equals(PosixFilePermissions.fromString("rw-------"))||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;byte[] x;try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){x=in.readNBytes((int)before.size()+1);}var after=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);var d2=Files.readAttributes(controls,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(x.length!=before.size()||!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!dir.fileKey().equals(d2.fileKey())||!valid(controls))return false;return reader.install(Arrays.copyOfRange(x,32,x.length),Arrays.copyOf(x,32),tick,owner);
 }
 @Override public void close(){closed=true;io.shutdown();}
}
