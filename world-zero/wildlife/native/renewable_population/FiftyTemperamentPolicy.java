package origins.nativeproof;
import java.util.*;
/** Canonical realm+family temperament map; stage33 site levels remain exact. */
final class FiftyTemperamentPolicy {
 static final String SOURCE="0cdd82ae235c4d31dfb343078a9763f158a43813ce8cafd3b8c46737ec9a82b1";
 enum Kind{PASSIVE,DEFENSIVE,SKITTISH,AGGRESSIVE}
 static final Map<String,Kind> SITES=Map.ofEntries(
  Map.entry("rushwater-flats/bed-01",Kind.AGGRESSIVE),
  Map.entry("frostpine-hollow/bed-01",Kind.DEFENSIVE),
  Map.entry("ember-scrape/bed-01",Kind.DEFENSIVE),
  Map.entry("split-ice-wash/bed-01",Kind.DEFENSIVE),
  Map.entry("reedlock-fen-floodgate/bed-01",Kind.DEFENSIVE),
  Map.entry("east-hollow-calcite/bed-01",Kind.PASSIVE),
  Map.entry("frostpine-echo-ledge/bed-01",Kind.PASSIVE),
  Map.entry("hangingwater-dry-receiver/bed-01",Kind.DEFENSIVE),
  Map.entry("leegrass-moss-seam/bed-01",Kind.SKITTISH),
  Map.entry("splitweir-silt-verge/bed-01",Kind.DEFENSIVE),
  Map.entry("quarry-warm-lee/bed-01",Kind.DEFENSIVE),
  Map.entry("kilnward-rise/bed-01",Kind.DEFENSIVE),
  Map.entry("whiteout-frozen-seep/bed-01",Kind.DEFENSIVE),
  Map.entry("fulgar-training-terrace/bed-01",Kind.DEFENSIVE),
  Map.entry("frostwillow-run-geodude/bed-01",Kind.DEFENSIVE),
  Map.entry("frostwillow-run-igglybuff/bed-01",Kind.PASSIVE),
  Map.entry("frostwillow-run-pidgey/bed-01",Kind.SKITTISH),
  Map.entry("frostwillow-run-rattata/bed-01",Kind.DEFENSIVE),
  Map.entry("emberthorn-wash-geodude/bed-01",Kind.DEFENSIVE),
  Map.entry("emberthorn-wash-igglybuff/bed-01",Kind.PASSIVE),
  Map.entry("emberthorn-wash-pidgey/bed-01",Kind.SKITTISH),
  Map.entry("emberthorn-wash-rattata/bed-01",Kind.DEFENSIVE),
  Map.entry("reedwind-meadows-geodude/bed-01",Kind.DEFENSIVE),
  Map.entry("reedwind-meadows-igglybuff/bed-01",Kind.PASSIVE),
  Map.entry("reedwind-meadows-pidgey/bed-01",Kind.SKITTISH),
  Map.entry("reedwind-meadows-rattata/bed-01",Kind.DEFENSIVE),
  Map.entry("hangingwater-rimewood-abra/bed-01",Kind.SKITTISH),
  Map.entry("hangingwater-rimewood-togepi/bed-01",Kind.PASSIVE),
  Map.entry("hangingwater-rimewood-snom/bed-01",Kind.PASSIVE),
  Map.entry("hangingwater-rimewood-rufflet/bed-01",Kind.DEFENSIVE),
  Map.entry("blackglass-cinderwood-ekans/bed-01",Kind.AGGRESSIVE),
  Map.entry("blackglass-cinderwood-cyndaquil/bed-01",Kind.SKITTISH),
  Map.entry("blackglass-cinderwood-nacli/bed-01",Kind.PASSIVE),
  Map.entry("blackglass-cinderwood-growlithe/bed-01",Kind.DEFENSIVE),
  Map.entry("gale-reed-commons-budew/bed-01",Kind.PASSIVE),
  Map.entry("gale-reed-commons-oddish/bed-01",Kind.PASSIVE),
  Map.entry("gale-reed-commons-mareep/bed-01",Kind.PASSIVE),
  Map.entry("gale-reed-commons-riolu/bed-01",Kind.DEFENSIVE),
  Map.entry("ashen-crown-shoulders-rhyhorn/bed-01",Kind.DEFENSIVE),
  Map.entry("calcite-breach-snorunt/bed-01",Kind.DEFENSIVE),
  Map.entry("calcite-breach-ralts/bed-01",Kind.SKITTISH),
  Map.entry("embercrust-ravines-gible/bed-01",Kind.AGGRESSIVE),
  Map.entry("embercrust-ravines-houndour/bed-01",Kind.AGGRESSIVE),
  Map.entry("embercrust-ravines-larvitar/bed-01",Kind.DEFENSIVE),
  Map.entry("galespine-high-pasture-shinx/bed-01",Kind.DEFENSIVE),
  Map.entry("galespine-high-pasture-scyther/bed-01",Kind.AGGRESSIVE),
  Map.entry("galespine-high-pasture-croagunk/bed-01",Kind.AGGRESSIVE),
  Map.entry("needlewind-tarns-sneasel/bed-01",Kind.AGGRESSIVE),
  Map.entry("needlewind-tarns-zorua/bed-01",Kind.SKITTISH),
  Map.entry("thunderhead-scree-rookidee/bed-01",Kind.DEFENSIVE)
 );
 static Kind exact(String slot){return SITES.get(slot);}
 private FiftyTemperamentPolicy(){}
}
