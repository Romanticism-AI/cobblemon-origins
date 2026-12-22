package origins.workshop;

import com.google.gson.JsonObject;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_2487;
import net.minecraft.class_7225;

/** Separate immutable capture-only paid mode seat, actual projectile and
 * native stock debit witness. Must share the exact saved player file with
 * the linked v2 stock receipt; does not imply eventual capture success. */
public final class NativeCaptureThrowCorrelation{
 public static final String ID="origins:final_capture_stock_throw_correlation_v1",WIRE="origins/final-native-capture-stock-throw-correlation/1";
 static final Map<String,String> ROSTER=Map.ofEntries(
  Map.entry("ashen-crown-shoulders-rhyhorn/bed-01","Moltres"),
  Map.entry("blackglass-cinderwood-cyndaquil/bed-01","Moltres"),
  Map.entry("blackglass-cinderwood-ekans/bed-01","Moltres"),
  Map.entry("blackglass-cinderwood-growlithe/bed-01","Moltres"),
  Map.entry("blackglass-cinderwood-nacli/bed-01","Moltres"),
  Map.entry("calcite-breach-ralts/bed-01","Articuno"),
  Map.entry("calcite-breach-snorunt/bed-01","Articuno"),
  Map.entry("east-hollow-calcite/bed-01","Articuno"),
  Map.entry("ember-scrape/bed-01","Moltres"),
  Map.entry("embercrust-ravines-gible/bed-01","Moltres"),
  Map.entry("embercrust-ravines-houndour/bed-01","Moltres"),
  Map.entry("embercrust-ravines-larvitar/bed-01","Moltres"),
  Map.entry("emberthorn-wash-geodude/bed-01","Moltres"),
  Map.entry("emberthorn-wash-igglybuff/bed-01","Moltres"),
  Map.entry("emberthorn-wash-pidgey/bed-01","Moltres"),
  Map.entry("emberthorn-wash-rattata/bed-01","Moltres"),
  Map.entry("frostpine-echo-ledge/bed-01","Articuno"),
  Map.entry("frostpine-hollow/bed-01","Articuno"),
  Map.entry("frostwillow-run-geodude/bed-01","Articuno"),
  Map.entry("frostwillow-run-igglybuff/bed-01","Articuno"),
  Map.entry("frostwillow-run-pidgey/bed-01","Articuno"),
  Map.entry("frostwillow-run-rattata/bed-01","Articuno"),
  Map.entry("fulgar-training-terrace/bed-01","Zapdos"),
  Map.entry("gale-reed-commons-budew/bed-01","Zapdos"),
  Map.entry("gale-reed-commons-mareep/bed-01","Zapdos"),
  Map.entry("gale-reed-commons-oddish/bed-01","Zapdos"),
  Map.entry("gale-reed-commons-riolu/bed-01","Zapdos"),
  Map.entry("galespine-high-pasture-croagunk/bed-01","Zapdos"),
  Map.entry("galespine-high-pasture-scyther/bed-01","Zapdos"),
  Map.entry("galespine-high-pasture-shinx/bed-01","Zapdos"),
  Map.entry("hangingwater-dry-receiver/bed-01","Articuno"),
  Map.entry("hangingwater-rimewood-abra/bed-01","Articuno"),
  Map.entry("hangingwater-rimewood-rufflet/bed-01","Articuno"),
  Map.entry("hangingwater-rimewood-snom/bed-01","Articuno"),
  Map.entry("hangingwater-rimewood-togepi/bed-01","Articuno"),
  Map.entry("kilnward-rise/bed-01","Moltres"),
  Map.entry("leegrass-moss-seam/bed-01","Zapdos"),
  Map.entry("needlewind-tarns-sneasel/bed-01","Articuno"),
  Map.entry("needlewind-tarns-zorua/bed-01","Articuno"),
  Map.entry("quarry-warm-lee/bed-01","Moltres"),
  Map.entry("reedlock-fen-floodgate/bed-01","Zapdos"),
  Map.entry("reedwind-meadows-geodude/bed-01","Zapdos"),
  Map.entry("reedwind-meadows-igglybuff/bed-01","Zapdos"),
  Map.entry("reedwind-meadows-pidgey/bed-01","Zapdos"),
  Map.entry("reedwind-meadows-rattata/bed-01","Zapdos"),
  Map.entry("rushwater-flats/bed-01","Zapdos"),
  Map.entry("split-ice-wash/bed-01","Articuno"),
  Map.entry("splitweir-silt-verge/bed-01","Moltres"),
  Map.entry("thunderhead-scree-rookidee/bed-01","Zapdos"),
  Map.entry("whiteout-frozen-seep/bed-01","Articuno"));
 public record Mark(NativeCaptureStockV2Receipt.Mark stock,String projectile,String entity,String pokemon,String independentNativeProof,String slot,long generation,String modeScopeSha,String modeUnitFingerprint,String paidBallProofSha,String modeWitness){}
 static String scopeDigest(NativeCaptureStockV2Receipt.Mark s){
  var o=new JsonObject();o.addProperty("deployment",s.deployment().replace("-",""));o.addProperty("world",s.transition().identity().world().replace("-",""));
  o.addProperty("archive",FinalPhysicalStageScope.GEOMETRY);o.addProperty("policy","1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296");
  o.addProperty("stage","591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a");o.addProperty("packset","8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873");o.addProperty("modeSchema","ordinary-and-capture-v2");
  return FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(o));
 }
 static boolean valid(Mark m){
  if(m==null||!NativeCaptureStockV2Receipt.valid(m.stock)||!"ball_throw".equals(m.stock.transition().action())||m.generation<1||m.slot==null||m.slot.length()>128||!m.stock.transition().identity().realm().equals(ROSTER.get(m.slot))||!scopeDigest(m.stock).equals(m.modeScopeSha))return false;
  if(!NativeCaptureStockReceipt.uuid(m.projectile)||!NativeCaptureStockReceipt.uuid(m.entity)||!NativeCaptureStockReceipt.uuid(m.pokemon))return false;
  var i=m.stock.transition().identity();if(new HashSet<>(List.of(m.projectile,m.entity,m.pokemon,i.owner(),i.world(),i.session(),i.nonce(),m.stock.deployment())).size()!=8)return false;
  if(!NativeCaptureStockReceipt.hash(m.independentNativeProof)||!NativeCaptureStockReceipt.hash(m.modeUnitFingerprint)||!NativeCaptureStockReceipt.hash(m.paidBallProofSha)||!NativeCaptureStockReceipt.hash(m.modeWitness))return false;
  return new HashSet<>(List.of(m.modeUnitFingerprint,m.paidBallProofSha,m.modeWitness)).size()==3&&!m.paidBallProofSha.equals(m.independentNativeProof)&&!m.modeUnitFingerprint.equals(m.stock.transition().stockDigests().get(3));
 }
 static boolean previous(Mark prior,Mark next){
  if(!valid(next))return false;if(prior==null)return true;
  if(!valid(prior))return false;var a=prior.stock.transition().identity();var b=next.stock.transition().identity();
  return a.owner().equals(b.owner())&&a.world().equals(b.world())&&a.realm().equals(b.realm())&&prior.stock.deployment().equals(next.stock.deployment())&&a.revision()<b.revision()&&a.tick()<=b.tick()&&!prior.projectile.equals(next.projectile)&&!a.nonce().equals(b.nonce());
 }
 public static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(i->i.group(
  NativeCaptureStockV2Receipt.CODEC.fieldOf("stock").forGetter(Mark::stock),Codec.STRING.fieldOf("projectile").forGetter(Mark::projectile),Codec.STRING.fieldOf("entity").forGetter(Mark::entity),Codec.STRING.fieldOf("pokemon").forGetter(Mark::pokemon),
  Codec.STRING.fieldOf("independent_native_proof").forGetter(Mark::independentNativeProof),Codec.STRING.fieldOf("slot").forGetter(Mark::slot),Codec.LONG.fieldOf("generation").forGetter(Mark::generation),Codec.STRING.fieldOf("mode_scope_sha").forGetter(Mark::modeScopeSha),
  Codec.STRING.fieldOf("mode_unit_fingerprint").forGetter(Mark::modeUnitFingerprint),Codec.STRING.fieldOf("paid_ball_proof_sha").forGetter(Mark::paidBallProofSha),Codec.STRING.fieldOf("mode_witness").forGetter(Mark::modeWitness)).apply(i,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid exact actual paid throw correlation"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){
  if(root==null||reg==null||!descriptor(type)||!root.method_10573("fabric:attachments",10))return null;
  var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
  var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
  var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object mark=data==null?null:data.get(type);return mark instanceof Mark m&&valid(m)?m:null;
 }
 static byte[] wire(Mark m,String nativeFile,String stockReceipt){
  if(!valid(m)||!NativeCaptureStockReceipt.hash(nativeFile)||!NativeCaptureStockReceipt.hash(stockReceipt)||!stockReceipt.equals(FinalPhysicalStageScope.digest(NativeCaptureStockV2Receipt.wire(m.stock,nativeFile))))throw new IllegalArgumentException("exact common stock receipt required");
  var s=m.stock;var t=s.transition();var i=t.identity();var o=new JsonObject();
  o.addProperty("schema",WIRE);o.addProperty("owner",i.owner());o.addProperty("world",i.world());o.addProperty("deployment",s.deployment());o.addProperty("session",i.session());o.addProperty("reservation",i.nonce());o.addProperty("realm",i.realm());o.addProperty("stockPlanSha",t.planSha());o.addProperty("fencePlanSha",s.fencePlanSha());o.addProperty("sharedRevision",s.sharedRevision());o.addProperty("stockRevision",i.revision());o.addProperty("selected",i.selected());o.addProperty("tick",i.tick());
  o.addProperty("projectile",m.projectile);o.addProperty("entity",m.entity);o.addProperty("pokemon",m.pokemon);o.addProperty("independentNativeProof",m.independentNativeProof);o.addProperty("ballItem","cobblemon:poke_ball");o.addProperty("stockUnitFingerprint",t.stockDigests().get(3));o.addProperty("slot",m.slot);o.addProperty("generation",m.generation);o.addProperty("modeScopeSha",m.modeScopeSha);o.addProperty("modeUnitFingerprint",m.modeUnitFingerprint);o.addProperty("paidBallProofSha",m.paidBallProofSha);o.addProperty("modeWitness",m.modeWitness);o.addProperty("nativeFileSha",nativeFile);o.addProperty("stockReceiptSha",stockReceipt);
  return FinalGatherXpWire.canonical(o);
 }
 private NativeCaptureThrowCorrelation(){}
}
