package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Objects;
import java.security.MessageDigest;
import javax.crypto.SecretKey;
/** Explicit installer API for a separately reviewed private runtime.
 * Registration occurs before server start; independent signed permit and
 * actual reviewed jar/provisioned worker keys remain mandatory. No Fabric
 * default entrypoint, no default account, no stock fall-through. */
public final class CorrectedPrivateRuntimeInstaller implements AutoCloseable{
 private final CorrectedWoodlandBootSpool signer;private final CorrectedPrivateBootHosts hosts;private final CorrectedWoodlandBootCoordinator boot;private boolean closed;
 private CorrectedPrivateRuntimeInstaller(CorrectedWoodlandBootSpool s,CorrectedPrivateBootHosts h,CorrectedWoodlandBootCoordinator b){signer=s;hosts=h;boot=b;}
 public static CorrectedPrivateRuntimeInstaller prepare(boolean explicit,CorrectedPrivateProvisioning.Config config,Path signerRoot,Path ownerCache,String operatorReviewerPin,String fenceActivationPin,SecretKey ownerFrameKey,SecretKey coordinatorKey){
  if(!explicit||config==null||signerRoot==null||ownerCache==null||config.permit()==null||config.code()==null||config.core()==null||coordinatorKey==null||ownerFrameKey==null)return null;
  CorrectedWoodlandBootSpool spool=null;CorrectedPrivateBootHosts hosts=null;try{
   if(!config.code().matches(config.permit())||!config.code().matchesActualClassOrigin(CorrectedPrivateRuntimeInstaller.class)||!MessageDigest.isEqual(coordinatorKey.getEncoded(),config.core().originKeys().coordinator().getEncoded()))return null;
   var procurement=config.profession().procurement();if(procurement==null||procurement.keys().values().stream().anyMatch(k->MessageDigest.isEqual(k.getEncoded(),ownerFrameKey.getEncoded())))return null;
   var retirement=config.party().retirement();if(retirement!=null&&(MessageDigest.isEqual(retirement.keys().review(),ownerFrameKey.getEncoded())||MessageDigest.isEqual(retirement.keys().flush(),ownerFrameKey.getEncoded())||MessageDigest.isEqual(retirement.stageKey().getEncoded(),ownerFrameKey.getEncoded())))return null;
   if(retirement!=null&&retirement.unreturned()!=null&&MessageDigest.isEqual(retirement.unreturned().reviewKey(),ownerFrameKey.getEncoded()))return null;
   var fishing=config.profession().fishing();if(fishing!=null&&fishing.keys().pins().containsValue(CorrectedWoodlandRuntimeComposition.sha(ownerFrameKey.getEncoded())))return null;
   var sig=config.gear().signatureReview();if(sig!=null&&java.util.List.of(sig.reviewKey(),sig.request(),sig.offer(),sig.moveReviewKey(),sig.moveVisualKey()).stream().anyMatch(k->MessageDigest.isEqual(k.getEncoded(),ownerFrameKey.getEncoded())))return null;
   var fieldV3=config.combat().classFieldV3();if(fieldV3!=null&&fieldV3.sites().values().stream().flatMap(v->v.keys().values().stream()).anyMatch(k->MessageDigest.isEqual(k.getEncoded(),ownerFrameKey.getEncoded())))return null;
   var abra=config.combat().abra();if(abra!=null&&MessageDigest.isEqual(abra.key().getEncoded(),ownerFrameKey.getEncoded()))return null;
   var support=config.combat().support();if(support!=null&&(support.fields().sites().values().stream().flatMap(v->v.keys().values().stream()).anyMatch(k->MessageDigest.isEqual(k.getEncoded(),ownerFrameKey.getEncoded()))||support.cooldowns().values().stream().anyMatch(v->MessageDigest.isEqual(v.key().getEncoded(),ownerFrameKey.getEncoded()))))return null;
   var retaliation=config.combat().fieldRetaliation();if(retaliation!=null&&MessageDigest.isEqual(retaliation.approvalKey().getEncoded(),ownerFrameKey.getEncoded()))return null;
   var field=config.combat().classField();if(field!=null&&field.keys().values().stream().anyMatch(k->MessageDigest.isEqual(k.getEncoded(),ownerFrameKey.getEncoded())))return null;
   var world=config.permit().root().toRealPath();var ownerRoot=ownerCache.getParent();if(ownerRoot==null||!signerRoot.isAbsolute()||!signerRoot.equals(signerRoot.toRealPath())||!ownerCache.isAbsolute()||!ownerRoot.equals(ownerRoot.toRealPath())||signerRoot.startsWith(world)||ownerRoot.startsWith(world)||signerRoot.startsWith(ownerRoot)||ownerRoot.startsWith(signerRoot)||!Files.getPosixFilePermissions(ownerRoot,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------")))return null;
   if(retirement!=null&&java.util.List.of(retirement.reviews(),retirement.flushes(),retirement.stage()).stream().anyMatch(p->p.startsWith(signerRoot)||signerRoot.startsWith(p)||p.startsWith(ownerRoot)||ownerRoot.startsWith(p)))return null;
   if(retirement!=null&&retirement.unreturned()!=null&&java.util.List.of(retirement.unreturned().reviews(),retirement.unreturned().flushes()).stream().anyMatch(p->p.startsWith(signerRoot)||signerRoot.startsWith(p)||p.startsWith(ownerRoot)||ownerRoot.startsWith(p)))return null;
   if(fishing!=null&&(fishing.root().startsWith(signerRoot)||signerRoot.startsWith(fishing.root())||fishing.root().startsWith(ownerRoot)||ownerRoot.startsWith(fishing.root())))return null;
   if(abra!=null&&(abra.ledger().startsWith(signerRoot)||signerRoot.startsWith(abra.ledger())||abra.ledger().startsWith(ownerRoot)||ownerRoot.startsWith(abra.ledger())))return null;
   if(support!=null&&(support.fields().sites().values().stream().anyMatch(v->v.mailbox().startsWith(signerRoot)||signerRoot.startsWith(v.mailbox())||v.mailbox().startsWith(ownerRoot)||ownerRoot.startsWith(v.mailbox()))||support.cooldowns().values().stream().anyMatch(v->v.path().startsWith(signerRoot)||signerRoot.startsWith(v.path())||v.path().startsWith(ownerRoot)||ownerRoot.startsWith(v.path()))))return null;
   if(fieldV3!=null&&fieldV3.sites().values().stream().anyMatch(v->v.mailbox().startsWith(signerRoot)||signerRoot.startsWith(v.mailbox())||v.mailbox().startsWith(ownerRoot)||ownerRoot.startsWith(v.mailbox())))return null;
   if(field!=null&&(field.mailbox().startsWith(signerRoot)||signerRoot.startsWith(field.mailbox())||field.mailbox().startsWith(ownerRoot)||ownerRoot.startsWith(field.mailbox())))return null;
   var prov=CorrectedPrivateProvisioning.candidate(true,config);var factory=CorrectedIntegratedUnitFactory.candidate(true,prov);if(factory==null)return null;
   spool=CorrectedWoodlandBootSpool.open(true,signerRoot);hosts=CorrectedPrivateBootHosts.candidate(true,ownerCache,operatorReviewerPin,fenceActivationPin,ownerFrameKey,coordinatorKey,factory);
   var b=CorrectedWoodlandBootCoordinator.prepare(true,world,config.permit(),config.code(),spool,hosts);if(b==null){if(hosts!=null)hosts.close();spool.close();return null;}
   return new CorrectedPrivateRuntimeInstaller(spool,hosts,b);
  }catch(Exception|LinkageError denied){if(hosts!=null)hosts.close();if(spool!=null)spool.close();return null;}
 }
 public boolean registerBeforeServerStart(){return !closed&&boot.register();}
 public CorrectedWoodlandBootCoordinator.State state(){return closed?CorrectedWoodlandBootCoordinator.State.RETIRED:boot.state();}
 public void close(){if(closed)return;closed=true;try{boot.close();}finally{hosts.close();signer.close();}}
}
