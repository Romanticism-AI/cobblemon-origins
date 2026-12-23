package origins.nativeproof;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Distinct later ecology review catalog; deliberately NOT the mounted
 * CorrectedOrdinarySiteCatalog. Parses only exact OFF source bytes and returns
 * immutable allocation candidates, no spawn, rate, permission or repin. */
final class CorrectedBalancedEcologyReviewBook {
 static final String INDEX="7354185a4cc5a0763997e0c83178dd694e91f0de0d9e27bc26b2c3ddebe4a886";
 static final String DESC="f25c35e3a352ef0ad64f97a2e0e7c4703b06da8f0d2e56dd562efa2349ed9fcb";
 static final String SIGNED_WOODLAND="bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74";
 static final Set<String> REALMS=Set.of("Articuno","Zapdos","Moltres"),ROLES=Set.of("Guardian","Warrior","Rogue","Hunter","Mage","Priest");
 static final Map<String,Integer> BUDGET=Map.of("early",6,"mid",6,"late",5);
 record Candidate(String realm,String physicalSeat,String family,String species,String role,int level,int milestoneFloor,String kind,String district,String nativeSpeciesSha,List<Double> nativeFeetCenter,List<Double> nativeObserverCenter){
  Candidate{nativeFeetCenter=List.copyOf(nativeFeetCenter);nativeObserverCenter=List.copyOf(nativeObserverCenter);}
 }
 private final Map<String,Candidate> dry,future;
 private CorrectedBalancedEcologyReviewBook(Map<String,Candidate> dry,Map<String,Candidate> future){this.dry=Map.copyOf(dry);this.future=Map.copyOf(future);}
 static Optional<CorrectedBalancedEcologyReviewBook> read(byte[] raw){
  try{
   if(raw==null||raw.length<1||raw.length>1_000_000||!ModeCaptureSpawnProof.serial(raw).equals(INDEX))return Optional.empty();
   for(byte b:raw)if(b<0)return Optional.empty();
   var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
   if(!"origins/corrected-ecology-balance-review/1".equals(str(j,"schema"))||!DESC.equals(str(j,"descendantArchive"))||!SIGNED_WOODLAND.equals(str(j,"signedPopulationPolicySha"))||!Woodland43NativeRoster.PINS.get("geometry").equals(str(j,"woodlandArchive"))||!falseFlag(j,"signedPopulationPolicyChanged")||!falseFlag(j,"stage33AuthorityRepinned")||!falseFlag(j,"nativeActivation")||!falseFlag(j,"ratesApproved")||!falseFlag(j,"all90NativePlayable")||num(j,"physicalBedCount")!=72||num(j,"nativeActiveBeds")!=0||num(j,"newRuntimeEntitiesAuthorized")!=0)return Optional.empty();
   var available=new HashMap<String,Candidate>();var seats=new HashSet<String>();var realmCount=new HashMap<String,Integer>();var laterSeats=new HashSet<String>();
   for(var x:j.getAsJsonArray("rows")){
    var r=x.getAsJsonObject();String realm=str(r,"realm"),seat=str(r,"slot");if(!REALMS.contains(realm)||!seats.add(seat)||!falseFlag(r,"nativeActivation")||!r.get("onePhysicalBedOneEntity").getAsBoolean())return Optional.empty();realmCount.merge(realm,1,Integer::sum);
    for(var y:r.getAsJsonArray("proposedAlternates")){
     var c=y.getAsJsonObject();if(!"GROUND_STATIC_REVIEW_OFF".equals(str(c,"disposition")))continue;
     if(!c.get("declaredGround").getAsBoolean()||c.get("declaredFlight").getAsBoolean()||!falseFlag(c,"nativeActivation")||!c.get("rawBodyMarginFloorObserverRayRetained").getAsBoolean()||!c.getAsJsonObject("woodlandGeometry").get("fit").getAsBoolean()||!c.getAsJsonObject("descendantGeometry").get("fit").getAsBoolean())return Optional.empty();
     for(var v:c.getAsJsonObject("requiredLocalCues").entrySet())if(!v.getValue().getAsBoolean())return Optional.empty();
     var out=candidate(c,realm,seat,"WOODLAND_GROUND_REVIEW_OFF",center(vec(r,"bed")),center(vec(r,"observer")));if(available.putIfAbsent(key(out),out)!=null)return Optional.empty();
    }
   }
   if(seats.size()!=72||!realmCount.equals(Map.of("Articuno",24,"Zapdos",24,"Moltres",24)))return Optional.empty();
   for(var x:j.getAsJsonArray("laterHabitatReview")){
    var r=x.getAsJsonObject();String kind=str(r,"reviewDisposition"),seat=str(r,"physicalSeat");if(!falseFlag(r,"nativeActivation")||!r.get("oneSeatOneEntity").getAsBoolean()||!r.get("actualDescendantRawRetained").getAsBoolean()||!r.get("actualDescendantSampledRay").getAsBoolean())return Optional.empty();
    if(!Set.of("CONDITIONAL_NEW_GROUND_HABITAT_OFF","CONDITIONAL_SHORE_GROUND_REVIEW_OFF").contains(kind))continue;
    if(!r.get("declaredGround").getAsBoolean()||r.get("declaredFlight").getAsBoolean()||seats.contains(seat))return Optional.empty();
    String realm=str(r.getAsJsonObject("canonical"),"realm");var bed=r.has("dryLandingBed")?vec(r,"dryLandingBed"):vec(r,"bed");var observer=r.has("dryLandingEntry")?vec(r,"dryLandingEntry"):vec(r,"observer");
    var out=candidate(r,realm,seat,kind,center(bed),center(observer));if(available.putIfAbsent(key(out),out)!=null)return Optional.empty();laterSeats.add(seat);
   }
   var a=j.getAsJsonObject("balancedReviewCapacity");var b=j.getAsJsonObject("futureConditionalBalancedReview");
   if(!a.get("budgetIsReviewOnly").getAsBoolean()||!a.get("noSimultaneousExtras").getAsBoolean()||!b.get("notRuntimeApproval").getAsBoolean()||!b.get("replacesNotAddsToWoodlandBudget").getAsBoolean()||!b.get("oneSeatOneEntity").getAsBoolean()||num(a,"totalReviewedBudgetPerRealm")!=17||num(b,"totalReviewCapacityPerRealm")!=17)return Optional.empty();
   Map<String,Candidate> dry=readSelection(a.getAsJsonArray("selectedSites"),available,false),future=readSelection(b.getAsJsonArray("selectedSeats"),available,true);
   if(dry.size()!=51||future.size()!=51)return Optional.empty();
   for(String realm:REALMS){var roles=new HashSet<String>();for(var c:future.values())if(c.realm().equals(realm))roles.add(c.role());if(!roles.equals(ROLES))return Optional.empty();}
   return Optional.of(new CorrectedBalancedEcologyReviewBook(dry,future));
  }catch(Exception|LinkageError denied){return Optional.empty();}
 }
 private static Candidate candidate(JsonObject c,String realm,String seat,String kind,List<Double> bed,List<Double> observer){
  var p=c.getAsJsonObject("canonical");String f=str(c,"family"),role=str(c,"role"),sp=str(c,"species"),district=str(p,"district"),digest=str(c,"nativeSpeciesSha");
  int lv=num(c,"level"),gate=num(c,"milestoneFloor");if(!REALMS.contains(realm)||!realm.equals(str(p,"realm"))||!f.equals(str(p,"family"))||lv!=Integer.parseInt(str(p,"level"))||!f.matches("F(00[1-9]|0[1-8][0-9]|090)")||!ROLES.contains(role)||!sp.matches("cobblemon:[a-z0-9]+")||!FiftyRegionalAdmission.digest(digest)||lv<1||lv>10||gate!=(lv<=3?0:lv<=6?3:6)||seat.isEmpty()||district.isEmpty())throw new IllegalArgumentException("exact canonical root/realm/role/level");
  return new Candidate(realm,seat,f,sp,role,lv,gate,kind,district,digest,bed,observer);
 }
 private static Map<String,Candidate> readSelection(JsonArray rows,Map<String,Candidate> available,boolean future){
  var out=new HashMap<String,Candidate>();var realmBands=new HashMap<String,Integer>();
  for(var x:rows){var r=x.getAsJsonObject();String realm=str(r,"realm"),seat=str(r,future?"physicalSeat":"slot"),f=str(r,"family"),band=str(r,"band");var c=available.get(seat+"/"+f);
   if(c==null||!realm.equals(c.realm())||!str(r,"role").equals(c.role())||num(r,"level")!=c.level()||num(r,"milestoneFloor")!=c.milestoneFloor()||!falseFlag(r,"nativeActivation")||!str(r,"canonicalDistrict").equals(c.district())||!band.equals(c.level()<=3?"early":c.level()<=6?"mid":"late")||future&&!str(r,"kind").equals(c.kind())||!future&&!"WOODLAND_GROUND_REVIEW_OFF".equals(c.kind())||out.putIfAbsent(seat,c)!=null)throw new IllegalArgumentException("exact unique physical review allocation");
   realmBands.merge(realm+"/"+band,1,Integer::sum);
  }
  for(String realm:REALMS)for(var b:BUDGET.entrySet())if(!b.getValue().equals(realmBands.get(realm+"/"+b.getKey())))throw new IllegalArgumentException("unequal reviewed capacity");
  return out;
 }
 private static String key(Candidate c){return c.physicalSeat()+"/"+c.family();}
 private static String str(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);return v.getAsString();}
 private static int num(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!Integer.toString(v.getAsInt()).equals(v.getAsString()))throw new IllegalArgumentException(k);return v.getAsInt();}
 private static boolean falseFlag(JsonObject o,String k){var v=o.get(k);return v!=null&&v.isJsonPrimitive()&&v.getAsJsonPrimitive().isBoolean()&&!v.getAsBoolean();}
 private static List<Double> center(List<Double> blockOrCenter){
  double x=blockOrCenter.get(0),y=blockOrCenter.get(1),z=blockOrCenter.get(2);double fx=x-Math.floor(x),fz=z-Math.floor(z);
  if(fx==0&&fz==0)return List.of(x+.5,y,z+.5);
  if(fx==.5&&fz==.5)return blockOrCenter;
  throw new IllegalArgumentException("exact native block feet or half-block center");
 }
 private static List<Double> vec(JsonObject o,String k){var a=o.getAsJsonArray(k);if(a.size()!=3)throw new IllegalArgumentException(k);var out=new ArrayList<Double>();for(var x:a){double d=x.getAsDouble();if(!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!Double.isFinite(d)||Math.abs(d)>30000000)throw new IllegalArgumentException(k);out.add(d);}return out;}
 Map<String,Candidate> dryReview(){return dry;}Map<String,Candidate> conditionalFutureReview(){return future;}
 boolean activated(){return false;}
}
