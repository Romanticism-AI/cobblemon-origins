package origins.nativeproof;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
/** Exact finalized Woodland corrected 40-ground site and 220 raw body/floor
 * witnesses. Held 32 rows, old Fifty policy and all other archives denied. */
public final class CorrectedOrdinarySiteCatalog {
 public static final String POLICY="bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74",BODY="778f6e503274d3754abe459e4753406045e0f11f7f3fdaadaff76247ad2138b8";
 public static final String STATIC="STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE";
 public enum Temperament { PASSIVE,SKITTISH,DEFENSIVE,AGGRESSIVE }
 public record Cell(int x,int y,int z,String material){}
 public record Site(String slot,String family,String species,String realm,int level,String region,String witness,String nativeSpeciesSha,String retention,int bx,int by,int bz,int ox,int oy,int oz,double width,double height,int cooldownMin,int cooldownMax,String dayWindow,int regionalFloor,List<Cell> floor,List<Cell> air,Temperament temperament){
     public Site{floor=List.copyOf(floor);air=List.copyOf(air);}
     /** Detached historical fixture only; production catalogue always verifies exact authored enum. */
     Site(String slot,String family,String species,String realm,int level,String region,String witness,String nativeSpeciesSha,String retention,int bx,int by,int bz,int ox,int oy,int oz,double width,double height,int cooldownMin,int cooldownMax,String dayWindow,int regionalFloor,List<Cell> floor,List<Cell> air){this(slot,family,species,realm,level,region,witness,nativeSpeciesSha,retention,bx,by,bz,ox,oy,oz,width,height,cooldownMin,cooldownMax,dayWindow,regionalFloor,floor,air,null);}
     public boolean day(long t){return t>=0&&t<24000&&(dayWindow.equals("any")||dayWindow.equals("night")&&t>=13000&&t<23000||dayWindow.equals("dusk-night")&&t>=12000&&t<23000);}
 }
 private final Map<String,Site> sites;
 private CorrectedOrdinarySiteCatalog(Map<String,Site> s){sites=Map.copyOf(s);}
 public Site site(String id){return sites.get(id);}public Set<String> slots(){return sites.keySet();}
 public static String sha(byte[] raw)throws java.security.GeneralSecurityException{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
 private static String str(JsonObject o,String k){return o.get(k).getAsString();}
 private static int n(JsonObject o,String k){return o.get(k).getAsInt();}
 private static boolean flag(JsonObject o,String k){return o.get(k).getAsBoolean();}
 private static int[] pos(JsonObject o,String k){var a=o.getAsJsonArray(k);if(a.size()!=3)throw new IllegalArgumentException();return new int[]{a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt()};}
 private static List<Cell> cells(JsonArray a,boolean floor){
    var out=new ArrayList<Cell>();for(var j:a){var x=j.getAsJsonArray();if(x.size()!=4)throw new IllegalArgumentException();String material=x.get(3).getAsString();
      if(floor?!Set.of("minecraft:clay","minecraft:andesite","minecraft:blackstone","minecraft:moss_block","minecraft:snow_block","minecraft:packed_ice","minecraft:smooth_basalt","minecraft:tuff","minecraft:terracotta","minecraft:calcite","minecraft:basalt").contains(material):!"minecraft:air".equals(material))throw new IllegalArgumentException();
      out.add(new Cell(x.get(0).getAsInt(),x.get(1).getAsInt(),x.get(2).getAsInt(),material));}
    if(out.isEmpty()||new HashSet<>(out).size()!=out.size())throw new IllegalArgumentException();return out;
 }
 private static boolean exactBody(Site s){
    double eps=1e-7;int minX=(int)Math.floor(s.bx()+.5-s.width()/2+eps),maxX=(int)Math.floor(s.bx()+.5+s.width()/2-eps),minZ=(int)Math.floor(s.bz()+.5-s.width()/2+eps),maxZ=(int)Math.floor(s.bz()+.5+s.width()/2-eps),maxY=(int)Math.floor(s.by()+s.height()-eps);
    var floor=new HashSet<String>();var air=new HashSet<String>();
    for(int x=minX;x<=maxX;x++)for(int z=minZ;z<=maxZ;z++){floor.add(x+","+(s.by()-1)+","+z);for(int y=s.by();y<=maxY;y++)air.add(x+","+y+","+z);}
    return floor.size()==s.floor().size()&&air.size()==s.air().size()&&s.floor().stream().allMatch(c->floor.contains(c.x()+","+c.y()+","+c.z()))&&s.air().stream().allMatch(c->air.contains(c.x()+","+c.y()+","+c.z()));
 }
 public static CorrectedOrdinarySiteCatalog verify(byte[] policy,byte[] body){
    try{
      if(policy==null||body==null||!POLICY.equals(sha(policy))||!BODY.equals(sha(body)))return null;
      var p=JsonParser.parseString(new String(policy,StandardCharsets.US_ASCII)).getAsJsonObject();var b=JsonParser.parseString(new String(body,StandardCharsets.US_ASCII)).getAsJsonObject();
      if(!Woodland43NativeRoster.PINS.get("geometry").equals(str(p,"geometry"))||!Woodland43NativeRoster.REVIEW_STAGE.equals(str(p,"stage"))||!Woodland43NativeRoster.PINS.get("providerPackset").equals(str(p,"packset"))||!str(p,"geometry").equals(str(b,"archive"))||!POLICY.equals(str(b,"policy"))||flag(p,"nativeActivation")||flag(p,"ratesApproved")||flag(b,"nativeActivation")||flag(b,"ratesApproved")||n(p,"nativeActiveBeds")!=0||n(p,"physicalBeds")!=72||n(p,"staticGroundCandidates")!=40||n(p,"heldBeds")!=32||p.getAsJsonArray("rows").size()!=72||b.getAsJsonArray("rows").size()!=40)return null;
      var guards=new HashMap<String,JsonObject>();for(var row:b.getAsJsonArray("rows")){var r=row.getAsJsonObject();if(guards.put(str(r,"slot"),r)!=null)return null;}
      var selected=new HashMap<String,Site>();var all=new HashSet<String>();int count=0;
      for(var row:p.getAsJsonArray("rows")){
        var r=row.getAsJsonObject();var id=str(r,"slot");if(!all.add(id))return null;
        if(!STATIC.equals(str(r,"disposition"))){if(!"HELD".equals(str(r,"disposition"))||guards.containsKey(id))return null;continue;}
        if(flag(r,"nativeActivation")||!flag(r,"actualBodySupportExact")||!flag(r,"sampledEyeRayClear")||!flag(r,"declaredGroundLocomotion")||flag(r,"declaredFlying")||!r.getAsJsonArray("holds").isEmpty()||!str(r,"nativeGuardProof").equals(str(p,"nativeGuardProof"))||!id.equals(str(r,"site")+"/bed-01"))return null;
        var place=r.getAsJsonObject("canonicalPlacement");int lv=n(r,"level");String family=str(r,"family"),realm=str(r,"realm");if(!family.equals(str(place,"family"))||!realm.equals(str(place,"realm"))||lv!=Integer.parseInt(str(place,"level"))||lv<1||lv>10||n(r,"characterLevelFloor")!=lv||n(r,"regionalMilestoneFloor")!=(lv>=7?6:lv>=4?3:0))return null;
        var g=guards.get(id);if(g==null)return null;var v=pos(r,"bed");var o=pos(r,"observer");
        var s=new Site(id,family,str(r,"species"),realm,lv,str(r,"regionSha"),str(r,"cellWitness"),str(r,"nativeSpeciesSha256"),str(r,"nativeGuardProof"),v[0],v[1],v[2],o[0],o[1],o[2],r.get("conservativeWidth").getAsDouble(),r.get("conservativeHeight").getAsDouble(),n(r,"cooldownMinTicks"),n(r,"cooldownMaxTicks"),str(r,"dayWindow"),n(r,"regionalMilestoneFloor"),cells(g.getAsJsonArray("floor"),true),cells(g.getAsJsonArray("air"),false),Temperament.valueOf(str(place,"temperament").toUpperCase(Locale.ROOT)));
        if(!s.temperament().name().toLowerCase(Locale.ROOT).equals(str(place,"temperament")))return null;
        if(!Double.isFinite(s.width())||!Double.isFinite(s.height())||s.width()<=0||s.width()>4||s.height()<=0||s.height()>4||s.cooldownMin()<1||s.cooldownMax()<s.cooldownMin()||!Set.of("any","night","dusk-night").contains(s.dayWindow())||!exactBody(s)||selected.put(id,s)!=null)return null;
        count+=s.floor().size()+s.air().size();
      }
      return selected.size()==40&&count==220?new CorrectedOrdinarySiteCatalog(selected):null;
    }catch(RuntimeException|java.security.GeneralSecurityException denied){return null;}
 }
}
