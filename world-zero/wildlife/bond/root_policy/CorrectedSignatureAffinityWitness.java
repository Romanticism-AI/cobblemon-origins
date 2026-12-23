package origins.partybond.root;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Opaque live signature affinity derived solely from corrected active Bond + native standard
 * owned root + exact authenticated current class/motif. No caller-constructed species or role. */
public final class CorrectedSignatureAffinityWitness{
 private final CorrectedRootBondEligibility source;private final CorrectedRootBondEligibility.Verified verified;private final class_3218 world;private final class_3222 actor;private final int tick;
 private CorrectedSignatureAffinityWitness(CorrectedRootBondEligibility s,CorrectedRootBondEligibility.Verified v,class_3218 w,class_3222 p,int t){source=s;verified=v;world=w;actor=p;tick=t;}
 /** In-package actual composition adapter; never deserialize a caller-provided affinity. */
 static CorrectedSignatureAffinityWitness observe(CorrectedRootBondEligibility source,class_3218 w,class_3222 p,int t){
  if(source==null||w==null||p==null||w.method_8503().method_3780()!=t)return null;var a=source.exact(t);var b=source.exact(t);
  return a!=null&&b!=null&&a.sameLoadout(b)&&b.actor()==p&&b.world()==w&&b.tick()==t?new CorrectedSignatureAffinityWitness(source,b,w,p,t):null;
 }
 public String family(){return verified.family();}public String species(){return verified.species();}public String role(){return verified.role().name();}public UUID specimen(){return verified.specimen();}public int level(){return verified.level();}public String nativeProfileSha(){return verified.profileSha();}public long profileRevision(){return verified.profileRevision();}
 public boolean current(class_3218 w,class_3222 p,int t){if(w!=world||p!=actor||t!=tick||w==null||w.method_8503().method_3780()!=t)return false;var again=source.exact(t);return again!=null&&again.actor()==p&&again.world()==w&&again.tick()==t&&verified.sameLoadout(again);}
 public boolean same(CorrectedSignatureAffinityWitness x){return x!=null&&source==x.source&&world==x.world&&actor==x.actor&&tick==x.tick&&verified.sameLoadout(x.verified);}
}
