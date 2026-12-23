package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.*;
/** Only actual retained RESERVED, expired and never input-claimed return
 * operation. No item grant, target removal, or inferred absence. */
public final class CorrectedCaptureReturnExpirySpool {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-RETURN-NO-DISPATCH-V1",FILE="ORIGINS-STAGE33-CORRECTED-CAPTURE-RETURN-NO-DISPATCH-FILE-V1";
 private record Wire(byte[] raw,byte[] tag){}
 private final Map<UUID,Wire> retained=new HashMap<>();
 private final Path root;private final Object rootKey;private final Thread game;private final SecretKey key;private final CorrectedOriginScope scope;private final UUID boot;
 public CorrectedCaptureReturnExpirySpool(boolean explicit,Path root,Thread game,SecretKey key,String pin,CorrectedOriginScope scope,UUID boot)throws Exception{
  if(!explicit||root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.normalize())||!root.equals(root.toRealPath())||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||!ModeCaptureSpawnProof.key(key)||!ModeCaptureSpawnProof.serial(key.getEncoded()).equals(pin))throw new IllegalArgumentException("explicit exact native return expiry source");this.root=root;this.game=game;this.key=key;this.scope=scope;this.boot=boot;rootKey=Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey();if(!exact())throw new IllegalArgumentException("private native expiry root");
 }
 boolean matches(CorrectedOriginScope s,UUID b,SecretKey snapshot,SecretKey removal,CorrectedCaptureProfileSpool profiles,CorrectedCaptureWorkerClock clock){return scope.equals(s)&&boot.equals(b)&&profiles!=null&&clock!=null&&clock.keyDistinct(key)&&profiles.distinctFrom(snapshot,removal,key);}
 private boolean exact()throws Exception{return rootKey!=null&&root.equals(root.toRealPath())&&Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)&&rootKey.equals(Files.readAttributes(root,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey())&&Files.getPosixFilePermissions(root,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}
 private static Map<String,Object> body(CorrectedOwnerPermit.Plan p){return Map.ofEntries(Map.entry("schema","origins/corrected-owner-fence/1"),Map.entry("stage",p.stage()),Map.entry("geometry",p.geometry()),Map.entry("packset",p.packset()),Map.entry("world",p.world().toString()),Map.entry("deployment",p.deployment().toString()),Map.entry("owner",p.owner().toString()),Map.entry("session",p.session().toString()),Map.entry("nonce",p.nonce().toString()),Map.entry("lane",p.lane()),Map.entry("revision",p.revision()),Map.entry("observed",p.observed()),Map.entry("expires",p.expires()),Map.entry("intent",p.intent()));}
 void forget(UUID nonce){if(Thread.currentThread()==game&&nonce!=null)retained.remove(nonce);}
 public java.util.function.BooleanSupplier observe(MinecraftServer server,class_3218 world,class_3222 actor,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence fence,CorrectedWoodlandRuntimeComposition.Token active){
  try{if(Thread.currentThread()!=game||server==null||world==null||actor==null||plan==null||fence==null||active==null||!server.method_18854()||world.method_8503()!=server||actor.method_37908()!=world||!active.current(server,fence.scope())||!plan.lane().equals("CAPTURE_STOCK")||!plan.world().equals(scope.world())||!plan.deployment().equals(scope.deployment())||!plan.stage().equals(scope.stage())||!plan.geometry().equals(scope.archive())||!plan.packset().equals(scope.packset())||!fence.expiredUnstartedExact(actor,plan))return null;
   long t=world.method_8510();var prior=retained.get(plan.nonce());if(prior==null){if(retained.size()>=100)return null;byte[] raw=FiftyRegionalAdmission.canonical(List.of(DOMAIN,Map.of("scope",CorrectedCaptureNativeObserver.modeScope(scope),"boot",FiftyRegionalAdmission.hex(boot),"plan",body(plan),"observed",t,"kind","EXACT_RETAINED_RESERVED_NEVER_DISPATCHED")));prior=new Wire(raw,ModeCaptureSpawnProof.mac(key,raw));retained.put(plan.nonce(),prior);}
   if(!fence.expiredUnstartedExact(actor,plan))return null;var proof=prior;
   return ()->{try{if(Thread.currentThread()==game||!exact())return false;byte[] bytes=FiftyRegionalAdmission.canonical(List.of(FILE,Map.of("raw",HexFormat.of().formatHex(proof.raw()),"tag",HexFormat.of().formatHex(proof.tag()))));RenewableNativeReceiptSpool.publishModeV2Exact(root,ModeCaptureSpawnProof.serial(("origins-corrected-return-expiry/"+plan.nonce()).getBytes(StandardCharsets.US_ASCII)),bytes);return exact();}catch(Exception|LinkageError denied){return false;}};
  }catch(Exception|LinkageError denied){return null;}
 }
}
