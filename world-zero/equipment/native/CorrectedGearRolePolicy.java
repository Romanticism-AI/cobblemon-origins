package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.GeneralSecurityException;
import java.util.*;
/** Pure exact corrected Woodland ordinary gear eligibility. No old title
 * becomes Guardian-eligible: actual corrected issuance/custody must be
 * independently verified by the native corrected gear reader. */
final class CorrectedGearRolePolicy {
 static final String INDEX="f55548b3494cac9aad87260cc36ed043546627facc92d316156c8ecc047f5941";
 static final String BASE="9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0";
 static final String STAGE="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",GEOMETRY="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
 static final Set<String> UNIVERSAL=Set.of("head","chest","legs","feet","necklace","ring","relic");
 static final Map<String,Integer> CAPS=Map.ofEntries(Map.entry("power",1200),Map.entry("max_health",1200),Map.entry("damage_reduction",840),Map.entry("recovery",400),Map.entry("spirit",1200),Map.entry("movement",500),Map.entry("guard_recovery",500),Map.entry("healing",1200),Map.entry("resource_capacity",1200),Map.entry("aim",900));
 record Item(String identity,String slot,int requiredLevel,int historyMask,int correctedMask,Map<String,Integer> stats,String group){}
 record Equipped(String identity,Stage33GearSlotProjection.Slot slot,UUID serial,int qualityRoll){}
 private final Map<String,Item> items;
 CorrectedGearRolePolicy(byte[] raw){
  try{
   if(raw==null||!INDEX.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw))))throw new IllegalArgumentException("wrong exact corrected role policy");
   var j=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
   if(!"origins/corrected-woodland-ordinary-gear-role-policy/1".equals(j.get("schema").getAsString())||!STAGE.equals(j.get("stage").getAsString())||!GEOMETRY.equals(j.get("geometry").getAsString())||!PACKSET.equals(j.get("packset").getAsString())||!BASE.equals(j.get("historicalIndexSha256").getAsString())||j.get("oldTitleEligibleForGuardian").getAsBoolean()||j.get("signatureReservedGuardianPilotAllowed").getAsBoolean()||j.get("actualGearIssued").getAsBoolean())throw new IllegalArgumentException("not exact closed corrected policy");
   var rows=new HashMap<String,Item>();int allowed=0;
   for(var v:j.getAsJsonArray("rows")){
    var d=v.getAsJsonObject();String id=d.get("identity").getAsString(),slot=d.get("slot").getAsString();int level=d.get("requiredLevel").getAsInt(),old=d.get("historicalMask").getAsInt(),mask=d.get("correctedEligibilityMask").getAsInt();
    boolean g=old==31&&UNIVERSAL.contains(slot)||old==1&&Set.of("weapon","shield").contains(slot);
    if(!id.matches("origins_equipment:(articuno|zapdos|moltres)/[a-z0-9_]{1,64}")||!Set.of(1,4,7).contains(level)||old<1||old>31||mask!=(old|(g?32:0))||d.get("guardianFreshOnly").getAsBoolean()!=g)throw new IllegalArgumentException("invalid exact guardian eligibility");
    var stats=new TreeMap<String,Integer>();for(var p:d.getAsJsonObject("maximumStatsBasisPoints").entrySet()){int n=p.getValue().getAsInt();if(!CAPS.containsKey(p.getKey())||n<1||n>CAPS.get(p.getKey()))throw new IllegalArgumentException("invalid stat bounds");stats.put(p.getKey(),n);}
    String group=d.get("affixGroup").isJsonNull()?null:d.get("affixGroup").getAsString();
    if(rows.put(id,new Item(id,slot,level,old,mask,Map.copyOf(stats),group))!=null||stats.isEmpty())throw new IllegalArgumentException("duplicate/empty policy descriptor");if(g)allowed++;
   }
   if(rows.size()!=126||allowed!=90)throw new IllegalArgumentException("exact corrected guardian roster");items=Map.copyOf(rows);
  }catch(GeneralSecurityException e){throw new IllegalArgumentException(e);}
 }
 Item exact(String id){return items.get(id);}
 boolean eligible(String id,Stage33GearSlotProjection.Slot slot,int historyMask,int role,int level){
   var item=items.get(id);return item!=null&&slot!=null&&item.slot().equals(slot.kind)&&item.historyMask()==historyMask&&role>=1&&role<=6&&level>=item.requiredLevel()&&level<=10&&(item.correctedMask()&(1<<(role-1)))!=0;
 }
 /** Pure aggregation only after independently verified corrected title stack,
  * scope, equip binding, quality and role. Not public native authority. */
 Map<String,Integer> aggregate(List<Equipped> verified,int role,int level){
  if(verified==null||verified.size()>10||role<1||role>6||level<1||level>10)return null;
  var serials=new HashSet<UUID>();var slots=EnumSet.noneOf(Stage33GearSlotProjection.Slot.class);var result=new TreeMap<String,Integer>();CAPS.keySet().forEach(k->result.put(k,0));
  record Ring(Map<String,Integer> stats,UUID serial){}
  var rings=new HashMap<String,Ring>();
  for(var v:verified){
   if(v==null||v.serial()==null||v.serial().equals(new UUID(0,0))||!serials.add(v.serial())||v.slot()==null||!slots.add(v.slot())||!(v.qualityRoll()>=70&&v.qualityRoll()<=80||v.qualityRoll()>=85&&v.qualityRoll()<=92||v.qualityRoll()>=96&&v.qualityRoll()<=100))return null;
   var d=items.get(v.identity());if(d==null||!eligible(v.identity(),v.slot(),d.historyMask(),role,level))return null;
   var st=new TreeMap<String,Integer>();d.stats().forEach((k,n)->st.put(k,n*v.qualityRoll()/100));
   if(d.group()!=null){var old=rings.get(d.group());int n=st.values().stream().mapToInt(Integer::intValue).sum(),prior=old==null?-1:old.stats().values().stream().mapToInt(Integer::intValue).sum();if(old==null||n>prior||n==prior&&v.serial().toString().compareTo(old.serial().toString())>0)rings.put(d.group(),new Ring(Map.copyOf(st),v.serial()));}
   else st.forEach((k,n)->result.merge(k,n,Integer::sum));
  }
  rings.values().forEach(v->v.stats().forEach((k,n)->result.merge(k,n,Integer::sum)));
  result.replaceAll((k,n)->Math.min(n,CAPS.get(k)));return Map.copyOf(result);
 }
}
