package origins.nativeproof;
import java.io.*;
import java.nio.file.Path;
import java.security.GeneralSecurityException;
import java.util.*;
import java.util.concurrent.ArrayBlockingQueue;
import javax.crypto.SecretKey;
/** Actual opaque callback transport; no game-thread disk I/O and no generic
 * "publish event" API. Worker persistence is immutable/no-clobber, and any
 * full/failed queue retains the native custody lane rather than invent proof. */
public final class CorrectedCaptureNativeReceiptQueue {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-TRANSPORT-V1";
 private static final String CLEAR_KEY="custody-clear-store",REQUEST_KEY="request",DROP_KEY="miss-drop";
 private static final Set<String> KEYS=Set.of("prepared","generation","debit","outcome","miss","removal","store","flush");
 private record Wire(String serial,byte[] envelope){}
 private final Thread gameThread;private final Path root;private final Map<String,SecretKey> keys;private final ArrayBlockingQueue<Wire> queued=new ArrayBlockingQueue<>(512);
 private final Object queueLock=new Object();private final Map<String,Wire> pending=new HashMap<>();private final LinkedHashMap<String,byte[]> durable=new LinkedHashMap<>();
 private volatile boolean failed;
 public CorrectedCaptureNativeReceiptQueue(boolean explicit,Thread gameThread,Path root,Map<String,SecretKey> keys,Map<String,String> pins)throws GeneralSecurityException{
  if(!explicit||gameThread==null||root==null||!root.isAbsolute()||keys==null||pins==null||!(keys.keySet().containsAll(KEYS)&&keys.keySet().stream().allMatch(k->KEYS.contains(k)||CLEAR_KEY.equals(k)||REQUEST_KEY.equals(k)||DROP_KEY.equals(k)))||!pins.keySet().equals(keys.keySet())||new HashSet<>(pins.values()).size()!=keys.size())throw new GeneralSecurityException("exact corrected native source worker queue");
  for(var e:keys.entrySet())if(!ModeCaptureSpawnProof.key(e.getValue())||!ModeCaptureSpawnProof.serial(e.getValue().getEncoded()).equals(pins.get(e.getKey())))throw new GeneralSecurityException("wrong independent native receipt key pin");
  this.gameThread=gameThread;this.root=root;this.keys=Map.copyOf(keys);
 }
 private boolean add(String kind,byte[] raw,byte[] tag){
  try{if(failed||raw==null||raw.length<1||raw.length>3500||tag==null||tag.length!=32)return fail();
   String serial=ModeCaptureSpawnProof.serial(raw);byte[] envelope=CorrectedCaptureBallFingerprint.canonical(new com.google.gson.GsonBuilder().disableHtmlEscaping().create().toJsonTree(List.of(DOMAIN,Map.of("kind",kind,"serial",serial,"raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(tag))))).getBytes(java.nio.charset.StandardCharsets.US_ASCII);
   if(envelope.length>8192)return fail();synchronized(queueLock){var old=pending.get(serial);if(old!=null)return Arrays.equals(old.envelope(),envelope)||fail();var saved=durable.get(serial);if(saved!=null)return Arrays.equals(saved,envelope)||fail();var wire=new Wire(serial,envelope);if(!queued.offer(wire))return fail();pending.put(serial,wire);return true;}
  }catch(GeneralSecurityException|RuntimeException|LinkageError ex){return fail();}
 }
 private boolean fail(){failed=true;return false;}
 private interface Seal{byte[] sign(SecretKey k)throws Exception;}
 private boolean put(String kind,String key,byte[] raw,Seal seal,boolean nativeThread){
  try{if(nativeThread&&Thread.currentThread()!=gameThread)return fail();return add(kind,raw,seal.sign(keys.get(key)));}catch(Exception|LinkageError ex){return fail();}
 }
 public boolean prepared(CorrectedCaptureSpawnHost.Prepared t){return t!=null&&put("PREPARED","prepared",t.payload(),t::seal,true);}
 public boolean bound(CorrectedCaptureSpawnHost.Bound t){return t!=null&&put("BOUND","generation",t.payload(),t::seal,true);}
 public boolean debit(CorrectedCaptureNativeObserver.PaidDebitToken t){return t!=null&&put("DEBIT","debit",t.payload(),t::seal,true);}
 public boolean terminal(CorrectedCaptureNativeObserver.Token t){return t!=null&&put("TERMINAL","outcome",t.terminalPayload(),t::seal,true);}
 public boolean miss(CorrectedCaptureNativeObserver.MissToken t){return t!=null&&put("MISS","miss",t.payload(),t::seal,true);}
 public boolean removed(CorrectedCaptureNativeObserver.RemovalToken t){return t!=null&&put("REMOVAL","removal",t.payload(),t::seal,true);}
 public boolean removedMiss(CorrectedCaptureNativeObserver.MissRemovalToken t){return t!=null&&put("REMOVAL","removal",t.payload(),t::seal,true);}
 public boolean store(CorrectedCaptureOnlineStoreWitness.Token t){return t!=null&&put("STORE","store",t.payload(),t::seal,false);}
 public boolean flush(CorrectedCaptureNativeSaveBoundary.FlushToken t){return t!=null&&put("FLUSH","flush",t.payload(),t::seal,true);}
 public boolean dropOffer(CorrectedCaptureNativeObserver.DropOffer t){return t!=null&&keys.containsKey(DROP_KEY)&&put("DROP_OFFER",DROP_KEY,t.payload(),t::seal,true);}
 public boolean dropReady(String pin){try{return !failed&&keys.containsKey(DROP_KEY)&&ModeCaptureSpawnProof.serial(keys.get(DROP_KEY).getEncoded()).equals(pin);}catch(GeneralSecurityException denied){return false;}}
 public boolean request(CorrectedCaptureRequestObserver.Request t){return t!=null&&keys.containsKey(REQUEST_KEY)&&put("REQUEST",REQUEST_KEY,t.payload(),t::seal,true);}
 public boolean requestReady(String pin){try{return !failed&&keys.containsKey(REQUEST_KEY)&&ModeCaptureSpawnProof.serial(keys.get(REQUEST_KEY).getEncoded()).equals(pin);}catch(GeneralSecurityException denied){return false;}}
 public boolean clearStore(CorrectedCaptureCustodyClear.Token t){return t!=null&&keys.containsKey(CLEAR_KEY)&&put("CUSTODY_CLEAR_STORE",CLEAR_KEY,t.payload(),t::seal,false);}
 public boolean custodyClearReady(){return !failed&&keys.containsKey(CLEAR_KEY);}
 public boolean custodyClearReady(String pin){try{return custodyClearReady()&&ModeCaptureSpawnProof.serial(keys.get(CLEAR_KEY).getEncoded()).equals(pin);}catch(GeneralSecurityException denied){return false;}}
 public boolean healthy(){return !failed;}
 /** Queue may still drain retained exact receipts after native lane fails.
  * A worker disk error leaves head intact for exact retry, never a false ACK. */
 public synchronized int drainOffThread(int limit)throws IOException{
  if(Thread.currentThread()==gameThread||limit<1||limit>64)throw new IOException("exact off-thread corrected receipt budget");int delivered=0;
  while(delivered<limit){var w=queued.peek();if(w==null)break;RenewableNativeReceiptSpool.publishModeV2Exact(root,w.serial(),w.envelope());synchronized(queueLock){if(queued.poll()!=w||pending.remove(w.serial())!=w)throw new IOException("changed corrected receipt queue head");durable.put(w.serial(),w.envelope());while(durable.size()>2048)durable.remove(durable.keySet().iterator().next());}delivered++;}
  return delivered;
 }
}
