package origins.lockbank;
import java.lang.reflect.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.GsonBuilder;
import net.minecraft.*;
/** New native-only exact Lockbank direct-hit and paid custody observer. No old score authority. OFF. */
final class Stage33LockbankNativeObserver{
 static final String GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e",PROVIDER="53af1df2de6c00f7a58a43f54f3c2522ce0c12c64e9c1ee9870f30cd8857250b",SCHEMA="origins/stage33-native-lockbank-hit/1";
 private static final String ACTIVE_RUNTIME=null;
 record Seat(UUID owner,UUID world,UUID deployment,UUID session,UUID marker,UUID toolSerial,String paidToolProof,String earnedDiscoveryProof,String practicalProof,int level,long tick,int leaveCount,String runtime){}
 interface Host{
  Seat independentlyAuthenticatedCurrent(class_3218 w,class_3222 p,class_8150 marker);
  boolean exactNativeMarkerOnlyProvider(class_3218 w,String geometry,String pack,Seat seat);
  boolean actualPaidToolAndPractical(class_3218 w,class_3222 p,LockbankNativeRead.Pick pick,Seat seat);
 }
 static final class Observation{
  private final Seat seat;private final UUID event;private final int selected,uses;private final String toolDigest;
  private Observation(Seat s,int selected,int uses,String toolDigest){seat=s;this.selected=selected;this.uses=uses;this.toolDigest=toolDigest;event=UUID.nameUUIDFromBytes(("origins/stage33-lockbank-hit/1/"+GEOMETRY+"/"+s.owner+"/"+s.marker+"/"+s.toolSerial+"/"+s.tick).getBytes(StandardCharsets.US_ASCII));}
  byte[] canonical(){var m=new TreeMap<String,Object>();m.put("schema",SCHEMA);m.put("geometry",GEOMETRY);m.put("provider",PROVIDER);m.put("owner",seat.owner.toString());m.put("world",seat.world.toString());m.put("deployment",seat.deployment.toString());m.put("session",seat.session.toString());m.put("marker",seat.marker.toString());m.put("serial",seat.toolSerial.toString());m.put("event",event.toString());m.put("tick",seat.tick);m.put("leave_count",seat.leaveCount);m.put("level",seat.level);m.put("selected",selected);m.put("uses",uses);m.put("tool_digest",toolDigest);m.put("paid_tool_proof",seat.paidToolProof);m.put("earned_discovery_proof",seat.earnedDiscoveryProof);m.put("practical_proof",seat.practicalProof);return new GsonBuilder().disableHtmlEscaping().create().toJson(m).getBytes(StandardCharsets.US_ASCII);}
  byte[] seal(byte[] key)throws Exception{if(key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalArgumentException("independent Lockbank native hit key");var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));mac.update((SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));return mac.doFinal(canonical());}
 }
 private final Host host;private final Field connection,attack;private final Method hitTick,hitOwner;
 private Stage33LockbankNativeObserver(Host h,Field c,Field a,Method t,Method o){host=h;connection=c;attack=a;hitTick=t;hitOwner=o;}
 static Stage33LockbankNativeObserver explicitReview(boolean enabled,Host h)throws ReflectiveOperationException{if(!enabled)return new Stage33LockbankNativeObserver(null,null,null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved active Stage33 Lockbank native harvest");if(h==null)throw new IllegalArgumentException("independent exact native Lockbank source");var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");var o=a.getType().getDeclaredMethod("comp_1284");if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||o.getReturnType()!=UUID.class||!c.trySetAccessible()||!a.trySetAccessible())throw new IllegalStateException("native direct hit ABI");return new Stage33LockbankNativeObserver(h,c,a,t,o);}
 static boolean uuid(UUID u){return u!=null&&(u.getMostSignificantBits()!=0||u.getLeastSignificantBits()!=0);}
 static boolean sh(String s){return s!=null&&s.matches("[0-9a-f]{64}")&&!s.equals("0".repeat(64));}
 private static int score(class_3218 w,class_9015 p,String k){var b=w.method_8503().method_3845();var o=b.method_1170(k);if(o==null)return Integer.MIN_VALUE;var r=b.method_55430(p,o);return r==null?Integer.MIN_VALUE:r.method_55397();}
 static boolean close(double dx,double dy,double dz,double radius){double d=dx*dx+dy*dy+dz*dz;return Double.isFinite(d)&&d<=radius*radius;}
 private static boolean block(class_3218 w,int x,int y,int z,String key){return w.method_8398().method_12123(x>>4,z>>4)&&("minecraft:"+key).equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(x,y,z)).method_26204()).toString());}
 static boolean shape(class_3218 w){return block(w,1397,66,318,"clay")&&block(w,1398,66,318,"andesite")&&block(w,1398,67,318,"air")&&block(w,1398,68,318,"air")&&block(w,1397,67,318,"air");}
 static String digest(class_1799 s,class_5455 reg){try{var tag=class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),s.method_46651(1)).getOrThrow();return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(("origins/iceglass-native-unit/1\n"+tag.toString()).getBytes(StandardCharsets.UTF_8)));}catch(Exception|LinkageError refusal){return null;}}
 Observation observe(class_3218 w,class_3222 p,class_8150 m){
  if(host==null||w==null||p==null||m==null)return null;
  try{var server=w.method_8503();if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||m.method_37908()!=w||server.method_3760().method_14602(p.method_5667())!=p||w.method_14190(m.method_5667())!=m||!p.method_5805()||!p.method_24828()||!m.method_5805()||p.field_13974.method_14257().method_8379()!=2)return null;
   var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;var peer=(class_2535)connection.get(handler);if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress addr)||addr.getAddress()==null)return null;var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())||!server.method_3760().method_14614()||!server.method_3760().method_14587(profile)||server.method_3760().method_14569(profile))return null;
   long tick=w.method_8510();Object hit=attack.get(m);if(tick<0||tick>Long.MAX_VALUE-650||m.method_49107()!=p||hit==null||!Long.valueOf(tick).equals(hitTick.invoke(hit))||!p.method_5667().equals(hitOwner.invoke(hit)))return null;
   if(score(w,p,"owz_realm")!=2||score(w,p,"owpa_home")!=2||score(w,p,"owz_entry_safe")!=0||score(w,class_9015.method_55422("#armed"),"owln_gate")!=1||score(w,class_9015.method_55422("#native_host"),"owln_host")!=1||!shape(w)||!m.method_5752().contains("owln.lockbank")||!close(m.method_23317()-1398.13,m.method_23318()-67,m.method_23321()-318.5,.04)||Math.abs(m.method_17681()-.65f)>.01f||Math.abs(m.method_17682()-1.2f)>.01f||!close(p.method_23317()-1398.5,p.method_23318()-67,p.method_23321()-318.5,.79)||!p.method_6057(m))return null;
   var near=w.method_8390(class_8150.class,new class_238(1398.08,66.95,318.45,1398.18,67.05,318.55),e->e.method_5752().contains("owln.lockbank")&&close(e.method_23317()-1398.13,e.method_23318()-67,e.method_23321()-318.5,.04));if(near.size()!=1||near.getFirst()!=m)return null;
   var seat=host.independentlyAuthenticatedCurrent(w,p,m);if(seat==null||!seat.owner.equals(p.method_5667())||!seat.marker.equals(m.method_5667())||!Arrays.asList(seat.owner,seat.world,seat.deployment,seat.session,seat.marker,seat.toolSerial).stream().allMatch(Stage33LockbankNativeObserver::uuid)||new HashSet<>(List.of(seat.owner,seat.world,seat.deployment,seat.session,seat.marker,seat.toolSerial)).size()!=6||seat.tick!=tick||seat.level<3||seat.level>10||seat.level!=score(w,p,"owzp_lv")||seat.leaveCount<0||seat.leaveCount!=score(w,p,"owrp_leaves")||!Arrays.asList(seat.paidToolProof,seat.earnedDiscoveryProof,seat.practicalProof).stream().allMatch(Stage33LockbankNativeObserver::sh)||!ACTIVE_RUNTIME.equals(seat.runtime)||!host.exactNativeMarkerOnlyProvider(w,GEOMETRY,PROVIDER,seat))return null;
   var inventory=p.method_31548();int selected=inventory.field_7545;var stack=inventory.method_5438(selected);var pick=LockbankNativeRead.itemIdentity(stack,seat.owner);if(pick==null||!pick.serial().equals(seat.toolSerial)||pick.uses()<3||!LockbankNativeRead.uniqueInventorySerial(inventory::method_5438,pick)||!host.actualPaidToolAndPractical(w,p,pick,seat)||!seat.equals(host.independentlyAuthenticatedCurrent(w,p,m)))return null;
   String digest=digest(stack,w.method_30349());return sh(digest)?new Observation(seat,selected,pick.uses(),digest):null;
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refusal){return null;}
 }
}
