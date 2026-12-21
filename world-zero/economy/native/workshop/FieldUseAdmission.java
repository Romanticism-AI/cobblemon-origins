package origins.workshop;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8609;
import net.minecraft.class_9015;
/** Separate exact current field ingress. A field lease cannot masquerade as a paid craft lease. */
final class FieldUseAdmission{
 record Seat(UUID owner,UUID world,UUID session,long tick,long revision,int leaves,WorkshopAdmission.Realm realm,String key,int grade){}
 record Lease(UUID token,UUID nonce,Seat seat,long expires,Set<WorkshopAdmission.Barrier> covered,WorkshopAdmission.Phase phase){Lease{covered=Set.copyOf(covered);}}
 interface Host{
  /** Verify independently accepted native field trigger, exact installed 31db input bridge and all relevant field/repair/gather writers OFF or exclusive; verify exact issued tool custody, not mere score. */
  Seat independentFieldRequest(class_3218 w,class_3222 p,String stage,String input,UUID nonce,String key,int grade);
  Lease acquire(Seat seat,UUID nonce,long expires,Set<WorkshopAdmission.Barrier> required);
  Lease current(UUID token);
 }
 private final Host host;private final Field connection;
 private FieldUseAdmission(Host host,Field connection){this.host=host;this.connection=connection;}
 static FieldUseAdmission explicitReview(boolean enabled,Host h)throws ReflectiveOperationException{
  if(!enabled)return new FieldUseAdmission(null,null);Objects.requireNonNull(h);var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())throw new IllegalStateException("native peer ABI absent");return new FieldUseAdmission(h,f);
 }
 static boolean stormfernServiceNear(double x,double y,double z){return NativeGatherCallback.close(x-672.5,y-79,z-290.5,1.25);}
 static int code(String key,int q){if(q<1||q>3||key==null)return 0;return switch(key){case "frostiron_brace"->70+q;case "reedlock_poultice"->80+q;case "cistern_fitting"->90+q;default->0;};}
 private static int score(class_3218 w,class_9015 p,String n){var board=w.method_8503().method_3845();var o=board.method_1170(n);if(o==null)return Integer.MIN_VALUE;var s=board.method_55430(p,o);return s==null?Integer.MIN_VALUE:s.method_55397();}
 static boolean valid(Seat s){return s!=null&&WorkshopNativeProjection.uuid(s.owner)&&WorkshopNativeProjection.uuid(s.world)&&WorkshopNativeProjection.uuid(s.session)&&s.tick>=0&&s.tick<=Long.MAX_VALUE-100&&s.revision>=0&&s.leaves>=0&&s.realm==WorkshopAdmission.realm(s.key)&&code(s.key,s.grade)>0;}
 private Seat checked(class_3218 w,class_3222 p,UUID nonce,String key,int grade)throws IllegalAccessException{
  if(host==null||w==null||p==null||code(key,grade)==0)return null;var realm=WorkshopAdmission.realm(key);var s=w.method_8503();
  if(!(s instanceof class_3176)||!s.method_18854()||!s.method_3828()||!s.method_3860()||s.method_3724()||!s.method_43500()||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)||p.method_37908()!=w||p.method_31481()||!p.method_5805()||!p.method_24828()||s.method_3760().method_14602(p.method_5667())!=p||p.field_13974.method_14257().method_8379()!=2||!WorkshopAdmission.exactCourt(w,realm))return null;
  var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;var peer=(class_2535)connection.get(handler);
  if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress addr)||addr.getAddress()==null)return null;
  var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())||!s.method_3760().method_14614()||!s.method_3760().method_14587(profile)||s.method_3760().method_14569(profile))return null;
  for(var r:WorkshopAdmission.Realm.values())if(score(w,class_9015.method_55422("#"+r.key),"owrp_gate")!=0)return null;
  int safe=score(w,p,"owz_entry_safe"),leaves=score(w,p,"owfn_leave"),id=score(w,p,realm==WorkshopAdmission.Realm.ARTICUNO?"owze_id":"owrh_id"),stamp=score(w,p,"owfn_p_tick");long tick=w.method_8510();
  if(safe==Integer.MIN_VALUE||safe>0||leaves<0||id<=0||stamp<0||tick<stamp||tick-stamp>1||score(w,p,"owz_realm")!=realm.id||score(w,p,"owfn_pending")!=code(key,grade)||score(w,p,"owfn_profile")!=id||score(w,p,"owfn_p_realm")!=realm.id||score(w,p,"owfn_p_leave")!=leaves||score(w,class_9015.method_55422("#armed"),"owca_gate")!=1||score(w,class_9015.method_55422("#armed"),"owfn_gate")!=1||score(w,class_9015.method_55422("#native_host"),"owfn_host")!=1)return null;
  // Native wear, not legacy scoreboard wear, determines residual mode;
  // the independently authenticated host and final mutation must prove signed bench for that mode.
  var seat=host.independentFieldRequest(w,p,WorkshopAdmission.PHYSICAL_MAP,WorkshopAdmission.PHYSICAL_INPUT,nonce,key,grade);
  return valid(seat)&&seat.owner.equals(p.method_5667())&&seat.tick==tick&&seat.leaves==leaves&&seat.realm==realm&&seat.key.equals(key)&&seat.grade==grade?seat:null;
 }
 static boolean match(Lease l,Seat s,UUID nonce,WorkshopAdmission.Phase phase){return valid(s)&&l!=null&&WorkshopNativeProjection.uuid(l.token)&&WorkshopNativeProjection.uuid(nonce)&&nonce.equals(l.nonce)&&s.equals(l.seat)&&l.expires==s.tick+40&&l.covered.equals(WorkshopAdmission.ALL)&&l.phase==phase;}
 Lease admit(class_3218 w,class_3222 p,UUID nonce,String key,int grade){
  if(!WorkshopNativeProjection.uuid(nonce))return null;
  try{var s=checked(w,p,nonce,key,grade);if(s==null)return null;var l=host.acquire(s,nonce,s.tick+40,WorkshopAdmission.ALL);return match(l,s,nonce,WorkshopAdmission.Phase.PREPARED)&&l.equals(host.current(l.token))&&s.equals(checked(w,p,nonce,key,grade))?l:null;}
  catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
 }
 static boolean permits(Lease l,FieldUseNativeProjection.Plan p,Seat now){
  if(l==null||!FieldUseNativeProjection.valid(p)||!valid(now)||!match(l,l.seat,p.nonce(),WorkshopAdmission.Phase.STARTED))return false;
  var s=l.seat;return s.owner.equals(p.owner())&&s.key.equals(p.key())&&s.grade==p.grade()&&s.tick==p.tick()&&now.owner.equals(s.owner)&&now.world.equals(s.world)&&now.session.equals(s.session)&&now.realm==s.realm&&now.revision==s.revision&&now.leaves==s.leaves&&now.key.equals(s.key)&&now.grade==s.grade&&now.tick>=s.tick&&now.tick<=l.expires;
 }
 static boolean mayRelease(Lease l,boolean started,boolean settled){return l!=null&&l.covered.equals(WorkshopAdmission.ALL)&&(l.phase==WorkshopAdmission.Phase.PREPARED&&!started||l.phase==WorkshopAdmission.Phase.SETTLED&&started&&settled);}
}
