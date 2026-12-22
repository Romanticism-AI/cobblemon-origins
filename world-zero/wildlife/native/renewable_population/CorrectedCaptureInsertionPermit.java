package origins.nativeproof;
import java.util.*;
import javax.crypto.SecretKey;
import java.security.GeneralSecurityException;
/** Worker commits INSERTING before issuing this bounded exact future saved
 * world tick permit. Native world tick consumes it only at that exact tick. */
public record CorrectedCaptureInsertionPermit(CorrectedOriginScope scope,String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session,UUID ballReservation,String preparedSha,long issuedTick,long insertTick,byte[] tag){
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-INSERTION-PERMIT-V1";
 public CorrectedCaptureInsertionPermit{tag=tag==null?null:tag.clone();}
 @Override public byte[] tag(){return tag==null?null:tag.clone();}
 public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(DOMAIN,Map.ofEntries(
  Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(scope)),Map.entry("slot",slot),Map.entry("generation",generation),Map.entry("entity",FiftyRegionalAdmission.hex(entity)),Map.entry("pokemon",FiftyRegionalAdmission.hex(pokemon)),Map.entry("actor",FiftyRegionalAdmission.hex(actor)),Map.entry("session",FiftyRegionalAdmission.hex(session)),Map.entry("ballReservation",FiftyRegionalAdmission.hex(ballReservation)),Map.entry("preparedSha",preparedSha),Map.entry("issuedTick",issuedTick),Map.entry("insertTick",insertTick))));}
 public boolean exact(CorrectedCaptureSpawnHost.Prepared p,long now,SecretKey key){
  try{return p!=null&&scope!=null&&scope.exact()&&scope.equals(p.paid().scope())&&slot.equals(p.slot())&&generation==p.generation()&&entity.equals(p.entity())&&pokemon.equals(p.pokemon())&&actor.equals(p.actor())&&session.equals(p.session())&&ballReservation.equals(p.paid().reservation())&&preparedSha.equals(p.sha())&&p.tick()<=issuedTick&&issuedTick<insertTick&&insertTick-issuedTick<=20&&insertTick<=p.tick()+40&&insertTick<=p.paid().expires()&&now==insertTick&&ModeCaptureSpawnProof.authentic(key,payload(),tag);}catch(GeneralSecurityException|RuntimeException denied){return false;}
 }
}
