package origins.wilddrops;
import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_6903;
import net.minecraft.class_7225;

/** Exact corrected 90-family /153 native carrier index; rates remain separately reviewed.
 * No old Fifty slot admission or historical stage migration. */
final class CorrectedDropBook{
 static final String CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2",POLICY="1a12f4df7184addc9c548afe416db82bfe2f0c15fce3fee26dc2ac8dc3e515bf";
 static final String STAGE="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65",GEOMETRY="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390";
 static final String INDEX="62ea5870a6dd47bcb9774e74cf80bc4fe894a56ddbd8c648490a9b7636d35893";
 static String hash(byte[] b){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}catch(Exception e){throw new AssertionError(e);}}
 private record Family(String species,Set<String> realms,Set<String> items){}
 private final Map<String,Family> families;private final Map<String,JsonObject> items;
 CorrectedDropBook(byte[] raw){
  if(raw==null||raw.length<1||raw.length>1024*1024||!INDEX.equals(hash(raw)))throw new IllegalArgumentException("wrong exact corrected DROP index");var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
  if(!o.keySet().equals(Set.of("schema","catalog","policy","stage","geometry","packset","nativeApproval","families","items"))||!"origins/corrected-woodland-drop-book/1".equals(o.get("schema").getAsString())||!CATALOG.equals(o.get("catalog").getAsString())||!POLICY.equals(o.get("policy").getAsString())||!STAGE.equals(o.get("stage").getAsString())||!GEOMETRY.equals(o.get("geometry").getAsString())||!PACKSET.equals(o.get("packset").getAsString())||o.get("nativeApproval").getAsBoolean())throw new IllegalArgumentException("unreviewed exact drop source scope");
  var i=new TreeMap<String,JsonObject>();for(var e:o.getAsJsonObject("items").entrySet()){if(!e.getKey().matches("origins:drop_[a-z0-9_]{1,64}"))throw new IllegalArgumentException("drop identity");i.put(e.getKey(),e.getValue().getAsJsonObject().deepCopy());}
  var f=new TreeMap<String,Family>();for(var e:o.getAsJsonObject("families").entrySet()){var j=e.getValue().getAsJsonObject();String species=j.get("species").getAsString();var realms=new HashSet<String>();for(var r:j.getAsJsonArray("realms"))if(!Set.of("articuno","zapdos","moltres").contains(r.getAsString())||!realms.add(r.getAsString()))throw new IllegalArgumentException("drop realm");
   var drops=j.getAsJsonArray("drops");var ids=new HashSet<String>();int common=-1,rare=-1;
   for(var d:drops){var x=d.getAsJsonObject();String id=x.get("item").getAsString(),category=x.get("category").getAsString();int chance=x.get("chance").getAsInt();if(!i.containsKey(id)||!ids.add(id)||chance<=0||chance>=100||x.get("units").getAsInt()!=1)throw new IllegalArgumentException("drop candidate");
    if("rare_signature".equals(category)&&rare==-1)rare=chance;else if(Set.of("common_specific","common_shared").contains(category)&&common==-1)common=chance;else throw new IllegalArgumentException("drop category");
   }
   if(!e.getKey().matches("F[0-9]{3}")||!species.matches("cobblemon:[a-z0-9_]{1,48}")||realms.isEmpty()||ids.size()!=2||rare<1||common<=rare)throw new IllegalArgumentException("drop family");f.put(e.getKey(),new Family(species,Set.copyOf(realms),Set.copyOf(ids)));
  }
  if(i.size()!=153||f.size()!=90)throw new IllegalArgumentException("drop roster");for(int n=1;n<=90;n++)if(!f.containsKey(String.format(Locale.ROOT,"F%03d",n)))throw new IllegalArgumentException("missing root");items=Map.copyOf(i);families=Map.copyOf(f);
 }
 Set<String> identities(){return items.keySet();}
 boolean admits(String family,String species,String realm,List<String> awarded){var f=families.get(family);return f!=null&&f.species.equals(species)&&f.realms.contains(realm)&&awarded!=null&&awarded.size()>=1&&awarded.size()<=2&&new HashSet<>(awarded).size()==awarded.size()&&f.items.containsAll(awarded);}
 class_1799 decode(String item,class_7225.class_7874 registry){var data=items.get(item);if(data==null||registry==null)throw new IllegalArgumentException("unknown exact native drop");var out=class_1799.field_24671.parse(class_6903.method_46632(JsonOps.INSTANCE,registry),data).getOrThrow();if(out.method_7960()||out.method_7947()!=1||out.method_7914()!=64)throw new IllegalArgumentException("unexpected native drop stack");return out;}
}
