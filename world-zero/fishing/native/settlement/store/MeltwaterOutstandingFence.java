package origins.fishing;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.nio.file.attribute.PosixFileAttributes;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import static java.nio.file.StandardOpenOption.*;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;

/** Independent OFF journal. All writes and the exclusive lock belong to an off-thread supervisor.
 * A READY reservation is pessimistically outstanding before a native spawn: crashes never infer
 * that an old entity is gone. Native thread may only read the immutable published snapshot. */
final class MeltwaterOutstandingFence implements AutoCloseable {
 private static final long MAGIC=0x4f57464f30303031L;
 private static final int HEAD=72,BODY=64,HASH=32,RECORD=BODY+HASH,MAX=8192;
 enum Phase{IDLE,RESERVED,SPAWNED,RELEASED}
 record View(Phase phase,UUID opportunity,UUID entity,long at,long next){
  boolean permits(UUID id,long tick){return phase==Phase.RESERVED&&opportunity.equals(id)&&tick>=at&&tick<next;}
 }
 private final FileChannel ch;private final FileLock lock;private final Thread worker;private final Path path;private final Object fileKey,parentKey;private final UUID worldLineage;private final String geometry;private final AtomicReference<View> published=new AtomicReference<>();
 private byte[] chain;private int count;private boolean closed;private volatile UUID localReservation;private final Set<UUID> spent=new HashSet<>();
 private static final UUID ZERO=new UUID(0,0);
 private MeltwaterOutstandingFence(Path path,FileChannel ch,FileLock lock,UUID deployment,UUID worldLineage,String geometry)throws IOException{
  this.path=path;this.ch=ch;this.lock=lock;var f=attrs(path);var p=attrs(path.getParent());fileKey=f.fileKey();parentKey=p.fileKey();need(fileKey!=null&&parentKey!=null,"stable file identity required");stable();this.worldLineage=worldLineage;this.geometry=geometry;worker=Thread.currentThread();
  long size=ch.size();need(size>=HEAD&&(size-HEAD)%RECORD==0&&(size-HEAD)/RECORD<=MAX,"truncated or excessive fence");
  byte[] header=read(HEAD);ByteBuffer b=ByteBuffer.wrap(header);need(b.getLong()==MAGIC&&uuid(b).equals(deployment)&&uuid(b).equals(worldLineage),"fence deployment/world");byte[] map=new byte[32];b.get(map);need(MessageDigest.isEqual(map,HexFormat.of().parseHex(geometry)),"fence geometry");chain=hash(header,null);View v=new View(Phase.IDLE,ZERO,ZERO,0,0);
  for(long pos=HEAD;pos<size;pos+=RECORD){byte[] body=read(BODY),receipt=read(HASH);need(MessageDigest.isEqual(hash(body,chain),receipt),"fence hash chain");chain=receipt;v=replay(v,body);if(ByteBuffer.wrap(body).getInt()==1)spent.add(v.opportunity());count++;}
  stable();published.set(v);
 }
 static void provision(Path path,UUID deployment,UUID worldLineage,String geometry,boolean attested)throws IOException{
  need(attested&&valid(deployment)&&valid(worldLineage)&&geometry!=null&&geometry.matches("[0-9a-f]{64}"),"private deployment/world/geometry");Path p=path(path);
  try(var c=FileChannel.open(p,Set.of(CREATE_NEW,WRITE,NOFOLLOW_LINKS),PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));var d=FileChannel.open(p.getParent(),READ,NOFOLLOW_LINKS)){
   ByteBuffer b=ByteBuffer.allocate(HEAD).putLong(MAGIC);put(b,deployment);put(b,worldLineage);b.put(HexFormat.of().parseHex(geometry));b.flip();write(c,b);c.force(true);d.force(true);
  }
 }
 static MeltwaterOutstandingFence open(Path path,UUID deployment,UUID worldLineage,String geometry,boolean attested)throws IOException{
  need(attested&&valid(deployment)&&valid(worldLineage)&&geometry!=null&&geometry.matches("[0-9a-f]{64}"),"private deployment/world/geometry");Path p=path(path);need(Files.isRegularFile(p,NOFOLLOW_LINKS)&&Files.getPosixFilePermissions(p,NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------")),"private regular fence file");
  FileChannel c=FileChannel.open(p,READ,WRITE,NOFOLLOW_LINKS);FileLock l=null;
  try{l=c.tryLock();need(l!=null,"fence locked");return new MeltwaterOutstandingFence(p,c,l,deployment,worldLineage,geometry);}catch(IOException|RuntimeException e){if(l!=null)l.release();c.close();throw e;}
 }
 /** Reserve before native grant publication, even if subsequent player click never comes. */
 boolean reserve(UUID opportunity,long at)throws IOException{return commit(1,opportunity,ZERO,at);}
 /** Native actual entity identity, after verified insertion, submitted by trusted worker ingress. */
 boolean spawned(UUID opportunity,UUID entity,long at)throws IOException{return commit(2,opportunity,entity,at);}
 /** Only independently verified exact native terminal OR known-empty pre-spawn cancellation. */
 boolean terminal(UUID opportunity,UUID entity,long at,boolean independentlyVerified)throws IOException{return independentlyVerified&&commit(3,opportunity,entity,at);}
 View view(){return published.get();}
 boolean matchesScope(UUID lineage,String digest){return worldLineage.equals(lineage)&&geometry.equals(digest);}
 boolean currentReservation(UUID id){return id!=null&&id.equals(localReservation);}
 private boolean commit(int event,UUID id,UUID entity,long at)throws IOException{
  need(Thread.currentThread()==worker&&!closed,"off-thread fence owner only");if(!valid(id)||entity==null||at<0||at>Long.MAX_VALUE-F005ManagedHandoff.COOLDOWN||count>=MAX)return false;
  ByteBuffer b=ByteBuffer.allocate(BODY).putInt(event).putInt(0);put(b,id);put(b,entity);b.putLong(at).putLong(count).putLong(0);byte[] body=b.array();View next;
  try{next=replay(view(),body);}catch(IOException refusal){return false;}
  byte[] digest=hash(body,chain);
  try{stable();need(ch.size()==HEAD+(long)count*RECORD&&ch.position()==ch.size(),"fence changed while locked");write(ch,ByteBuffer.wrap(body));write(ch,ByteBuffer.wrap(digest));ch.force(true);stable();}catch(IOException uncertain){published.set(null);localReservation=null;closed=true;throw uncertain;}
  chain=digest;if(event==1){spent.add(id);localReservation=id;}else localReservation=null;count++;published.set(next);return true;
 }
 private View replay(View prior,byte[] body)throws IOException{
  ByteBuffer b=ByteBuffer.wrap(body);int event=b.getInt();need(b.getInt()==0,"fence reserved field");UUID id=uuid(b),entity=uuid(b);long at=b.getLong();need(b.getLong()==count&&b.getLong()==0&&valid(id)&&at>=prior.at()&&at<=Long.MAX_VALUE-F005ManagedHandoff.COOLDOWN,"fence order");
  if(event==1){need((prior.phase()==Phase.IDLE||prior.phase()==Phase.RELEASED)&&at>=prior.next()&&!spent.contains(id)&&entity.equals(ZERO),"outstanding or cooldown");return new View(Phase.RESERVED,id,ZERO,at,at+F005ManagedHandoff.COOLDOWN);}
  need(id.equals(prior.opportunity()),"foreign opportunity");
  if(event==2){need(prior.phase()==Phase.RESERVED&&valid(entity)&&!entity.equals(id)&&at<prior.next(),"foreign or expired insertion");return new View(Phase.SPAWNED,id,entity,at,prior.next());}
  if(event==3){need((prior.phase()==Phase.RESERVED||prior.phase()==Phase.SPAWNED)&&entity.equals(prior.entity()),"terminal identity");return new View(Phase.RELEASED,id,entity,at,prior.next());}
  throw new IOException("unknown fence event");
 }
 private static PosixFileAttributes attrs(Path p)throws IOException{return Files.readAttributes(p,PosixFileAttributes.class,NOFOLLOW_LINKS);}
 private void stable()throws IOException{var f=attrs(path);var p=attrs(path.getParent());need(f.isRegularFile()&&p.isDirectory()&&fileKey.equals(f.fileKey())&&parentKey.equals(p.fileKey())&&f.owner().equals(p.owner())&&f.permissions().equals(PosixFilePermissions.fromString("rw-------"))&&p.permissions().equals(PosixFilePermissions.fromString("rwx------")),"fence file/parent identity or ownership changed");}
 private static Path path(Path p)throws IOException{need(p!=null&&p.isAbsolute()&&p.equals(p.normalize())&&p.getParent()!=null&&p.getParent().equals(p.getParent().toRealPath())&&Files.getPosixFilePermissions(p.getParent(),NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------")),"private real directory");return p;}
 private byte[] read(int n)throws IOException{ByteBuffer b=ByteBuffer.allocate(n);while(b.hasRemaining())need(ch.read(b)>0,"truncated fence");return b.array();}
 private static void write(FileChannel ch,ByteBuffer b)throws IOException{while(b.hasRemaining())need(ch.write(b)>0,"fence write failed");}
 private static UUID uuid(ByteBuffer b){return new UUID(b.getLong(),b.getLong());}
 private static void put(ByteBuffer b,UUID id){b.putLong(id.getMostSignificantBits()).putLong(id.getLeastSignificantBits());}
 private static boolean valid(UUID u){return u!=null&&!ZERO.equals(u);}
 private static byte[] hash(byte[] b,byte[] prior){try{var md=MessageDigest.getInstance("SHA-256");if(prior!=null)md.update(prior);return md.digest(b);}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
 private static void need(boolean b,String msg)throws IOException{if(!b)throw new IOException(msg);}
 @Override public void close()throws IOException{need(Thread.currentThread()==worker,"off-thread fence owner only");published.set(null);localReservation=null;closed=true;try{lock.release();}finally{ch.close();}}
}
