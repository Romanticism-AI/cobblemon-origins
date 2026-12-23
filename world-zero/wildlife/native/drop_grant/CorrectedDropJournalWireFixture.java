package origins.wilddrops;

import java.io.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.concurrent.*;
import java.util.*;
import com.google.gson.*;
import net.minecraft.*;
import javax.crypto.spec.SecretKeySpec;

/** Detached cross-language fixture. Signed Python test uses the output of the actual native
 * codec and verifies its exact compressed saved-file bytes. Never an admission or player writer. */
final class CorrectedDropJournalWireFixture {
 private static String s(JsonObject o,String k){return o.get(k).getAsString();}
 private static UUID u(JsonObject o,String k){return UUID.fromString(s(o,k));}
 private static long n(JsonObject o,String k){return o.get(k).getAsLong();}
 public static void main(String[] args)throws Exception{
  if(args.length!=3)throw new IllegalArgumentException("book request output");
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var book=new CorrectedDropBook(Files.readAllBytes(Path.of(args[0])));var request=JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonObject();
  var scope=request.getAsJsonObject("scope");var claim=request.getAsJsonObject("claim");var source=claim.getAsJsonObject("source");
  var sc=new CorrectedDropReceipt.Scope(u(scope,"owner"),u(scope,"session"),u(scope,"world"),u(scope,"deployment"),u(scope,"nonce"),s(scope,"stage"),s(scope,"geometry"),s(scope,"packset"),s(scope,"runtime"),n(scope,"revision"),n(scope,"observed"),n(scope,"expires"));
  var c=new CorrectedDropReceipt.Claim(s(claim,"claim"),s(source,"terminalSha"),s(claim,"sourceSha"),s(source,"family"),s(source,"species"),s(source,"realm"),s(source,"slot"),n(source,"generation"),s(source,"battle"),s(source,"pokemon"),s(source,"session"),s(claim,"policy"),s(claim,"bookSha"));
  var items=new ArrayList<String>();for(var e:claim.getAsJsonArray("items"))items.add(e.getAsString());
  var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);before[4]=book.decode(items.getLast(),reg).method_46651(63);before[40]=book.decode("origins:drop_f001_basalt_knuckle",reg);
  var p=CorrectedDropReceipt.propose(sc,new CorrectedDropReceipt.Quote(c,items),before,0,book,reg);if(p==null)throw new AssertionError("exact native claim declined");
  var out=Path.of(args[2]);Files.createDirectories(out);
  CorrectedDropQuoteTransport.Projected projected=null;
  if(request.has("quoteRaw")){
   byte[] qb=new byte[32],pb=new byte[32];Arrays.fill(qb,(byte)192);Arrays.fill(pb,(byte)193);
   var qk=new SecretKeySpec(qb,"HmacSHA256");var pk=new SecretKeySpec(pb,"HmacSHA256");
   var transport=new CorrectedDropQuoteTransport(true,book,qk,pk,CorrectedDropBook.hash(qb),CorrectedDropBook.hash(pb));
   var wire=new CorrectedDropQuoteTransport.Signed(HexFormat.of().parseHex(s(request,"quoteRaw")),HexFormat.of().parseHex(s(request,"quoteTag")));
   var result=transport.detachedFixture(wire,sc.observed(),before,0,reg);
   if(result==null||result.request(null)!=null||!p.mark().equals(result.mark())||!Arrays.equals(result.wire().raw(),CorrectedDropReceipt.canonical(p.mark(),null,-1))||transport.detachedFixture(wire,sc.expires()+1,before,0,reg)!=null||transport.detachedFixture(new CorrectedDropQuoteTransport.Signed(wire.raw(),new byte[32]),sc.observed(),before,0,reg)!=null)throw new AssertionError("exact independent quote/native projection");
   Files.write(out.resolve("projection-tag.bin"),result.wire().tag());projected=result;
  }
  var root=CorrectedDropReceiptTest.saved(p.mark(),p.after(),reg);var bytes=new ByteArrayOutputStream();class_2507.method_10634(root,bytes);byte[] raw=bytes.toByteArray();var reopened=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));
  if(!CorrectedDropReceipt.readback(p.mark(),reopened,p.after(),reg))throw new AssertionError("native compressed same-file re-read differs");
  Files.write(out.resolve("player.dat"),raw);Files.write(out.resolve("plan.json"),CorrectedDropReceipt.canonical(p.mark(),null,-1));byte[] receipt=CorrectedDropReceipt.canonical(p.mark(),CorrectedDropBook.hash(raw),sc.observed()+4);Files.write(out.resolve("receipt.json"),receipt);
  if(projected!=null){
   Path dir=out.resolve("spool").toAbsolutePath();if(!Files.exists(dir))Files.createDirectory(dir,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
   byte[] pb=new byte[32],rb=new byte[32];Arrays.fill(pb,(byte)193);Arrays.fill(rb,(byte)195);
   var pk=new SecretKeySpec(pb,"HmacSHA256");var rk=new SecretKeySpec(rb,"HmacSHA256");var nativeThread=Thread.currentThread();var actual=projected;
   try(var pool=Executors.newSingleThreadExecutor()){
    if(!pool.submit(()->{
     var spool=new CorrectedDropProofSpool(true,dir,nativeThread,pk,rk,CorrectedDropBook.hash(pb),CorrectedDropBook.hash(rb));
     var proof=new CorrectedDropNativeWriter.Proof(p.mark(),CorrectedDropBook.hash(raw),receipt,CorrectedDropQuoteTransport.auth(CorrectedDropReceipt.SCHEMA,rk,receipt));
     return spool.publishProjection(actual)&&spool.publishProjection(actual)&&spool.publishReceipt(proof)&&spool.publishReceipt(proof)&&!spool.publishReceipt(new CorrectedDropNativeWriter.Proof(p.mark(),proof.nativeFile(),receipt,new byte[32]));
    }).get(20,TimeUnit.SECONDS))throw new AssertionError("private immutable native wire spool");
   }
  }
  System.out.println("PASS exact claim -> native inventory -> compressed player file -> canonical wire, detached only");
 }
}
