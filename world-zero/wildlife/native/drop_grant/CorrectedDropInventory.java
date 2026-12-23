package origins.wilddrops;
import com.google.gson.*;
import com.mojang.serialization.*;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.*;

/** Exact corrected DROP slot implementation, no old Stage33 capacity/receipt linkage. */
final class CorrectedDropInventory{
 static final String DOMAIN="origins/corrected-drop-inventory/1";
 record Row(String id,int units){}
 record Placement(String item,int slot,int priorCount,int newCount){}
 static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
 static boolean h(String v){return v!=null&&v.matches("[0-9a-f]{64}")&&!v.equals("0".repeat(64));}
 static String hexid(UUID u){return u.toString().replace("-","");}
 static final Codec<UUID> U=Codec.STRING.comapFlatMap(v->{try{var u=UUID.fromString(v);return id(u)&&v.equals(u.toString())?DataResult.success(u):DataResult.error(()->"bad UUID");}catch(RuntimeException e){return DataResult.error(()->"bad UUID");}},UUID::toString);
 static final Codec<Placement> PLACE=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("item").forGetter(Placement::item),Codec.INT.fieldOf("slot").forGetter(Placement::slot),Codec.INT.fieldOf("prior").forGetter(Placement::priorCount),Codec.INT.fieldOf("after").forGetter(Placement::newCount)).apply(x,Placement::new));
 static JsonElement canonical(JsonElement e){
  if(e.isJsonObject()){var out=new JsonObject();for(var key:new TreeSet<>(e.getAsJsonObject().keySet()))out.add(key,canonical(e.getAsJsonObject().get(key)));return out;}
  if(e.isJsonArray()){var out=new JsonArray();for(var value:e.getAsJsonArray())out.add(canonical(value));return out;}
  return e;
 }
 static String inventoryDigest(class_1799[] items,class_7225.class_7874 registry){if(items==null||items.length!=41||registry==null)return null;try{var a=new JsonArray();var ops=class_6903.method_46632(JsonOps.INSTANCE,registry);for(var item:items){if(item==null)return null;if(item.method_7960())a.add(JsonNull.INSTANCE);else a.add(canonical(class_1799.field_24671.encodeStart(ops,item).getOrThrow()));}return CorrectedDropBook.hash((DOMAIN+"\0"+a.toString()).getBytes(StandardCharsets.UTF_8));}catch(RuntimeException|LinkageError denied){return null;}}
 static boolean same(class_1799[] a,class_1799[] b){if(a==null||b==null||a.length!=41||b.length!=41)return false;for(int i=0;i<41;i++)if(!class_1799.method_7973(a[i],b[i]))return false;return true;}
 static class_1799[] inventory(class_2487 root,UUID owner,int selected,class_7225.class_7874 reg){try{if(root==null||!root.method_10573("DataVersion",3)||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!root.method_25926("UUID").equals(owner)||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=selected||!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return null;var items=new class_1799[41];Arrays.fill(items,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);for(var raw:list){if(!(raw instanceof class_2487 n)||!n.method_10573("Slot",1))return null;int slot=Byte.toUnsignedInt(n.method_10571("Slot")),i=slot<36?slot:slot>=100&&slot<=103?slot-64:slot==150?40:-1;if(i<0||seen[i])return null;seen[i]=true;items[i]=class_1799.field_24671.parse(ops,n).getOrThrow();if(items[i].method_7960()||items[i].method_7947()<1||items[i].method_7947()>items[i].method_7914())return null;}return items;}catch(RuntimeException|LinkageError denied){return null;}}
 static Optional<List<Placement>> plan(List<class_1799> before,List<Row> rows,List<class_1799> arrivals){
  if(before==null||before.size()!=36||rows==null||rows.isEmpty()||rows.size()>2||arrivals==null||arrivals.size()!=rows.size())return Optional.empty();var view=new class_1799[36];var counts=new int[36];
  for(int j=0;j<36;j++){var stack=before.get(j);if(stack==null)return Optional.empty();if(!stack.method_7960()){int max=stack.method_7914(),num=stack.method_7947();if(max<1||max>99||num<1||num>max)return Optional.empty();counts[j]=num;view[j]=stack;}}
  var result=new ArrayList<Placement>(2);String prior="";
  for(int r=0;r<arrivals.size();r++){var item=arrivals.get(r);var row=rows.get(r);if(item==null||row==null||row.id()==null||row.id().compareTo(prior)<=0||row.units()!=1||item.method_7960()||item.method_7947()!=1||item.method_7914()!=64||r>0&&class_1799.method_31577(arrivals.getFirst(),item))return Optional.empty();prior=row.id();
   int chosen=-1;for(int j=0;j<36;j++)if(view[j]!=null&&counts[j]<64&&class_1799.method_31577(view[j],item)){chosen=j;break;}if(chosen==-1)for(int j=0;j<36;j++)if(view[j]==null){chosen=j;break;}if(chosen==-1)return Optional.empty();
   view[chosen]=item;int previous=counts[chosen];counts[chosen]++;result.add(new Placement(row.id(),chosen,previous,counts[chosen]));
  }return Optional.of(List.copyOf(result));
 }
 private CorrectedDropInventory(){}
}
