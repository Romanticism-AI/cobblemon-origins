package origins.nativeproof;
import com.mojang.serialization.*;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
/** Shared fresh-character selected deployment scope for corrected combat and
 * dungeon authorities. Old historical scope and arbitrary geometry fail. */
public record CorrectedOriginScope(UUID deployment,UUID world,String archive,String stage,String packset,String policy,String geometryBasis,String pairSelection,String soloSelection){
 public static final String PAIR="ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1",SOLO="cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09";
 static final Codec<UUID> UUID_CODEC=Codec.STRING.comapFlatMap(v->{try{var u=UUID.fromString(v);return FiftyRegionalAdmission.real(u)&&u.toString().equals(v)?DataResult.success(u):DataResult.error(()->"invalid UUID");}catch(RuntimeException e){return DataResult.error(()->"invalid UUID");}},UUID::toString);
 public static final Codec<CorrectedOriginScope> CODEC=RecordCodecBuilder.<CorrectedOriginScope>create(i->i.group(UUID_CODEC.fieldOf("deployment").forGetter(CorrectedOriginScope::deployment),UUID_CODEC.fieldOf("world").forGetter(CorrectedOriginScope::world),Codec.STRING.fieldOf("archive").forGetter(CorrectedOriginScope::archive),Codec.STRING.fieldOf("stage").forGetter(CorrectedOriginScope::stage),Codec.STRING.fieldOf("packset").forGetter(CorrectedOriginScope::packset),Codec.STRING.fieldOf("policy").forGetter(CorrectedOriginScope::policy),Codec.STRING.fieldOf("geometry_basis").forGetter(CorrectedOriginScope::geometryBasis),Codec.STRING.fieldOf("pair_selection").forGetter(CorrectedOriginScope::pairSelection),Codec.STRING.fieldOf("solo_selection").forGetter(CorrectedOriginScope::soloSelection)).apply(i,CorrectedOriginScope::new)).validate(s->s.exact()?DataResult.success(s):DataResult.error(()->"wrong corrected origin scope"));
 public boolean exact(){
  boolean w=Woodland43NativeRoster.PINS.get("geometry").equals(archive)&&Woodland43NativeRoster.REVIEW_STAGE.equals(stage);
  return w&&FiftyRegionalAdmission.real(deployment)&&FiftyRegionalAdmission.real(world)&&!deployment.equals(world)&&Full43NativeRoster.PINS.get("providerPackset").equals(packset)&&FiftyStage33Roster.POLICY.equals(policy)&&FiftyStage33Roster.ARCHIVE.equals(geometryBasis)&&PAIR.equals(pairSelection)&&SOLO.equals(soloSelection);
 }
 public Map<String,String> fields(){return Map.of("deployment",FiftyRegionalAdmission.hex(deployment),"world",FiftyRegionalAdmission.hex(world),"archive",archive,"stage",stage,"packset",packset,"policy",policy,"geometryBasis",geometryBasis,"pairSelection",pairSelection,"soloSelection",soloSelection);}
 public static CorrectedOriginScope from(Woodland43NativeScope scope){if(scope==null||!scope.exact())return null;return new CorrectedOriginScope(scope.deployment(),scope.world(),scope.geometry(),scope.reviewStage(),scope.providerPackset(),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,PAIR,SOLO);}
}
