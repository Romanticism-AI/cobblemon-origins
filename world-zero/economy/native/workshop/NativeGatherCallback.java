package origins.workshop;
import java.lang.reflect.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8150;
import net.minecraft.class_8609;
import net.minecraft.class_9015;
/** Actual native interaction observation contract, no marker spawn or writer registration. */
final class NativeGatherCallback{
 static final String PHYSICAL_HOSTS="1c77236516106a3e133dcaeb1b2d43532e69c120d937e58e17c4d63cbabb10c4";
 static final String MARKER_PROVIDER="86b6d145ecfa14182d7d4195dc1dd448b918fa0d0e2dd6d12f9b5b7b909e2b67";
 record Block(int x,int y,int z,String material){}
 enum Site{
  KETTLE("kettle",1,-1293.5,102,-420.19,-1293.5,102,-420.5,0.79,"bf643c5a1d38f0a678297ec028fe15ef0f9f85286e5d20dafd6dac5ebb7a6cc2",List.of(new Block(-1294,101,-420,"andesite"),new Block(-1294,102,-420,"stripped_spruce_log"),new Block(-1294,103,-420,"stripped_spruce_log"),new Block(-1294,104,-420,"stripped_spruce_log"),new Block(-1294,101,-421,"andesite"),new Block(-1294,102,-421,"air"),new Block(-1294,103,-421,"air"),new Block(-1294,104,-421,"air"))),
  OUTWASH("outwash",1,-1250.19,101,-376.5,-1250.5,101,-376.5,0.79,"aad36c36a80c8c66e4b9480b5c92ff5e0d85a9876fa4c7442c982baec0e94112",List.of(new Block(-1250,100,-377,"andesite"),new Block(-1250,101,-377,"stripped_spruce_log"),new Block(-1250,102,-377,"stripped_spruce_log"),new Block(-1250,103,-377,"stripped_spruce_log"),new Block(-1251,100,-377,"andesite"),new Block(-1251,101,-377,"air"),new Block(-1251,102,-377,"air"),new Block(-1251,103,-377,"air"))),
  SHOULDER("shoulder",1,-1252.19,107,-433.5,-1252.5,107,-433.5,0.79,"869b78c505558444b3d22001b16acc906241358fcc033875a2e440b2484629a8",List.of(new Block(-1252,106,-434,"tuff"),new Block(-1252,107,-434,"stripped_spruce_log"),new Block(-1252,108,-434,"stripped_spruce_log"),new Block(-1252,109,-434,"stripped_spruce_log"),new Block(-1253,106,-434,"tuff"),new Block(-1253,107,-434,"air"),new Block(-1253,108,-434,"air"),new Block(-1253,109,-434,"air"))),
  BASALT_SHOULDER("basalt_shoulder",3,-1076.5,99,664.82,-1076.5,99,664.5,0.85,"6f2c40f5422329f1ee59b497c8ce406de0730354dc48b30daa8d708660294560",List.of(new Block(-1077,98,665,"basalt"),new Block(-1077,98,664,"polished_tuff"),new Block(-1077,100,665,"air"),new Block(-1077,99,664,"air"),new Block(-1077,100,664,"air"),new Block(-1077,101,664,"air"),new Block(-1077,99,665,"copper_ore"))),
  CALCITE_RIB("calcite_rib",3,-1031.18,94,713.5,-1031.5,94,713.5,0.85,"57170e6d22c6d63a28b87197ee71ba0738f2913d6f89b762e5b8d2ee6dcbdab8",List.of(new Block(-1031,93,713,"calcite"),new Block(-1032,93,713,"polished_tuff"),new Block(-1031,95,713,"air"),new Block(-1032,94,713,"air"),new Block(-1032,95,713,"air"),new Block(-1032,96,713,"air"),new Block(-1031,94,713,"copper_ore"))),
  DRY_FAN("dry_fan",3,-967.18,91,675.5,-967.5,91,675.5,0.85,"2cc00b885eda5e6e1a1a73b6fd4a71b4ad634ed92c67933752d8a8ba4acf802b",List.of(new Block(-967,90,675,"terracotta"),new Block(-968,90,675,"tuff"),new Block(-967,92,675,"air"),new Block(-968,91,675,"air"),new Block(-968,92,675,"air"),new Block(-968,93,675,"air"),new Block(-967,91,675,"copper_ore")));
  final String key,source;final int realm;final double mx,my,mz,x,y,z,radius;final List<Block> shape;
  Site(String key,int realm,double mx,double my,double mz,double x,double y,double z,double radius,String source,List<Block> shape){this.key=key;this.realm=realm;this.mx=mx;this.my=my;this.mz=mz;this.x=x;this.y=y;this.z=z;this.radius=radius;this.source=source;this.shape=List.copyOf(shape);}
 }
 record Seat(UUID owner,UUID world,UUID session,UUID serial,String nativeToolDigest){}
 record Observation(UUID event,UUID owner,UUID world,UUID session,String stage,String site,UUID marker,UUID serial,long tick,String sourceSha){}
 interface Host{
  /** Exact registered independent native marker identity, current signed map/source and owner's durable issued tool. */
  Seat independentSeat(class_3218 w,class_3222 p,class_8150 marker,Site site,String stage);
  default boolean providerVerified(class_3218 w,String geometry,String provider){return false;}
  boolean exactMarkerCount(class_3218 w,class_8150 marker,Site site);
 }
 private final Host host;private final Field connection,attack;private final Method time;private final String geometry;
 private NativeGatherCallback(Host h,Field c,Field a,Method t,String geometry){host=h;connection=c;attack=a;time=t;this.geometry=geometry;}
 static NativeGatherCallback explicitReview(boolean enabled,Host host)throws ReflectiveOperationException{
  return selected(enabled,host,WorkshopNativeProjection.PHYSICAL_STAGE);
 }
 static NativeGatherCallback explicitPhysicalHostsReview(boolean enabled,Host host)throws ReflectiveOperationException{return selected(enabled,host,PHYSICAL_HOSTS);}
 private static NativeGatherCallback selected(boolean enabled,Host host,String geometry)throws ReflectiveOperationException{
  if(!enabled)return new NativeGatherCallback(null,null,null,null,geometry);Objects.requireNonNull(host);
  var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");
  if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||!c.trySetAccessible()||!a.trySetAccessible())throw new IllegalStateException("native attack ABI");return new NativeGatherCallback(host,c,a,t,geometry);
 }
 static boolean close(double dx,double dy,double dz,double r){double d=dx*dx+dy*dy+dz*dz;return Double.isFinite(d)&&d<=r*r;}
 static boolean siteShape(class_3218 w,Site site){for(Block b:site.shape)if(!w.method_8398().method_12123(b.x>>4,b.z>>4)||!class_7923.field_41175.method_10221(w.method_8320(new class_2338(b.x,b.y,b.z)).method_26204()).toString().equals("minecraft:"+b.material))return false;return true;}
 static UUID event(UUID owner,UUID marker,Site site,long tick){return event(owner,marker,site,tick,WorkshopNativeProjection.PHYSICAL_STAGE);}
 static UUID event(UUID owner,UUID marker,Site site,long tick,String stage){return UUID.nameUUIDFromBytes(("origins/current-native-gather/1/"+stage+"/"+owner+"/"+marker+"/"+site.key+"/"+tick).getBytes(StandardCharsets.US_ASCII));}
 static int score(class_3218 w,class_9015 p,String k){var board=w.method_8503().method_3845();var o=board.method_1170(k);if(o==null)return Integer.MIN_VALUE;var v=board.method_55430(p,o);return v==null?Integer.MIN_VALUE:v.method_55397();}
 Observation observe(class_3218 w,class_3222 p,class_8150 marker,Site site){
  if(host==null||w==null||p==null||marker==null||site==null||!geometry.equals(PHYSICAL_HOSTS))return null; // current 31db has no approved marker provider
  try{
   var server=w.method_8503();if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)||p.method_37908()!=w||marker.method_37908()!=w||server.method_3760().method_14602(p.method_5667())!=p||w.method_14190(marker.method_5667())!=marker||!p.method_5805()||!p.method_24828()||!marker.method_5805()||p.field_13974.method_14257().method_8379()!=2)return null;
   var h=p.field_13987;if(h==null||h.method_32311()!=p)return null;var peer=(class_2535)connection.get(h);
   if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress address)||address.getAddress()==null)return null;
   var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())||!server.method_3760().method_14614()||!server.method_3760().method_14587(profile)||server.method_3760().method_14569(profile))return null;
   long tick=w.method_8510();Object nativeAttack=attack.get(marker);if(tick<0||tick>Long.MAX_VALUE-701||marker.method_49107()!=p||nativeAttack==null||!Long.valueOf(tick).equals(time.invoke(nativeAttack)))return null;
   if(!marker.method_5752().contains("owng."+site.key)||!close(marker.method_23317()-site.mx,marker.method_23318()-site.my,marker.method_23321()-site.mz,.04)||!close(p.method_23317()-site.x,p.method_23318()-site.y,p.method_23321()-site.z,site.radius)||!close(p.method_23317()-marker.method_23317(),p.method_23320()-marker.method_23318()-.48,p.method_23321()-marker.method_23321(),2.75)||!p.method_6057(marker)||!siteShape(w,site)||!host.exactMarkerCount(w,marker,site))return null;
   int safe=score(w,p,"owz_entry_safe");if(safe==Integer.MIN_VALUE||safe>0||score(w,p,"owz_realm")!=site.realm||score(w,p,site.realm==1?"owze_id":"owrh_id")<=0)return null;
   // Do not allow legacy paid node writers while this candidate observes.
   for(String k:List.of("owxft_gate","owxb_gate"))if(score(w,class_9015.method_55422("#armed"),k)!=0)return null;
   if(score(w,class_9015.method_55422("#armed"),"owng_gate")!=1||score(w,class_9015.method_55422("#native_host"),"owng_host")!=1||!host.providerVerified(w,geometry,MARKER_PROVIDER))return null;
   int state=score(w,class_9015.method_55422("#"+site.key),"owng_state");if(state<1||state>2)return null;
   var seat=host.independentSeat(w,p,marker,site,geometry);
   if(seat==null||!seat.owner.equals(p.method_5667())||!WorkshopNativeProjection.uuid(seat.world)||!WorkshopNativeProjection.uuid(seat.session)||!WorkshopNativeProjection.uuid(seat.serial)||!FieldUseNativeProjection.mainTool(p.method_31548().method_5438(p.method_31548().field_7545),w.method_30349(),site.realm==1?"frostiron_brace":"cistern_fitting",seat.nativeToolDigest))return null;
   return new Observation(event(seat.owner,marker.method_5667(),site,tick,geometry),seat.owner,seat.world,seat.session,geometry,site.key,marker.method_5667(),seat.serial,tick,site.source);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
 }
}
