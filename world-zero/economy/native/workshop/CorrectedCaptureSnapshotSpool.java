package origins.workshop;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
/** Private latest-per-owner native stock observation, atomically published by
 * worker. No new signature authority or game-thread disk access. */
public final class CorrectedCaptureSnapshotSpool {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SNAPSHOT-FILE-V1";
 private final Path root;private final Thread game;private final Object rootKey;
 private record Frontier(long tick,int phase){}
 private final Map<UUID,Frontier> latest=new ConcurrentHashMap<>();
 public CorrectedCaptureSnapshotSpool(boolean explicit,Path root,Thread game)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath()))throw new IllegalArgumentException("explicit worker snapshot root");
  this.root=root;this.game=game;rootKey=Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey();if(!exact())throw new IllegalArgumentException("private worker snapshot root");
 }
 private boolean exact()throws Exception{return rootKey!=null&&root.equals(root.toRealPath())&&Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)&&rootKey.equals(Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())&&Files.getPosixFilePermissions(root,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}
 public synchronized boolean publish(UUID actor,long tick,CorrectedCaptureSnapshot.Wire proof)throws Exception{
  if(Thread.currentThread()==game||actor==null||tick<0||proof==null||!exact()||proof.raw().length>32768||proof.tag().length!=32)return false;
  var row=JsonParser.parseString(new String(proof.raw(),java.nio.charset.StandardCharsets.UTF_8)).getAsJsonArray();var b=row.get(1).getAsJsonObject();if(row.size()!=2||!CorrectedCaptureSnapshot.DOMAIN.equals(row.get(0).getAsString())||!actor.toString().equals(b.get("owner").getAsString())||tick!=b.get("tick").getAsLong())return false;
  int phase=switch(b.get("phase").getAsString()){case "UNLOCKED"->0;case "RESERVED"->1;case "STARTED"->2;case "CLAIMED"->3;default->-1;};var old=latest.get(actor);if(phase<0||old!=null&&(old.tick()>tick||old.tick()==tick&&old.phase()>phase))return false;
  var doc=new JsonArray();doc.add(DOMAIN);var wire=new JsonObject();wire.addProperty("raw",HexFormat.of().formatHex(proof.raw()));wire.addProperty("tag",HexFormat.of().formatHex(proof.tag()));doc.add(wire);byte[] bytes=FinalGatherXpWire.canonical(doc);
  Path dst=root.resolve(actor+".snapshot");if(Files.exists(dst,LinkOption.NOFOLLOW_LINKS)&&(!Files.isRegularFile(dst,LinkOption.NOFOLLOW_LINKS)||!dst.equals(dst.toRealPath())||!Integer.valueOf(1).equals(Files.getAttribute(dst,"unix:nlink",LinkOption.NOFOLLOW_LINKS))||!Files.getPosixFilePermissions(dst,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"))))return false;
  Path temp=Files.createTempFile(root,".capture-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
  try{try(var channel=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var data=ByteBuffer.wrap(bytes);while(data.hasRemaining())channel.write(data);channel.force(true);}if(!exact())return false;Files.move(temp,dst,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var parent=FileChannel.open(root,StandardOpenOption.READ)){parent.force(true);}if(!exact())return false;latest.put(actor,new Frontier(tick,phase));return true;}finally{Files.deleteIfExists(temp);}
 }
}
