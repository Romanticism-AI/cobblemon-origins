package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.util.*;
import javax.crypto.SecretKey;
import origins.workshop.CorrectedCaptureEconomyDispatch;
/** Actual immutable native same-file stock/returned proof transport. Off
 * game thread only. It verifies the original independent native writer HMAC
 * and exact owner plan before write; it does not create receipts. */
public final class CorrectedCaptureStockProofSpool implements CorrectedCaptureRuntimeHost.StockProofSink {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-PROOF-FILE-V1";
 private final Path root;private final Object rootKey;private final Thread game;private final SecretKey stock,returned;
 public CorrectedCaptureStockProofSpool(boolean explicit,Path root,Thread game,SecretKey stock,SecretKey returned,String stockPin,String returnPin)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath())||!ModeCaptureSpawnProof.distinct(stock,returned)||!ModeCaptureSpawnProof.serial(stock.getEncoded()).equals(stockPin)||!ModeCaptureSpawnProof.serial(returned.getEncoded()).equals(returnPin))throw new IllegalArgumentException("explicit native stock receipt spool");
  this.root=root;this.game=game;this.stock=stock;this.returned=returned;rootKey=Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey();if(!current())throw new IllegalArgumentException("private native stock receipt spool");
 }
 private boolean current()throws Exception{return rootKey!=null&&root.equals(root.toRealPath())&&Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)&&rootKey.equals(Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())&&Files.getPosixFilePermissions(root,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}
 public boolean publish(CorrectedCaptureEconomyDispatch.Wire proof)throws Exception{
  if(Thread.currentThread()==game||proof==null||!current()||proof.raw().length<1||proof.raw().length>3500||!ModeCaptureSpawnProof.authentic(proof.returned()?returned:stock,proof.raw(),proof.tag()))return false;
  var row=JsonParser.parseString(new String(proof.raw(),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();String domain=proof.returned()?"ORIGINS-STAGE33-CORRECTED-MISS-RETURN-SAVE-V1":"ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-SAVE-V1";
  if(row.size()!=2||!domain.equals(row.get(0).getAsString())||!Arrays.equals(proof.raw(),CorrectedCaptureBallFingerprint.canonical(row).getBytes(java.nio.charset.StandardCharsets.US_ASCII)))return false;
  var b=row.get(1).getAsJsonObject();var p=b.getAsJsonObject("plan");var actual=proof.plan();
  if(actual==null||!"CAPTURE_STOCK".equals(actual.lane())||!p.get("owner").getAsString().equals(actual.owner().toString())||!p.get("nonce").getAsString().equals(actual.nonce().toString())||!p.get("session").getAsString().equals(actual.session().toString())||!p.get("intent").getAsString().equals(actual.intent())||p.get("revision").getAsLong()!=actual.revision()||!FiftyRegionalAdmission.digest(b.get("nativeFileSha").getAsString()))return false;
  var body=new JsonObject();body.addProperty("returned",proof.returned());body.addProperty("raw",HexFormat.of().formatHex(proof.raw()));body.addProperty("tag",HexFormat.of().formatHex(proof.tag()));var envelope=new JsonArray();envelope.add(DOMAIN);envelope.add(body);
  byte[] bytes=CorrectedCaptureBallFingerprint.canonical(envelope).getBytes(java.nio.charset.StandardCharsets.US_ASCII);
  if(bytes.length>8192)return false;
  RenewableNativeReceiptSpool.publishModeV2Exact(root,ModeCaptureSpawnProof.serial(("origins-corrected-stock-proof/"+actual.nonce()).getBytes(java.nio.charset.StandardCharsets.US_ASCII)),bytes);return current();
 }
}
