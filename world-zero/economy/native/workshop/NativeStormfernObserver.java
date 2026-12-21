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
/** Separate OFF source observer. Requires a future installed signed provider, not final 33 OFF seal. */
final class NativeStormfernObserver{
 static final String GEOMETRY=FinalPhysicalStageScope.GEOMETRY;
 private static final String ACTIVE_RUNTIME=null;
 static final String PROVIDER="bd72e57894c52d883f1a3345559f08d04226bfdab1a7034319033cea92e93876";
 record Block(int x,int y,int z,String material){}
 enum Site{
  REEDLOCK_BANK("reedlock_bank","stormfern_bank",1,944.17,71,570.5,944.5,71,570.5,0.79,"7958a5af5542fc8b1a00ab54d574339b8ba4b2fc763b1c7d4898e9dea4c002f7",List.of(new Block(943,69,570,"minecraft:tuff"),new Block(944,70,570,"minecraft:tuff"),new Block(944,71,570,"minecraft:air"),new Block(944,72,570,"minecraft:air"),new Block(943,72,570,"minecraft:air"),new Block(943,70,570,"minecraft:dirt"),new Block(943,71,570,"minecraft:fern"))),
  REEDLOCK_CLAY("reedlock_clay","stormfern_clay",1,928.83,71,580.5,928.5,71,580.5,0.79,"ff50f815b2619e552942c8c4978e830476f54f8902e7f1a64142a75c552fab57",List.of(new Block(929,69,580,"minecraft:clay"),new Block(928,70,580,"minecraft:clay"),new Block(928,71,580,"minecraft:air"),new Block(928,72,580,"minecraft:air"),new Block(929,72,580,"minecraft:air"),new Block(929,70,580,"minecraft:dirt"),new Block(929,71,580,"minecraft:fern"))),
  REEDLOCK_SHELF("reedlock_shelf","stormfern_shelf",1,923.5,70,568.17,923.5,70,568.5,0.79,"42592c1f2c58169b1b643404febaa6b1088d56abebebe597bd2bf30616a0b89f",List.of(new Block(923,68,567,"minecraft:tuff"),new Block(923,69,568,"minecraft:tuff"),new Block(923,70,568,"minecraft:air"),new Block(923,71,568,"minecraft:air"),new Block(923,71,567,"minecraft:air"),new Block(923,69,567,"minecraft:dirt"),new Block(923,70,567,"minecraft:fern"))),
  WINDFOLD_BANK("windfold_bank","stormfern_bank",2,2500.5,111,-959.5,2502.5,110,-960.5,0.30,"7958a5af5542fc8b1a00ab54d574339b8ba4b2fc763b1c7d4898e9dea4c002f7",List.of(new Block(2502,109,-961,"minecraft:andesite"),new Block(2502,110,-961,"minecraft:air"),new Block(2502,111,-961,"minecraft:air"),new Block(2500,110,-960,"minecraft:moss_block"),new Block(2500,111,-960,"minecraft:fern"))),
  WINDFOLD_CLAY("windfold_clay","stormfern_clay",2,2538.5,103,-969.5,2538.5,103,-967.5,0.30,"ff50f815b2619e552942c8c4978e830476f54f8902e7f1a64142a75c552fab57",List.of(new Block(2538,102,-968,"minecraft:moss_block"),new Block(2538,103,-968,"minecraft:air"),new Block(2538,104,-968,"minecraft:air"),new Block(2538,102,-970,"minecraft:moss_block"),new Block(2538,103,-970,"minecraft:fern"))),
  WINDFOLD_SHELF("windfold_shelf","stormfern_shelf",2,2564.5,98,-954.5,2563.5,98,-952.5,0.30,"42592c1f2c58169b1b643404febaa6b1088d56abebebe597bd2bf30616a0b89f",List.of(new Block(2563,97,-953,"minecraft:moss_block"),new Block(2563,98,-953,"minecraft:air"),new Block(2563,99,-953,"minecraft:air"),new Block(2564,97,-955,"minecraft:moss_block"),new Block(2564,98,-955,"minecraft:fern")));
  final String alias,pool,source;final int origin;final double mx,my,mz,x,y,z,radius;final List<Block> shape;
  Site(String alias,String pool,int origin,double mx,double my,double mz,double x,double y,double z,double radius,String source,List<Block> shape){this.alias=alias;this.pool=pool;this.origin=origin;this.mx=mx;this.my=my;this.mz=mz;this.x=x;this.y=y;this.z=z;this.radius=radius;this.source=source;this.shape=List.copyOf(shape);}
 }
 record Seat(UUID owner,UUID world,UUID session,UUID serial,String toolDigest,int leaveCount){}
 record Hit(UUID event,UUID owner,UUID world,UUID session,String stage,String alias,String site,UUID marker,UUID serial,long tick,String sourceSha,int origin,int leaveCount){}
 interface Host{
  /** Future explicit reviewed activation/custody, cannot reuse OFF 33 scope or old Windfold writer. */
  boolean independentlyActiveProvider(class_3218 world,String geometry,String provider);
  boolean exactMarkerAndNoLegacyAlias(class_3218 world,class_8150 marker,Site site);
  Seat independentSeat(class_3218 world,class_3222 owner,class_8150 marker,Site site);
 }
 private final Host host;private final Field conn,attack;private final Method attackTick;
 private NativeStormfernObserver(Host host,Field conn,Field attack,Method tick){this.host=host;this.conn=conn;this.attack=attack;this.attackTick=tick;}
 static NativeStormfernObserver explicitReview(boolean enabled,Host host)throws ReflectiveOperationException{
  if(!enabled)return new NativeStormfernObserver(null,null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved final Stormfern runtime");Objects.requireNonNull(host);var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||!c.trySetAccessible()||!a.trySetAccessible())throw new IllegalStateException("native attack ABI");return new NativeStormfernObserver(host,c,a,t);
 }
 static UUID event(UUID owner,UUID marker,Site s,long tick){return UUID.nameUUIDFromBytes(("origins/current-native-gather/1/"+GEOMETRY+"/"+owner+"/"+marker+"/"+s.pool+"/"+tick).getBytes(StandardCharsets.US_ASCII));}
 static boolean shape(class_3218 w,Site s){for(Block b:s.shape){var c=w.method_14178().method_21730(b.x>>4,b.z>>4);if(c==null||!b.material.equals(class_7923.field_41175.method_10221(c.method_8320(new class_2338(b.x,b.y,b.z)).method_26204()).toString()))return false;}return true;}
 static int score(class_3218 w,class_9015 who,String key){var board=w.method_8503().method_3845();var o=board.method_1170(key);if(o==null)return Integer.MIN_VALUE;var v=board.method_55430(who,o);return v==null?Integer.MIN_VALUE:v.method_55397();}
 Hit observe(class_3218 w,class_3222 p,class_8150 m,Site site){if(host==null||w==null||p==null||m==null||site==null)return null;
  try{var server=w.method_8503();if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||m.method_37908()!=w||server.method_3760().method_14602(p.method_5667())!=p||w.method_14190(m.method_5667())!=m||!p.method_5805()||!p.method_24828()||!m.method_5805()||p.field_13974.method_14257().method_8379()!=2)return null;
   var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;var peer=(class_2535)conn.get(handler);if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress address)||address.getAddress()==null)return null;
   var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())||!server.method_3760().method_14614()||!server.method_3760().method_14587(profile)||server.method_3760().method_14569(profile))return null;
   long now=w.method_8510();Object hit=attack.get(m);if(now<0||now>Long.MAX_VALUE-501||m.method_49107()!=p||hit==null||!Long.valueOf(now).equals(attackTick.invoke(hit))||!m.method_5752().contains("owsn."+site.alias)||!NativeGatherCallback.close(m.method_23317()-site.mx,m.method_23318()-site.my,m.method_23321()-site.mz,.04)||!NativeGatherCallback.close(p.method_23317()-site.x,p.method_23318()-site.y,p.method_23321()-site.z,site.radius)||!NativeGatherCallback.close(p.method_23317()-m.method_23317(),p.method_23320()-m.method_23318()-.48,p.method_23321()-m.method_23321(),2.75)||!p.method_6057(m)||!shape(w,site)||!host.exactMarkerAndNoLegacyAlias(w,m,site))return null;
   if(score(w,p,"owz_entry_safe")!=0||score(w,p,"owz_realm")!=2||score(w,p,"owrh_id")<=0||score(w,class_9015.method_55422("#armed"),"owxsf_gate")!=0||score(w,class_9015.method_55422("#windfold"),"owwf_gate")!=0||score(w,class_9015.method_55422("#armed"),"owsn_gate")!=1||score(w,class_9015.method_55422("#native_host"),"owsn_host")!=1||!host.independentlyActiveProvider(w,GEOMETRY,PROVIDER))return null;
   int state=score(w,class_9015.method_55422("#"+site.pool),"owsn_state");if(state<1||state>2)return null;var seat=host.independentSeat(w,p,m,site);if(seat==null||!seat.owner.equals(p.method_5667())||!WorkshopNativeProjection.uuid(seat.world)||!WorkshopNativeProjection.uuid(seat.session)||!WorkshopNativeProjection.uuid(seat.serial)||seat.leaveCount<0||(site.origin==1&&seat.leaveCount!=0)||!FieldUseNativeProjection.mainTool(p.method_31548().method_5438(p.method_31548().field_7545),w.method_30349(),"stormfern_wrap",seat.toolDigest))return null;
   return new Hit(event(seat.owner,m.method_5667(),site,now),seat.owner,seat.world,seat.session,GEOMETRY,site.alias,site.pool,m.method_5667(),seat.serial,now,site.source,site.origin,seat.leaveCount);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refusal){return null;}
 }
}
