package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import java.util.concurrent.FutureTask;
/** Actual Python SQLite signed frame + offthread Java reader. No native actor or effect grant. */
public final class CorrectedFactionNativeHostTest{
 private static void need(boolean x,String message){if(!x)throw new AssertionError(message);}
 private static byte[] key(int n){byte[] x=new byte[32];Arrays.fill(x,(byte)n);return x;}
 private static <T>T off(java.util.concurrent.Callable<T> task)throws Exception{var f=new FutureTask<>(task);new Thread(f).start();return f.get();}
 private static void write(Path path,byte[] raw)throws Exception{Files.write(path,raw);Files.setPosixFilePermissions(path,PosixFilePermissions.fromString("rw-------"));}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toRealPath(),file=root.resolve("faction-control.receipt");byte[] first=Files.readAllBytes(Path.of(args[1])),second=Files.readAllBytes(Path.of(args[2]));long now=Long.parseLong(args[3]);var boot=new UUID(0,900);Thread game=Thread.currentThread();
  var scope=new CorrectedOriginScope(new UUID(0,90),new UUID(0,91),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  byte[] frameKey=key(87),effectKey=key(85);String fpin=SelectedFactionHealthLease.sha(frameKey),epin=SelectedFactionHealthLease.sha(effectKey);
  write(file,first);var p=off(()->CorrectedFactionNativeHost.prepareOffThread(true,game,root,scope,boot,"f".repeat(64),frameKey,fpin,effectKey,epin));need(p!=null,"actual signed frame rejected");
  var winner=p.cached(new UUID(0,1),now);var third=p.cached(new UUID(0,7),now);
  need(winner!=null&&third!=null&&winner.basis()==200&&winner.proof().equals(third.proof())&&winner.session().equals(new UUID(0,2))&&third.session().equals(new UUID(0,8))&&p.cached(new UUID(0,99),now)==null&&p.cached(new UUID(0,1),now+12)==null,"wrong actual frame eligibility");
  need(off(()->CorrectedFactionNativeHost.prepareOffThread(true,game,root,scope,new UUID(0,901),"f".repeat(64),frameKey,fpin,effectKey,epin))==null,"wrong boot accepted");
  need(!p.bootstrapReady(now+12)&&p.cached(new UUID(0,1),now+12)==null,"expired frame authority");
  write(file,second);need(off(p::refreshOffThread),"new signed frame refused");
  var renewed=p.cached(new UUID(0,1),now+13);
  need(renewed!=null&&renewed.proof().equals(winner.proof())&&renewed.observed()>winner.observed()&&p.cached(new UUID(0,7),now+13)==null,"renewal/revocation not reflected");
  byte[] bad=second.clone();bad[bad.length/2]^=1;write(file,bad);need(!off(p::refreshOffThread)&&p.cached(new UUID(0,1),now+13)==null,"tampered newest frame retained authority");
  write(file,first);need(!off(p::refreshOffThread)&&p.cached(new UUID(0,1),now+13)==null,"rolled frame accepted");
  write(file,second);need(off(p::refreshOffThread)&&p.cached(new UUID(0,1),now+13)!=null&&p.cached(new UUID(0,7),now+13)==null,"restored exact fresh frame failed");
  p.close();need(p.cached(new UUID(0,1),now+13)==null,"structural close retained authority");System.out.println("PASS actual Python selected faction frame, monotonic current winner lease/current nonparticipant, revocation, wrong boot, stale/forged/rollback refusal; no native grant");
 }
}
