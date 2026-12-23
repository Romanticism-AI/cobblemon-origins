package origins.wilddrops;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Separate actual DROP lane for REWARDS composition. No native write retry.
 * Host broker supplies exact current common STARTED plan after immutable selected roll. */
public final class CorrectedDropLane{
 record Request(class_3222 actor,CorrectedDropReceipt.Mark mark){}
 record Release(byte[] raw,byte[] seal){Release{raw=raw.clone();seal=seal.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] seal(){return seal.clone();}}
 interface Host extends CorrectedDropNativeWriter.Host{
  boolean reviewReady(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence.Scope scope,String book,String policy);
  boolean current(class_3218 world,CorrectedNativeOwnerFence.Scope scope,long tick);
  Request next(class_3218 world,long tick,Set<UUID> excludedOwners);
  Release release(CorrectedDropReceipt.Mark mark,long tick);
  void uncertain(UUID owner,UUID nonce);
  default void pump(class_3218 world,long tick){}
  default void released(CorrectedDropReceipt.Mark mark,long tick){}
  default void retireTransport(){}
 }
 private static final class Pending{
  final Request q;final CorrectedDropNativeWriter.Work work;final AtomicBoolean failed=new AtomicBoolean();volatile boolean committed;
  Pending(Request q,CorrectedDropNativeWriter.Work work){this.q=q;this.work=work;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Host host;private final CorrectedDropNativeWriter writer;private final CorrectedWoodlandRuntimeComposition.Token token;
 private final Map<UUID,Pending> pending=new ConcurrentHashMap<>();private final Set<UUID> consumed=new HashSet<>();
 private final ThreadPoolExecutor worker=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(8),r->{var t=new Thread(r,"origins-corrected-drop-readback");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private volatile boolean retired;
 private CorrectedDropLane(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Host h,CorrectedDropNativeWriter writer,CorrectedWoodlandRuntimeComposition.Token token){server=s;world=w;fence=f;host=h;this.writer=writer;this.token=token;}
 static CorrectedDropLane candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,Host host,CorrectedDropBook book,AttachmentType<CorrectedDropReceipt.Mark> receipt,SecretKey receiptKey,CorrectedWoodlandRuntimeComposition.Token token)throws ReflectiveOperationException{
  if(!requested)return null;if(s==null||w==null||f==null||host==null||token==null||!token.current(s,f.scope())||!s.method_18854()||s.method_3788()!=0||!host.reviewReady(s,w,f.scope(),CorrectedDropBook.INDEX,CorrectedDropBook.POLICY)||!host.current(w,f.scope(),w.method_8510()))return null;
  var writer=CorrectedDropNativeWriter.candidate(true,f,host,code,book,receipt,receiptKey);return writer==null?null:new CorrectedDropLane(s,w,f,host,writer,token);
 }
 public boolean ready(){return !retired&&token.current(server,fence.scope())&&!worker.isShutdown()&&host.current(world,fence.scope(),world.method_8510());}
 private void hold(Pending p){if(!p.failed.compareAndSet(false,true))return;try{writer.quarantine(p.work);}catch(RuntimeException|LinkageError denied){}try{host.uncertain(p.q.mark().scope().owner(),p.q.mark().scope().nonce());}catch(RuntimeException|LinkageError denied){}}
 public void tick(MinecraftServer s){
  if(s!=server||!ready())throw new IllegalStateException("corrected DROP lane unavailable");long now=world.method_8510();host.pump(world,now);
  for(var p:List.copyOf(pending.values())){if(p.failed.get())continue;if(p.committed){var release=host.release(p.q.mark(),now);if(release!=null&&writer.release(p.work,release.raw(),release.seal())){host.released(p.q.mark(),now);pending.remove(p.q.mark().scope().owner(),p);}}else if(!writer.still(p.work))hold(p);}
  if(pending.size()>=8||consumed.size()>=100000)return;var q=host.next(world,now,Set.copyOf(pending.keySet()));if(q==null||q.actor()==null||!CorrectedDropReceipt.valid(q.mark())||q.actor().method_37908()!=world||pending.containsKey(q.mark().scope().owner())||consumed.contains(q.mark().scope().nonce()))return;
  try{var work=writer.dispatch(world,q.actor(),q.mark());if(work==null){consumed.add(q.mark().scope().nonce());fence.externalMutation(q.mark().scope().owner());host.uncertain(q.mark().scope().owner(),q.mark().scope().nonce());return;}consumed.add(q.mark().scope().nonce());var p=new Pending(q,work);pending.put(q.mark().scope().owner(),p);
   try{worker.execute(()->{try{if(!retired&&token.active()&&writer.verifyAndCommit(work))p.committed=true;else hold(p);}catch(Exception|LinkageError denied){hold(p);}});}catch(RejectedExecutionException unavailable){hold(p);}
  }catch(Exception|LinkageError denied){try{host.uncertain(q.mark().scope().owner(),q.mark().scope().nonce());}catch(RuntimeException|LinkageError ignored){}}
 }
 public void join(class_3222 actor){if(!ready())throw new IllegalStateException("corrected DROP lane unavailable");}
 public void leave(class_3222 actor){if(actor!=null){var p=pending.get(actor.method_5667());if(p!=null&&!p.committed)hold(p);}}
 public void retire(){if(retired)return;retired=true;for(var p:pending.values())if(!p.committed)hold(p);worker.shutdown();host.retireTransport();}
}
