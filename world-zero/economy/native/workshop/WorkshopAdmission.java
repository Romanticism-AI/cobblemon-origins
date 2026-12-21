package origins.workshop;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/** Closed native admission boundary; exact geometry and independent fence. */
final class WorkshopAdmission {
 static final String MAP=WorkshopNativeProjection.LEGACY_STAGE;
 static final String PHYSICAL_MAP=WorkshopNativeProjection.PHYSICAL_STAGE;
 static final String PHYSICAL_INPUT="c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6";
 static final String WORKSHOP="b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630";
 enum Realm{
 ARTICUNO(1,"articuno",-1176,115,-502,"polished_andesite",-1175.5,116,-501.5),
 ZAPDOS(2,"zapdos",672,78,290,"andesite",672.5,79,290.5),
 MOLTRES(3,"moltres",-896,103,673,"polished_tuff",-895.5,104,673.5);
 final int id,x,y,z;final String key,block;final double sx,sy,sz;
 Realm(int id,String key,int x,int y,int z,String block,double sx,double sy,double sz){this.id=id;this.key=key;this.x=x;this.y=y;this.z=z;this.block=block;this.sx=sx;this.sy=sy;this.sz=sz;}
 }
 enum Barrier {MOVEMENT,ATTACK,INTERACT,INVENTORY_CLICK,SWAP_DROP,CRAFT,DEATH,DAMAGE,DIMENSION,DISCONNECT,SAVE,COMMAND,EXTERNAL_MOD_MUTATION,WORKSHOP_PROGRESS,OTHER_ECONOMY_WRITER}
 static final Set<Barrier> ALL=Set.of(Barrier.values());
 enum Phase{PREPARED,STARTED,QUARANTINED,SETTLED}
 record Seat(UUID owner,UUID world,UUID session,long tick,long revision,Realm realm,int leaves,String geometry){
  Seat(UUID owner,UUID world,UUID session,long tick,long revision,Realm realm,int leaves){this(owner,world,session,tick,revision,realm,leaves,MAP);}
 }
 record Lease(UUID token,UUID nonce,Seat seat,long expires,Set<Barrier> covered,Phase phase){Lease{covered=Set.copyOf(covered);}}
 interface Host {
  /** Prove actual signed stage, authenticated session, stale request refusal, distinct native paid route, no enabled old paid writer or legacy progress authority. A command return code is not proof of eligibility. */
  Seat independentlyVerified(class_3218 world,class_3222 player,Realm realm,String map,String workshop,UUID nonce,String recipe,int grade);
  default boolean requestBridgeVerified(class_3218 w,class_3222 p,String geometry,String input,UUID nonce,String recipe,int grade){return false;}
  Lease acquireExclusive(Seat seat,UUID nonce,long expires,Set<Barrier> required);
  Lease current(UUID token);
 }
 private final Host host;private final Field connection;private final String geometry;
 private WorkshopAdmission(Host host,Field connection,String geometry){this.host=host;this.connection=connection;this.geometry=geometry;}
 static WorkshopAdmission explicitReview(boolean enabled,Host host)throws ReflectiveOperationException{
  return select(enabled,host,MAP);
 }
 static WorkshopAdmission explicitPhysicalShelfReview(boolean enabled,Host host)throws ReflectiveOperationException{return select(enabled,host,PHYSICAL_MAP);}
 private static WorkshopAdmission select(boolean enabled,Host host,String geometry)throws ReflectiveOperationException{
  if(!enabled)return new WorkshopAdmission(null,null,geometry);Objects.requireNonNull(host);
  var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())throw new IllegalStateException("native peer ABI absent");
  return new WorkshopAdmission(host,f,geometry);
 }
 static Realm realm(String key){return switch(key){case "frostiron_brace"->Realm.ARTICUNO;case "stormfern_wrap","reedlock_poultice"->Realm.ZAPDOS;case "blackglass_rivet","cistern_fitting"->Realm.MOLTRES;default->null;};}
 static int paidCode(String key,int grade){if(grade<1||grade>3||key==null)return 0;return switch(key){case "frostiron_brace"->10+grade;case "stormfern_wrap"->20+grade;case "reedlock_poultice"->30+grade;case "blackglass_rivet"->40+grade;case "cistern_fitting"->50+grade;default->0;};}
 static boolean near(Realm r,double x,double y,double z){double dx=x-r.sx,dy=y-r.sy,dz=z-r.sz,d=dx*dx+dy*dy+dz*dz;return Double.isFinite(d)&&d<=9;}
 private static int score(class_3218 w,class_9015 p,String k){var board=w.method_8503().method_3845();var o=board.method_1170(k);if(o==null)return Integer.MIN_VALUE;var row=board.method_55430(p,o);return row==null?Integer.MIN_VALUE:row.method_55397();}
 private static boolean block(class_3218 w,int x,int y,int z,String k){return w.method_8398().method_12123(x>>4,z>>4)&&("minecraft:"+k).equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(x,y,z)).method_26204()).toString());}
 static boolean exactCourt(class_3218 w,Realm r){for(int x=r.x-1;x<=r.x+1;x++)for(int z=r.z-1;z<=r.z+1;z++)if(!block(w,x,r.y,z,r.block)||!block(w,x,r.y+1,z,"air")||!block(w,x,r.y+2,z,"air"))return false;return true;}
 static boolean valid(Seat s){return s!=null&&WorkshopNativeProjection.uuid(s.owner)&&WorkshopNativeProjection.uuid(s.world)&&WorkshopNativeProjection.uuid(s.session)&&s.tick>=0&&s.tick<=Long.MAX_VALUE-40&&s.revision>=0&&s.realm!=null&&s.leaves>=0&&(MAP.equals(s.geometry)||PHYSICAL_MAP.equals(s.geometry));}
 private Seat checked(class_3218 w,class_3222 p,UUID nonce,String recipe,int grade)throws IllegalAccessException{
  Realm r=recipe==null?null:realm(recipe);if(host==null||w==null||p==null||r==null||grade<1||grade>3)return null;
  var s=w.method_8503();
  if(!(s instanceof class_3176)||!s.method_18854()||!s.method_3828()||!s.method_3860()||s.method_3724()||!s.method_43500()||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)||p.method_37908()!=w||p.method_31481()||!p.method_5805()||!p.method_24828()||s.method_3760().method_14602(p.method_5667())!=p||p.field_13974.method_14257().method_8379()!=2)return null;
  var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;
  var peer=(class_2535)connection.get(handler);
  if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress address)||address.getAddress()==null)return null;
  var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())||!s.method_3760().method_14614()||!s.method_3760().method_14587(profile)||s.method_3760().method_14569(profile))return null;
  if(!near(r,p.method_23317(),p.method_23318(),p.method_23321())||!exactCourt(w,r))return null;
  int safe=score(w,p,"owz_entry_safe"),leaves=score(w,p,geometry.equals(PHYSICAL_MAP)?"owfn_leave":"owrp_leaves");if(score(w,p,"owz_realm")!=r.id||safe==Integer.MIN_VALUE||safe>0||leaves<0||score(w,class_9015.method_55422("#armed"),"owca_gate")!=1)return null;
  // Every old Workshop realm writer must be disabled; this alone is insufficient without independent host pack authority.
  for(Realm q:Realm.values())if(score(w,class_9015.method_55422("#"+q.key),"owrp_gate")!=0)return null;
  if(geometry.equals(PHYSICAL_MAP)){
   int id=score(w,p,r==Realm.ARTICUNO?"owze_id":"owrh_id"),stamp=score(w,p,"owfn_p_tick");long now=w.method_8510();
   if(id<=0||stamp<0||now<stamp||now-stamp>1||score(w,p,"owfn_pending")!=paidCode(recipe,grade)||score(w,p,"owfn_profile")!=id||score(w,p,"owfn_p_realm")!=r.id||score(w,p,"owfn_p_leave")!=leaves||score(w,class_9015.method_55422("#armed"),"owfn_gate")!=1||score(w,class_9015.method_55422("#native_host"),"owfn_host")!=1||!host.requestBridgeVerified(w,p,geometry,PHYSICAL_INPUT,nonce,recipe,grade))return null;
  }
  var seat=host.independentlyVerified(w,p,r,geometry,WORKSHOP,nonce,recipe,grade);
  return valid(seat)&&seat.owner.equals(p.method_5667())&&seat.realm==r&&seat.geometry.equals(geometry)&&seat.tick==w.method_8510()&&seat.leaves==leaves?seat:null;
 }
 static boolean matches(Lease l,Seat seat,UUID nonce,Phase phase){return valid(seat)&&l!=null&&WorkshopNativeProjection.uuid(l.token)&&WorkshopNativeProjection.uuid(nonce)&&nonce.equals(l.nonce)&&seat.equals(l.seat)&&l.expires==seat.tick+40&&l.covered.equals(ALL)&&l.phase==phase;}
 Lease admit(class_3218 w,class_3222 p,UUID nonce,String recipe,int grade){
  if(!WorkshopNativeProjection.uuid(nonce))return null;
  try{var seat=checked(w,p,nonce,recipe,grade);if(seat==null)return null;var lease=host.acquireExclusive(seat,nonce,seat.tick+40,ALL);if(!matches(lease,seat,nonce,Phase.PREPARED)||!lease.equals(host.current(lease.token)))return null;return seat.equals(checked(w,p,nonce,recipe,grade))?lease:null;}
  catch(ReflectiveOperationException|RuntimeException|LinkageError refusal){return null;}
 }
 static boolean permitsStarted(Lease l,WorkshopNativeProjection.Plan p,Seat current){
  if(l==null||!WorkshopNativeProjection.valid(p)||!valid(current)||!matches(l,l.seat,p.nonce(),Phase.STARTED))return false;
  var old=l.seat;return old.owner.equals(p.owner())&&old.world.equals(p.world())&&old.session.equals(p.session())&&old.revision==p.revision()&&old.realm==realm(p.recipe())&&old.geometry.equals(p.stage())&&current.geometry.equals(old.geometry)&&current.owner.equals(old.owner)&&current.world.equals(old.world)&&current.session.equals(old.session)&&current.realm==old.realm&&current.revision==old.revision&&current.leaves==old.leaves&&current.tick>=old.tick&&current.tick<=l.expires;
 }
 static boolean mayRelease(Lease l,boolean durableStarted,boolean independentSettledReceipt){return l!=null&&l.covered.equals(ALL)&&(l.phase==Phase.PREPARED&&!durableStarted||l.phase==Phase.SETTLED&&durableStarted&&independentSettledReceipt);}
}
