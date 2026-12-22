package origins.nativeproof;
import java.util.*;
import java.security.*;
import javax.crypto.SecretKey;

/** Exact read-only predispatch selected paid Ball preview, never a debit. */
public final class ModeCapturePaidPreview {
 private ModeCapturePaidPreview(){}
 public record Permit(FiftyRegionalAdmission.Scope scope,String slot,long generation,UUID actor,UUID session,UUID reservation,int selected,int count,String stockFingerprint,long observed,long expires,byte[] tag){
  public Permit{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  public Map<String,Object> fields(){return Map.ofEntries(Map.entry("scope",ModeCaptureNativeObserver.modeScope(scope)),Map.entry("slot",slot),Map.entry("generation",generation),
    Map.entry("actor",FiftyRegionalAdmission.hex(actor)),Map.entry("session",FiftyRegionalAdmission.hex(session)),Map.entry("reservation",FiftyRegionalAdmission.hex(reservation)),Map.entry("selected",selected),Map.entry("count",count),Map.entry("stockFingerprint",stockFingerprint),Map.entry("observed",observed),Map.entry("expires",expires));}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-CAPTURE-STOCK-PREVIEW-PERMIT-V1",fields()));}
  boolean exact(FiftyRegionalAdmission.Scope sc,String slot,long generation,UUID actor,UUID session,UUID reservation,long now,SecretKey key)throws GeneralSecurityException{
   return sc.equals(scope)&&slot.equals(this.slot)&&generation==this.generation&&generation>0&&actor.equals(this.actor)&&session.equals(this.session)&&reservation.equals(this.reservation)
    &&FiftyRegionalAdmission.real(actor)&&FiftyRegionalAdmission.real(session)&&FiftyRegionalAdmission.real(reservation)&&new HashSet<>(List.of(actor,session,reservation)).size()==3
    &&selected>=0&&selected<=8&&count>=1&&count<=64&&FiftyRegionalAdmission.digest(stockFingerprint)&&observed>=0&&observed<=now&&now<=expires&&expires-observed<=20&&ModeCaptureSpawnProof.authentic(key,payload(),tag);
  }
 }
 public static final class Token{
  private final Map<String,Object> fields;private final byte[] stage,ball;private final String digest;
  private Token(Permit p,String fingerprint,long now,SecretKey stageKey,SecretKey ballKey)throws GeneralSecurityException{
   if(!FiftyRegionalAdmission.digest(fingerprint)||fingerprint.equals(p.stockFingerprint()))throw new GeneralSecurityException("separate actual native mode one-unit fingerprint");
   var f=new TreeMap<>(p.fields());f.put("modeUnitFingerprint",fingerprint);f.put("previewTick",now);f.put("previewPermitSha",ModeCaptureSpawnProof.serial(p.payload()));
   fields=Map.copyOf(f);digest=ModeCaptureSpawnProof.serial(payload());stage=stageKey.getEncoded().clone();ball=ballKey.getEncoded().clone();
  }
  static Token observed(Permit p,String fingerprint,long now,SecretKey stageKey,SecretKey ballKey)throws GeneralSecurityException{
   boolean actual=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(frames->frames.skip(1).findFirst().map(f->f.getDeclaringClass()==ModeV2NativeRuntime.class&&f.getMethodName().equals("observePaidPreview")).orElse(false));
   if(!actual)throw new GeneralSecurityException("actual private native preview path required");return new Token(p,fingerprint,now,stageKey,ballKey);
  }
  public Map<String,Object> fields(){return fields;}public String proofSha(){return digest;}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-CAPTURE-NATIVE-PAID-PREVIEW-V1",fields));}
  public byte[] seal(SecretKey key)throws GeneralSecurityException{
   if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stage,key.getEncoded())||MessageDigest.isEqual(ball,key.getEncoded()))throw new GeneralSecurityException("independent actual preview signer");
   return ModeCaptureSpawnProof.mac(key,payload());
  }
 }
}
