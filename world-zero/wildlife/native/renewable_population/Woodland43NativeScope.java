package origins.nativeproof;
import java.util.*;
/** Separate Woodland review scope; cannot convert into old ModeV2 or Pith. */
public record Woodland43NativeScope(UUID deployment,UUID world,String reviewStage,String providerSourceReview,String geometry,String providerPackset){
 public boolean exact(){return FiftyRegionalAdmission.real(deployment)&&FiftyRegionalAdmission.real(world)&&!deployment.equals(world)&&Woodland43NativeRoster.REVIEW_STAGE.equals(reviewStage)&&Woodland43NativeRoster.PINS.get("providerSourceReview").equals(providerSourceReview)&&Woodland43NativeRoster.PINS.get("geometry").equals(geometry)&&Woodland43NativeRoster.PINS.get("providerPackset").equals(providerPackset);}
 public Map<String,Object> fields(){return Map.of("schema",Woodland43NativeRoster.DOMAIN,"deployment",FiftyRegionalAdmission.hex(deployment),"world",FiftyRegionalAdmission.hex(world),"reviewStage",reviewStage,"providerSourceReview",providerSourceReview,"geometry",geometry,"providerPackset",providerPackset);}
 public static Woodland43NativeScope exact(UUID d,UUID w){return new Woodland43NativeScope(d,w,Woodland43NativeRoster.REVIEW_STAGE,Woodland43NativeRoster.PINS.get("providerSourceReview"),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.PINS.get("providerPackset"));}
}
