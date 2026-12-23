package origins.wilddrops;

import com.google.gson.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;

/** Bounded no-clobber private off-thread projection/receipt transport. It cannot
 * sign a receipt or convert an observed native save into a paid settlement. */
final class CorrectedDropProofSpool{
 static final String DOMAIN="origins/corrected-drop-proof-spool/1";
 private final Path root;private final Object key;private final Thread nativeThread;private final SecretKey projection,receipt;
 CorrectedDropProofSpool(boolean explicit,Path path,Thread nativeThread,SecretKey projection,SecretKey receipt,String pPin,String rPin)throws Exception{
  if(!explicit||path==null||nativeThread==null||Thread.currentThread()==nativeThread||!path.isAbsolute()||!path.equals(path.normalize())||!path.equals(path.toRealPath())||!CorrectedDropNativeWriter.validKey(projection)||!CorrectedDropNativeWriter.validKey(receipt)||!CorrectedDropBook.hash(projection.getEncoded()).equals(pPin)||!CorrectedDropBook.hash(receipt.getEncoded()).equals(rPin)||pPin.equals(rPin))throw new IllegalArgumentException("explicit independent native DROP spool");
  root=path;this.nativeThread=nativeThread;this.projection=projection;this.receipt=receipt;key=attrs(root).fileKey();if(!current())throw new IllegalArgumentException("private exact DROP spool directory");
 }
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private boolean current()throws Exception{var a=attrs(root);return key!=null&&root.equals(root.toRealPath())&&key.equals(a.fileKey())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"));}
 private boolean safeFile(Path p)throws Exception{
  var a=attrs(p);return a.isRegularFile()&&a.fileKey()!=null&&root.resolve(p.getFileName()).equals(p)&&p.equals(p.toRealPath())&&Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS))&&a.permissions().equals(PosixFilePermissions.fromString("rw-------"));
 }
 private boolean bytes(Path file,byte[] expected)throws Exception{return safeFile(file)&&Files.size(file)==expected.length&&Arrays.equals(Files.readAllBytes(file),expected);}
 static String serial(String kind,UUID nonce){if(!Set.of("projection","receipt").contains(kind)||!CorrectedDropInventory.id(nonce))throw new IllegalArgumentException("exact DROP spool identity");return CorrectedDropBook.hash((DOMAIN+"/"+kind+"/"+nonce).getBytes(StandardCharsets.US_ASCII));}
 boolean publishProjection(CorrectedDropQuoteTransport.Projected p)throws Exception{
  if(p==null)return false;return publish("projection",p.mark(),p.wire().raw(),p.wire().tag(),projection);
 }
 boolean publishReceipt(CorrectedDropNativeWriter.Proof proof)throws Exception{
  if(proof==null||!CorrectedDropInventory.h(proof.nativeFile())||!proof.nativeFile().equals(JsonParser.parseString(new String(proof.payload(),StandardCharsets.US_ASCII)).getAsJsonObject().get("nativeFileSha").getAsString()))return false;
  return publish("receipt",proof.mark(),proof.payload(),proof.tag(),receipt);
 }
 private boolean publish(String kind,CorrectedDropReceipt.Mark mark,byte[] raw,byte[] tag,SecretKey secret)throws Exception{
  if(Thread.currentThread()==nativeThread||!current()||!CorrectedDropReceipt.valid(mark)||raw.length<1||raw.length>16384||tag.length!=32||!MessageDigest.isEqual(CorrectedDropQuoteTransport.auth(kind.equals("projection")?CorrectedDropQuoteTransport.PROJECTION:CorrectedDropReceipt.SCHEMA,secret,raw),tag))return false;
  if(kind.equals("projection")){if(!Arrays.equals(raw,CorrectedDropReceipt.canonical(mark,null,-1)))return false;}
  else{var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(raw,CorrectedDropReceipt.canonical(mark,o.get("nativeFileSha").getAsString(),o.get("committedTick").getAsLong())))return false;}
  String nonce=mark.scope().nonce().toString();var m=new TreeMap<String,Object>();m.put("schema",DOMAIN);m.put("kind",kind);m.put("nonce",nonce);m.put("raw",HexFormat.of().formatHex(raw));m.put("tag",HexFormat.of().formatHex(tag));
  byte[] payload=new Gson().toJson(m).getBytes(StandardCharsets.US_ASCII);if(payload.length>34000)return false;
  Path dst=root.resolve(serial(kind,mark.scope().nonce())+".wire");if(Files.exists(dst,LinkOption.NOFOLLOW_LINKS))return current()&&bytes(dst,payload);
  Path temp=Files.createTempFile(root,".drop-proof-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
  try(var dir=FileChannel.open(root,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){
   if(!current()||!safeFile(temp))return false;Object inode=attrs(temp).fileKey();
   try(var out=FileChannel.open(temp,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){var b=ByteBuffer.wrap(payload);while(b.hasRemaining())out.write(b);out.force(true);}
   if(!current()||!inode.equals(attrs(temp).fileKey())||!bytes(temp,payload))return false;
   try{Files.createLink(dst,temp);}catch(FileAlreadyExistsException collision){/* exact replay may verify after unlink */}
   if(!current()||!inode.equals(attrs(temp).fileKey()))return false;
   Files.delete(temp);dir.force(true);return current()&&bytes(dst,payload);
  }finally{Files.deleteIfExists(temp);}
 }
}
