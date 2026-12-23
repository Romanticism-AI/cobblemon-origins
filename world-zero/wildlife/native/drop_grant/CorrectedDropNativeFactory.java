package origins.huntxp;
import java.nio.file.Path;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
import origins.wilddrops.*;
/** Explicit split-thread DROP assembly. Native current profile authority is
 * created on the real game thread; private spool and signed worker control
 * transport are prepared off-thread. Existing RewardsFactory receives only
 * the actual attached host, never a placeholder. */
public final class CorrectedDropNativeFactory{
 public static final class Prepared implements AutoCloseable{
  private final Thread game;private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final CorrectedDropNativeMailbox mailbox;private final Path spool;
  private final byte[] book;private final SecretKey coordinator,quote,projection,receipt;private final Map<String,String> pins;
  private volatile CorrectedDropNativeSource source;private volatile MinecraftServer server;private volatile class_3218 world;private volatile CorrectedNativeOwnerFence fence;private volatile Full43RuntimeCodeWitness.Witness code;private boolean assembling;
  private Prepared(Thread g,CorrectedNativeOwnerFence.Scope s,UUID b,CorrectedDropNativeMailbox m,Path p,byte[] book,SecretKey c,SecretKey q,SecretKey pr,SecretKey r,Map<String,String> pins){game=g;scope=s;boot=b;mailbox=m;spool=p;this.book=book.clone();coordinator=c;quote=q;projection=pr;receipt=r;this.pins=Map.copyOf(pins);}
  public CorrectedDropNativeSource nativeSource(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,CorrectedOriginScope original,CorrectedUnifiedProfileSource unified,CorrectedProgressionProfileSource progression,byte[] exactProgressionIngress){
   if(!explicit||Thread.currentThread()!=game||source!=null||f==null||!scope.equals(f.scope())||c==null||!c.matchesActualClassOrigin(CorrectedDropNativeFactory.class))return null;
   var a=CorrectedDropNativeSource.candidate(true,s,w,f,c,original,boot,unified,progression,mailbox,exactProgressionIngress,pins);if(a==null)return null;
   server=s;world=w;fence=f;code=c;source=a;return a;
  }
  public synchronized CorrectedDropHostTransport attachOffThread(boolean explicit,CorrectedDropNativeSource exact)throws Exception{
   if(!explicit||Thread.currentThread()==game||assembling||exact==null||source!=exact||server==null||world==null||fence==null||code==null)return null;assembling=true;
   var h=new CorrectedDropHostTransport(true,server,world,fence,code,exact,spool,game,book,coordinator,quote,projection,receipt,pins);
   if(!exact.attachTransport(h)){h.retireTransport();return null;}return h;
  }
  @Override public void close(){mailbox.close();}
 }
 public static Prepared prepareOffThread(boolean explicit,Thread game,CorrectedNativeOwnerFence.Scope scope,UUID boot,Path actualWorld,Path nativeControl,Path nativeProofSpool,byte[] actualBook,SecretKey coordinator,SecretKey quote,SecretKey projection,SecretKey receipt,Map<String,String> hostPins,SecretKey ingress,SecretKey control,String ingressPin,String controlPin)throws Exception{
  if(!explicit||game==null||Thread.currentThread()==game||scope==null||!scope.valid()||boot==null||actualWorld==null||nativeControl==null||nativeProofSpool==null||actualBook==null||hostPins==null||hostPins.size()!=4||!hostPins.keySet().equals(Set.of("coordinator","quote","projection","receipt"))||!hostPins.equals(Map.of("coordinator",pin(coordinator),"quote",pin(quote),"projection",pin(projection),"receipt",pin(receipt)))||new HashSet<>(hostPins.values()).size()!=4||hostPins.containsValue(ingressPin)||hostPins.containsValue(controlPin)||nativeControl.toRealPath().equals(nativeProofSpool.toRealPath())||nativeProofSpool.toRealPath().startsWith(actualWorld.toRealPath())||!pinBook(actualBook).equals("62ea5870a6dd47bcb9774e74cf80bc4fe894a56ddbd8c648490a9b7636d35893"))return null;
  var mailbox=new CorrectedDropNativeMailbox(true,nativeControl,actualWorld,game,scope,boot,ingress,control,coordinator,ingressPin,controlPin);return new Prepared(game,scope,boot,mailbox,nativeProofSpool,actualBook,coordinator,quote,projection,receipt,hostPins);
 }
 private static String pin(SecretKey k)throws Exception{if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||Arrays.equals(k.getEncoded(),new byte[32]))throw new IllegalArgumentException("independent DROP key required");return pinBook(k.getEncoded());}
 private static String pinBook(byte[] raw)throws Exception{return HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(raw));}
 private CorrectedDropNativeFactory(){}
}
