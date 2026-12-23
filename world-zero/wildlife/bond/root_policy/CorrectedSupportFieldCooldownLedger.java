package origins.partybond.root;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import javax.crypto.*;
/** Independent saved-world support field cooldown ledger. Worker only; one original
 * cast reservation before exact native move. Unknown restart remains held. */
final class CorrectedSupportFieldCooldownLedger implements AutoCloseable{
 private static final String SCHEMA="origins/support-bond-field-cooldown/1";private static final int LIMIT=32768;
 enum Phase{ARMED,USED,UNUSED}
 private record Row(UUID id,UUID owner,UUID specimen,long start,long due,Phase phase,long observed,long ready){
  boolean valid(NativeSupportFieldActionWitness.Ability ability){return real(id)&&real(owner)&&real(specimen)&&!id.equals(owner)&&!id.equals(specimen)&&!owner.equals(specimen)&&start>=0&&start<=Long.MAX_VALUE-ability.cast-ability.cd&&due==start+ability.cast&&switch(phase){case ARMED->observed==-1&&ready==-1;case USED->observed==due&&ready==due+ability.cd;case UNUSED->observed>=start&&ready==-1;};}
 }
 static final class Grant{private final CorrectedSupportFieldCooldownLedger ledger;private final Row row;private Grant(CorrectedSupportFieldCooldownLedger l,Row r){ledger=l;row=r;}UUID id(){return row.id;}UUID owner(){return row.owner;}UUID specimen(){return row.specimen;}long start(){return row.start;}long due(){return row.due;}}
 private final NativeSupportFieldActionWitness.Ability ability;private final Path file,lock;private final UUID world,deployment;private final SecretKey key;private final Thread worker=Thread.currentThread(),game;private final FileChannel channel;private final FileLock held;
 private final Map<UUID,Row> rows=new HashMap<>();private final Map<UUID,Grant> grants=new HashMap<>();private long high=-1;private boolean closed;
 private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
 private CorrectedSupportFieldCooldownLedger(Path file,UUID w,UUID d,SecretKey k,Thread game,NativeSupportFieldActionWitness.Ability ability,boolean initialize)throws Exception{
  if(ability==null||game==null||game==worker||!real(w)||!real(d)||w.equals(d)||!CombatResourceModel.validKey(k))throw new IOException("exact offthread support field cooldown scope");this.ability=ability;this.file=file.toAbsolutePath().normalize();lock=this.file.resolveSibling(this.file.getFileName()+".lock");world=w;deployment=d;key=k;this.game=game;
  if(!Files.isDirectory(this.file.getParent())||Files.isSymbolicLink(this.file)||Files.isSymbolicLink(lock))throw new IOException("invalid cooldown path");if(initialize)Files.createFile(lock);if(!Files.isRegularFile(lock,LinkOption.NOFOLLOW_LINKS))throw new IOException("missing exact cooldown custody");channel=FileChannel.open(lock,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS);held=channel.tryLock();if(held==null){channel.close();throw new IOException("shared support field cooldown writer");}
  try{if(initialize){if(Files.exists(this.file))throw new IOException("refuse cooldown reinitialize");save();}else read();}catch(Exception denied){close();throw denied;}
 }
 static CorrectedSupportFieldCooldownLedger open(Path f,UUID w,UUID d,SecretKey k,Thread game,NativeSupportFieldActionWitness.Ability ability,boolean initialize)throws Exception{return new CorrectedSupportFieldCooldownLedger(f,w,d,k,game,ability,initialize);}
 private void check()throws IOException{if(closed||Thread.currentThread()!=worker||!held.isValid()||Thread.currentThread()==game)throw new IOException("support field worker only");}
 private byte[] mac(byte[] raw)throws GeneralSecurityException{var m=Mac.getInstance("HmacSHA256");m.init(key);return m.doFinal(raw);}
 private String payload(){var s=new StringBuilder(SCHEMA).append('\n').append(world).append('\n').append(deployment).append('\n').append(ability.skill.name()+"/"+ability.cd).append('\n').append(high).append('\n');rows.values().stream().sorted(Comparator.comparing(r->r.id.toString())).forEach(r->s.append(r.id).append(',').append(r.owner).append(',').append(r.specimen).append(',').append(r.start).append(',').append(r.due).append(',').append(r.phase).append(',').append(r.observed).append(',').append(r.ready).append('\n'));return s.toString();}
 private void save()throws Exception{String body=payload(),raw=body+HexFormat.of().formatHex(mac(body.getBytes(StandardCharsets.US_ASCII)))+"\n";var tmp=Files.createTempFile(file.getParent(),".support-field-cooldown-", ".tmp");try{try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(raw.getBytes(StandardCharsets.US_ASCII));while(b.hasRemaining())c.write(b);c.force(true);}Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);try(var c=FileChannel.open(file.getParent(),StandardOpenOption.READ)){c.force(true);}}finally{Files.deleteIfExists(tmp);}}
 private void read()throws Exception{if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||Files.size(file)>12_000_000)throw new IOException("invalid support field ledger");var raw=Files.readString(file,StandardCharsets.US_ASCII);var a=raw.split("\n",-1);if(a.length<7||!a[0].equals(SCHEMA)||!a[1].equals(world.toString())||!a[2].equals(deployment.toString())||!a[3].equals(ability.skill.name()+"/"+ability.cd)||!a[a.length-1].isEmpty())throw new IOException("wrong support field ledger scope");var body=raw.substring(0,raw.length()-65);if(!MessageDigest.isEqual(mac(body.getBytes(StandardCharsets.US_ASCII)),HexFormat.of().parseHex(a[a.length-2])))throw new IOException("support field ledger MAC");high=Long.parseLong(a[4]);if(high<-1)throw new IOException("wrong highwater");
  for(int i=5;i<a.length-2;i++){var v=a[i].split(",",-1);if(v.length!=8||rows.size()>=LIMIT)throw new IOException("support field exact row");var r=new Row(UUID.fromString(v[0]),UUID.fromString(v[1]),UUID.fromString(v[2]),Long.parseLong(v[3]),Long.parseLong(v[4]),Phase.valueOf(v[5]),Long.parseLong(v[6]),Long.parseLong(v[7]));if(!r.valid(ability)||r.start>high||r.observed>high||rows.put(r.id,r)!=null)throw new IOException("support field damaged row");}if(!body.equals(payload()))throw new IOException("noncanonical support field ledger");}
 Grant reserve(UUID id,UUID owner,UUID specimen,long start,long now)throws Exception{
  check();if(now<high||start<0||start>now||start>Long.MAX_VALUE-ability.cast-ability.cd||now>=start+ability.cast||rows.size()>=LIMIT||rows.containsKey(id)||rows.values().stream().anyMatch(r->r.owner.equals(owner)&&(r.phase==Phase.ARMED||r.phase==Phase.USED&&start<r.ready)))return null;
  var r=new Row(id,owner,specimen,start,start+ability.cast,Phase.ARMED,-1,-1);if(!r.valid(ability))return null;rows.put(id,r);high=now;try{save();}catch(Exception denied){closed=true;throw denied;}var g=new Grant(this,r);grants.put(id,g);return g;
 }
 boolean finish(Grant grant,boolean used,long observed,long now)throws Exception{
  check();if(grant==null||grant.ledger!=this||grants.get(grant.id())!=grant||now<high||observed>now)return false;var r=rows.get(grant.id());if(r==null||r.phase!=Phase.ARMED)return false;
  var next=new Row(r.id,r.owner,r.specimen,r.start,r.due,used?Phase.USED:Phase.UNUSED,observed,used?r.due+ability.cd:-1);if(!next.valid(ability))return false;rows.put(r.id,next);high=now;try{save();}catch(Exception denied){closed=true;throw denied;}grants.remove(r.id);return true;
 }
 @Override public void close(){if(Thread.currentThread()==worker){closed=true;try{held.release();}catch(IOException denied){}try{channel.close();}catch(IOException denied){}}}
}
