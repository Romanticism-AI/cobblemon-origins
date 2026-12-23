package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.FutureTask;
/** Exact cross-language request and response transport; synthetic native
 * proof fields are detached only, no authenticated user or command packet. */
public final class CorrectedFactionMembershipNativeTest{
 private static void need(boolean x,String msg){if(!x)throw new AssertionError(msg);}
 private static byte[] key(int i){byte[] a=new byte[32];Arrays.fill(a,(byte)i);return a;}
 private static <T>T off(java.util.concurrent.Callable<T> c)throws Exception{var f=new FutureTask<>(c);new Thread(f).start();return f.get();}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toRealPath();long now=Long.parseLong(args[1]);String mode=args[2];Thread game=Thread.currentThread();
  Path control=root.resolve("faction-issuer-control.receipt");if(mode.equals("recovery"))Files.write(control,Files.readAllBytes(Path.of(args[3])));
  var scope=new CorrectedOriginScope(new UUID(0,90),new UUID(0,91),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  var boot=new UUID(0,900);byte[] nativeKey=key(89),replyKey=key(92);String np=SelectedFactionHealthLease.sha(nativeKey),rp=SelectedFactionHealthLease.sha(replyKey);var prepared=off(()->CorrectedFactionMembershipNative.prepareOffThread(true,game,root,scope,boot,"f".repeat(64),nativeKey,np,replyKey,rp));need(prepared!=null&&prepared.ready(now)&&!prepared.ready(now+12),"exact issuer readiness frame");
  need(off(()->CorrectedFactionMembershipNative.prepareOffThread(true,game,root,scope,new UUID(0,901),"f".repeat(64),nativeKey,np,replyKey,rp))==null,"wrong native issuer boot");
  need(CorrectedFactionMembershipNative.match("origins_faction create Storm Watch")&&!CorrectedFactionMembershipNative.match("execute as @a run origins_faction leave")&&!CorrectedFactionMembershipNative.match("origins_faction join arbitrary")&&!CorrectedFactionMembershipNative.match("origins_faction create Storm  Watch"),"command grammar");
  var fields=Map.<String,Object>of("realm","zapdos","profileKind","earned","phase","HUNT_XP","characterLevel",10,"profileRevision",5,"profileProofSha","a".repeat(64),"playerFileSha","b".repeat(64));
  var owner=new UUID(0,1);var session=new UUID(0,2);var wire=CorrectedFactionMembershipNative.wire(scope,boot,new UUID(0,10020),owner,session,"create","Storm Watch",now,fields,nativeKey);need(wire!=null,"actual native command wire unavailable");
  if(mode.equals("recovery")){
   need(!prepared.ready(now+12),"stale issuer control");
   byte[] fresh=Files.readAllBytes(Path.of(args[4]));byte[] bad=fresh.clone();bad[bad.length/2]^=1;Files.write(control,bad);need(!off(prepared::refreshOffThread)&&!prepared.ready(now+13),"invalid issuer control retains privilege");
   Files.write(control,fresh);need(off(prepared::refreshOffThread)&&prepared.ready(now+13),"fresh issuer control does not recover");
   Files.write(control,Files.readAllBytes(Path.of(args[3])));need(!off(prepared::refreshOffThread)&&!prepared.ready(now+13),"issuer rollback restored authority");
   Files.write(control,fresh);need(off(prepared::refreshOffThread)&&prepared.ready(now+13),"issuer exact fresh frame does not recover");
   System.out.println("PASS issuer stale fresh recovery, invalid/rollback denied");
  }else if(mode.equals("write")){
   off(()->{prepared.write(root.resolve("faction-request-"+wire.sha()+".receipt"),wire.source());return true;});System.out.println(wire.sha());
  }else{
   byte[] data=off(()->prepared.read(root.resolve("faction-reply-"+wire.sha()+".receipt")));var q=CorrectedFactionMembershipNative.decodeReply(data,scope,boot,owner,session,"create",wire.sha(),now,replyKey);
   need(q!=null&&q.result().equals("created")&&q.message().startsWith("Faction created: Storm Watch ("),"actual Python faction saved ACK not verified");
   need(CorrectedFactionMembershipNative.decodeReply(data,scope,boot,owner,new UUID(0,3),"create",wire.sha(),now,replyKey)==null,"foreign session ACK");
   byte[] bad=data.clone();bad[bad.length/2]^=1;need(CorrectedFactionMembershipNative.decodeReply(bad,scope,boot,owner,session,"create",wire.sha(),now,replyKey)==null,"tampered faction ACK");
   System.out.println("PASS actual Java native canonical public name request, Python same-file signed durable ACK, issuer boot/control expiry and wrong session/tamper refusal; detached only");
  }
  prepared.close();
 }
}
