package origins.partybond.root;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import javax.crypto.*;
/** Separate conservative OFF F001 preauthorization ledger. All disk access on
 * worker; native callback only consumes an already durable in-memory charge.
 * Lost in-flight process state remains unresolved, never auto-reissued. */
final class CorrectedSturdyChargeLedger implements AutoCloseable{
 private static final String SCHEMA="origins/sturdy-v2-off/1";
 private static final int LIMIT=32768, WINDOW=40;
 private enum State{ARMED,USED,UNUSED}
 private record Row(UUID id,UUID owner,UUID specimen,UUID encounter,long issued,long expires,State state,long observed,long ready,UUID action){
  boolean valid(){return real(id)&&real(owner)&&real(specimen)&&real(encounter)&&Set.of(id,owner,specimen,encounter).size()==4&&issued>=0&&expires>issued&&expires-issued<=WINDOW&&expires<=Long.MAX_VALUE-NativeSturdyFinalLossPolicy.CANDIDATE_COOLDOWN&&switch(state){case ARMED->observed==-1&&ready==-1&&action==null;case USED->observed>=issued&&observed<expires&&ready==observed+NativeSturdyFinalLossPolicy.CANDIDATE_COOLDOWN&&real(action);case UNUSED->observed>=expires&&ready==-1&&action==null;};}
 }
 static final class Grant{
  private final CorrectedSturdyChargeLedger ledger;private final Row row;private NativeCorrectedSturdy.Original admitted;private boolean settled,expired;
  private Grant(CorrectedSturdyChargeLedger l,Row r){ledger=l;row=r;}
  UUID id(){return row.id;}UUID owner(){return row.owner;}UUID specimen(){return row.specimen;}UUID encounter(){return row.encounter;}long expires(){return row.expires;}
  synchronized boolean claim(NativeCorrectedSturdy.Original a,long now){
   if(Thread.currentThread()!=ledger.game||settled||expired||admitted!=null||a==null||now<row.issued||now>=row.expires||a.savedTick()!=now||!row.owner.equals(a.account())||!row.specimen.equals(a.specimen())||!row.encounter.equals(a.encounterId())||!a.current(a.tick(),now))return false;admitted=a;return true;
  }
  synchronized boolean retained(NativeCorrectedSturdy.Original a,long now){return Thread.currentThread()==ledger.game&&!settled&&!expired&&a!=null&&a==admitted&&now==a.savedTick()&&now>=row.issued&&now<row.expires&&a.current(a.tick(),now);}
  synchronized Receipt settled(NativeCorrectedSturdy.Original a,float result,float abs,long now){if(!retained(a,now)||result!=2f||!Float.isFinite(abs)||abs<0||a.actor().method_6032()!=result||a.actor().method_6067()!=abs)return null;settled=true;return new Receipt(this,a.action(),now,false);}
  /** Original exact grant instance only, same game thread, no claimed action.
   * Cannot manufacture this receipt after lost-process restart. */
  synchronized Receipt expiredUnused(long now){if(Thread.currentThread()!=ledger.game||settled||expired||admitted!=null||now<row.expires)return null;expired=true;return new Receipt(this,null,now,true);}
 }
 static final class Receipt{
  private final Grant grant;private final UUID action;private final long observed;private final boolean unused;
  private Receipt(Grant g,UUID action,long observed,boolean unused){grant=g;this.action=action;this.observed=observed;this.unused=unused;}
 }
 private final Path file,lock;private final UUID world,deployment;private final SecretKey key;private final Thread worker=Thread.currentThread(),game;
 private final Map<UUID,Row> rows=new HashMap<>();private final Map<UUID,Grant> grants=new HashMap<>();private final FileChannel channel;private final FileLock held;private long high=-1;private boolean closed;
 private static boolean real(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
 private CorrectedSturdyChargeLedger(Path p,UUID w,UUID d,SecretKey key,Thread game,boolean initialize)throws Exception{
  if(game==null||game==Thread.currentThread()||!real(w)||!real(d)||w.equals(d)||!CombatResourceModel.validKey(key))throw new IOException("exact independent off-thread F001 custody");
  file=p.toAbsolutePath().normalize();lock=file.resolveSibling(file.getFileName()+".lock");world=w;deployment=d;this.key=key;this.game=game;
  if(!Files.isDirectory(file.getParent())||Files.isSymbolicLink(file)||Files.isSymbolicLink(lock))throw new IOException("F001 invalid ledger path");
  if(initialize)Files.createFile(lock);
  if(!Files.isRegularFile(lock,LinkOption.NOFOLLOW_LINKS))throw new IOException("F001 missing lock");
  channel=FileChannel.open(lock,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);held=channel.tryLock();if(held==null){channel.close();throw new IOException("F001 shared ledger refused");}
  try{if(initialize){if(Files.exists(file))throw new IOException("F001 reinitialize");save();}else read();}catch(Exception denied){close();throw denied;}
 }
 static CorrectedSturdyChargeLedger open(Path p,UUID w,UUID d,SecretKey k,Thread game,boolean initialize)throws Exception{return new CorrectedSturdyChargeLedger(p,w,d,k,game,initialize);}
 private void check()throws IOException{if(closed||Thread.currentThread()!=worker||!held.isValid())throw new IOException("F001 worker only");}
 private byte[] mac(byte[] b)throws GeneralSecurityException{var m=Mac.getInstance("HmacSHA256");m.init(key);return m.doFinal(b);}
 private String payload(){var s=new StringBuilder(SCHEMA).append('\n').append(world).append('\n').append(deployment).append('\n').append(NativeSturdyFinalLossPolicy.REVIEW_SHA).append('\n').append(high).append('\n');rows.values().stream().sorted(Comparator.comparing(x->x.id.toString())).forEach(r->s.append(r.id).append(',').append(r.owner).append(',').append(r.specimen).append(',').append(r.encounter).append(',').append(r.issued).append(',').append(r.expires).append(',').append(r.state).append(',').append(r.observed).append(',').append(r.ready).append(',').append(r.action==null?"-":r.action).append('\n'));return s.toString();}
 private void save()throws Exception{var body=payload();var wire=body+HexFormat.of().formatHex(mac(body.getBytes(StandardCharsets.US_ASCII)))+"\n";var tmp=Files.createTempFile(file.getParent(),".sturdy-f001-", ".tmp");try{try(var f=FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(wire.getBytes(StandardCharsets.US_ASCII));while(b.hasRemaining())f.write(b);f.force(true);}Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var p=FileChannel.open(file.getParent(),StandardOpenOption.READ)){p.force(true);}}finally{Files.deleteIfExists(tmp);}}
 private void read()throws Exception{if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||Files.size(file)>16_000_000)throw new IOException("missing F001 ledger");var raw=Files.readString(file,StandardCharsets.US_ASCII);var lines=raw.split("\n",-1);if(lines.length<7||!lines[0].equals(SCHEMA)||!lines[1].equals(world.toString())||!lines[2].equals(deployment.toString())||!lines[3].equals(NativeSturdyFinalLossPolicy.REVIEW_SHA)||!lines[lines.length-1].isEmpty())throw new IOException("F001 ledger scope");int hash=lines.length-2;var body=raw.substring(0,raw.length()-65);if(!MessageDigest.isEqual(mac(body.getBytes(StandardCharsets.US_ASCII)),HexFormat.of().parseHex(lines[hash])))throw new IOException("F001 ledger MAC");high=Long.parseLong(lines[4]);if(high<-1)throw new IOException("F001 highwater");
  for(int i=5;i<hash;i++){var a=lines[i].split(",",-1);if(a.length!=10||rows.size()>=LIMIT)throw new IOException("F001 row schema");var r=new Row(UUID.fromString(a[0]),UUID.fromString(a[1]),UUID.fromString(a[2]),UUID.fromString(a[3]),Long.parseLong(a[4]),Long.parseLong(a[5]),State.valueOf(a[6]),Long.parseLong(a[7]),Long.parseLong(a[8]),a[9].equals("-")?null:UUID.fromString(a[9]));if(!r.valid()||r.issued>high||r.observed>high||rows.put(r.id,r)!=null)throw new IOException("F001 row scope");}if(!body.equals(payload()))throw new IOException("F001 noncanonical rows");}
 private boolean ready(UUID owner,UUID encounter,long now){return rows.values().stream().noneMatch(r->r.owner.equals(owner)&&(r.state==State.ARMED||r.state==State.USED&&(r.encounter.equals(encounter)||now<r.ready)));}
 Grant reserve(UUID owner,UUID specimen,UUID encounter,long now,long expires)throws Exception{
  check();if(!real(owner)||!real(specimen)||!real(encounter)||owner.equals(specimen)||owner.equals(encounter)||specimen.equals(encounter)||now<0||now<high||expires<=now||expires-now>WINDOW||expires>Long.MAX_VALUE-NativeSturdyFinalLossPolicy.CANDIDATE_COOLDOWN||rows.size()>=LIMIT||!ready(owner,encounter,now))return null;
  UUID id=UUID.randomUUID();var r=new Row(id,owner,specimen,encounter,now,expires,State.ARMED,-1,-1,null);if(!r.valid())return null;rows.put(id,r);high=now;try{save();}catch(Exception fault){closed=true;throw fault;}var g=new Grant(this,r);grants.put(id,g);return g;
 }
 boolean record(Receipt receipt,long now)throws Exception{
  check();if(receipt==null||receipt.grant.ledger!=this||grants.get(receipt.grant.id())!=receipt.grant||now<high||receipt.observed>now)return false;var r=rows.get(receipt.grant.id());if(r==null||r.state!=State.ARMED)return false;
  var next=new Row(r.id,r.owner,r.specimen,r.encounter,r.issued,r.expires,receipt.unused?State.UNUSED:State.USED,receipt.observed,receipt.unused?-1:receipt.observed+NativeSturdyFinalLossPolicy.CANDIDATE_COOLDOWN,receipt.action);if(!next.valid())return false;
  rows.put(r.id,next);high=now;try{save();}catch(Exception fault){closed=true;throw fault;}grants.remove(r.id);return true;
 }
 /** Public only to the worker owner. A process restart never recreates opaque grants. */
 @Override public void close(){if(Thread.currentThread()==worker){closed=true;try{held.release();}catch(IOException ignored){}try{channel.close();}catch(IOException ignored){}}}
}
