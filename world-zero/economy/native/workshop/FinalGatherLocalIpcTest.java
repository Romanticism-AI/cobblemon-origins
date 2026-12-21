package origins.workshop;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
final class FinalGatherLocalIpcTest{
 public static void main(String... args){var pipe=new FinalGatherLocalIpc();var game=new Thread();boolean ok;
  if(args.length==1&&args[0].equals("hit")){var s=NativeStormfernObserver.Site.WINDFOLD_BANK;UUID owner=new UUID(0,1),world=new UUID(0,2),session=new UUID(0,3),marker=new UUID(0,4),serial=new UUID(0,5);var h=new NativeStormfernObserver.Hit(NativeStormfernObserver.event(owner,marker,s,110),owner,world,session,FinalPhysicalStageScope.GEOMETRY,s.alias,s.pool,marker,serial,110,s.source,s.origin,7);ok=pipe.sendAcceptedHit(System.in,System.out,game,5000,h);}
  else ok=pipe.exchangeStarted(System.in,System.out,game,5000,m->CompletableFuture.completedFuture(new FinalGatherXpReceipt.DurableProof("f".repeat(64),m)));
  if(!ok)System.exit(1);System.err.println("PASS detached final gather inherited HMAC pipe (no real host)");
 }
}
