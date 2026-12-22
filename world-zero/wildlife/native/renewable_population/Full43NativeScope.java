package origins.nativeproof;
import java.util.*;
/** Distinct corrected43 prerequisite scope, deliberately not convertible to
 * old FiftyRegionalAdmission.Scope or old ModeV2 ledger/owner-fence permit. */
public record Full43NativeScope(UUID deployment,UUID world,String reviewStage,String composed,String geometry,String providerPackset){
 public boolean exact(){
  return FiftyRegionalAdmission.real(deployment)&&FiftyRegionalAdmission.real(world)&&!deployment.equals(world)
      &&Full43NativeRoster.REVIEW_STAGE.equals(reviewStage)&&Full43NativeRoster.PINS.get("composed").equals(composed)
      &&Full43NativeRoster.PINS.get("geometry").equals(geometry)&&Full43NativeRoster.PINS.get("providerPackset").equals(providerPackset);
 }
 public Map<String,Object> fields(){return Map.of("schema",Full43NativeRoster.DOMAIN,"deployment",FiftyRegionalAdmission.hex(deployment),"world",FiftyRegionalAdmission.hex(world),"reviewStage",reviewStage,"composed",composed,"geometry",geometry,"providerPackset",providerPackset);}
 static Full43NativeScope exact(UUID d,UUID w){return new Full43NativeScope(d,w,Full43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("composed"),Full43NativeRoster.PINS.get("geometry"),Full43NativeRoster.PINS.get("providerPackset"));}
}
