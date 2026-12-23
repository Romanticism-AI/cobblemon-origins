package origins.huntxp;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import origins.nativeproof.CorrectedOriginScope;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Exact Java/Python progression mailbox wires. Private HMAC keys independent
 * of earned-profile, native receipt and common owner coordinator keys. */
final class CorrectedProgressionWire {
 static final String FRAME="ORIGINS-CORRECTED-PROGRESSION-NATIVE-FRAME-V1",ACK="ORIGINS-CORRECTED-PROGRESSION-NATIVE-FREEZE-V1";
 private static Object wire(CorrectedProgressionProfileSource.Wire w){return w==null?null:new TreeMap<>(Map.of("raw",HexFormat.of().formatHex(w.raw()),"tag",w.tag()));}
 static DungeonRewardCommitWire.Wire frame(CorrectedOriginScope sc,UUID boot,CorrectedProgressionProfileSource.Frame f,byte[] key)throws Exception{
  if(sc==null||!sc.exact()||boot==null||f==null||Set.of(sc.world(),sc.deployment()).contains(boot))return null;
  var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(sc.fields()));v.put("boot",boot.toString());v.put("owner",f.owner().toString());v.put("session",f.session().toString());v.put("observed",f.observed());v.put("freshOrigin",wire(f.freshOrigin()));v.put("reward",wire(f.reward()));v.put("ordinaryXp",wire(f.ordinaryXp()));
  // Gson default omits null map values; the explicit JSON tree with serializeNulls
  // preserves the wire's distinct early/earned branch.
  return signNullable(FRAME,v,key);
 }
 static DungeonRewardCommitWire.Wire freeze(CorrectedOriginScope sc,UUID boot,CorrectedOwnerPermit.Plan p,long now,byte[] raw,byte[] seal,boolean noDispatch,byte[] key)throws Exception{
  if(sc==null||!sc.exact()||boot==null||p==null||raw==null||seal==null||seal.length!=32||now<0||!Set.of("XP","DUNGEON_REWARD").contains(p.lane())||!p.world().equals(sc.world())||!p.deployment().equals(sc.deployment())||!p.stage().equals(sc.stage())||!p.geometry().equals(sc.archive())||!p.packset().equals(sc.packset()))return null;
  var a=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();var body=a.getAsJsonObject("plan");var ordered=new TreeMap<String,JsonElement>();body.entrySet().forEach(e->ordered.put(e.getKey(),e.getValue()));
  if(noDispatch?now<=p.expires():now<p.observed()||now>p.expires())return null;
  var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(sc.fields()));v.put("boot",boot.toString());v.put("phase",noDispatch?"UNSTARTED":"FROZEN");v.put("plan",ordered);v.put("observed",now);v.put("permit",new TreeMap<>(Map.of("raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(seal))));return signNullable(ACK,v,key);
 }
 private static DungeonRewardCommitWire.Wire signNullable(String domain,Map<String,Object> value,byte[] key)throws Exception{
  if(key==null||key.length!=32||Arrays.equals(key,new byte[32]))return null;
  var raw=new GsonBuilder().serializeNulls().disableHtmlEscaping().create().toJson(List.of(domain,value)).getBytes(StandardCharsets.US_ASCII);
  var h=javax.crypto.Mac.getInstance("HmacSHA256");h.init(new javax.crypto.spec.SecretKeySpec(key,"HmacSHA256"));return new DungeonRewardCommitWire.Wire(raw,HexFormat.of().formatHex(h.doFinal(raw)));
 }
 private static String text(JsonObject o,String k){var x=o.get(k);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);return x.getAsString();}
 private static long num(JsonObject o,String k){var x=o.get(k);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.toString().matches("0|[1-9][0-9]*"))throw new IllegalArgumentException(k);return Long.parseLong(x.toString());}
 private static int i(JsonObject o,String k){return Math.toIntExact(num(o,k));}
 /** Derive the complete native successor only from the exact immutable worker
  * marker and independently observed native before state. */
 static FiftyHuntXpPersistentProfile successor(CorrectedOriginScope sc,CorrectedProgressionProfileSource.Snapshot before,CorrectedOwnerPermit.Plan plan,byte[] raw)throws Exception{
  if(sc==null||before==null||plan==null||raw==null||raw.length>8192||!DungeonRewardCommitWire.sha(raw).equals(plan.intent())||!plan.owner().equals(before.frame.owner())||!plan.session().equals(before.frame.session()))return null;
  var v=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
  var ordered=new TreeMap<String,JsonElement>();v.entrySet().forEach(e->ordered.put(e.getKey(),e.getValue()));if(!Arrays.equals(raw,DungeonRewardCommitWire.canonical(ordered)))return null;
  boolean reward="DUNGEON_REWARD".equals(plan.lane());if(!reward&&!"XP".equals(plan.lane())||!reward&&before.before==null)return null;
  int realm=List.of("articuno","zapdos","moltres").indexOf(text(v,"realm"))+1;
  if(realm<1||!DungeonRewardCommitWire.hex(plan.owner()).equals(text(v,"actor"))||!DungeonRewardCommitWire.hex(plan.session()).equals(text(v,"session")))return null;
  var talents=new ArrayList<Integer>();for(var t:v.getAsJsonArray("talents")){if(!t.isJsonPrimitive()||!t.getAsJsonPrimitive().isNumber()||!t.toString().matches("[0-2]"))return null;talents.add(t.getAsInt());}
  String slot=reward?"dungeon/"+text(v,"site"):text(v,"slot"),outcome=reward?"DUNGEON_REWARD":text(v,"outcome");
  var a=new FiftyHuntXpPersistentProfile(plan.owner(),sc.world(),sc.deployment(),plan.session(),text(v,"claim"),text(v,"terminal"),slot,reward?1:num(v,"generation"),sc.archive(),sc.stage(),sc.packset(),sc.policy(),realm,i(v,"role"),i(v,"xp"),i(v,"level"),i(v,"points"),talents,i(v,"milestones"),num(v,"afterRevision"),i(v,"beforeXp"),i(v,"beforeLevel"),i(v,"beforePoints"),outcome);
  if(!a.valid())return null;Map<String,Object> expected=before.first!=null?DungeonRewardCommitWire.firstMarker(before.first,a):reward?DungeonRewardCommitWire.marker(before.before.mark(),a,before.before.playerFileSha()):SelectedHuntXpCommitWire.marker(before.before.mark(),a,before.before.playerFileSha());
  return expected!=null&&Arrays.equals(raw,DungeonRewardCommitWire.canonical(expected))?a:null;
 }
 private CorrectedProgressionWire(){}
}
