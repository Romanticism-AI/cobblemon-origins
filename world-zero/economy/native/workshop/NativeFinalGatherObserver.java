package origins.workshop;
import java.lang.reflect.*;
import java.net.InetSocketAddress;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8150;
import net.minecraft.class_8609;
import net.minecraft.class_9015;
/** Separate final geometry observer for exact six Frostpine/Blackglass native markers.
 * Existing 31db and 1c77 observers remain untouched. No approved active composition exists. */
final class NativeFinalGatherObserver{
 static final String GEOMETRY=FinalPhysicalStageScope.GEOMETRY;
 static final String PROVIDER="d2cec94dc312a0750f695fa4d57343a0220aaa96b5895781ca37861bf81b77cc";
 private static final String ACTIVE_RUNTIME=null;
 record Hit(UUID event,UUID owner,UUID world,UUID session,String stage,String alias,String pool,UUID marker,UUID serial,long tick,String source,int origin,int leaveCount){}
 interface Host{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p,NativeGatherCallback.Site site);
  boolean exactProviderAndNoLegacy(class_3218 w,String geometry,String provider,String activeRuntime,class_8150 marker,NativeGatherCallback.Site site);
  NativeGatherCallback.Seat independentSeat(class_3218 w,class_3222 p,class_8150 marker,NativeGatherCallback.Site site);
 }
 private final Host host;private final Field connection,attack;private final Method time;
 private NativeFinalGatherObserver(Host h,Field c,Field a,Method t){host=h;connection=c;attack=a;time=t;}
 static NativeFinalGatherObserver explicitReview(boolean enabled,Host h)throws ReflectiveOperationException{if(!enabled)return new NativeFinalGatherObserver(null,null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved final gather runtime");Objects.requireNonNull(h);var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||!c.trySetAccessible()||!a.trySetAccessible())throw new IllegalStateException("native attack ABI unavailable");return new NativeFinalGatherObserver(h,c,a,t);}
 static UUID event(UUID owner,UUID marker,NativeGatherCallback.Site site,long tick){return NativeGatherCallback.event(owner,marker,site,tick,GEOMETRY);}
 Hit observe(class_3218 w,class_3222 p,class_8150 m,NativeGatherCallback.Site site){if(host==null||w==null||p==null||m==null||site==null)return null;
  try{var server=w.method_8503();if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||m.method_37908()!=w||server.method_3760().method_14602(p.method_5667())!=p||w.method_14190(m.method_5667())!=m||!p.method_5805()||!p.method_24828()||!m.method_5805()||p.field_13974.method_14257().method_8379()!=2)return null;
   var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;var peer=(class_2535)connection.get(handler);if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress address)||address.getAddress()==null)return null;
   var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())||!server.method_3760().method_14614()||!server.method_3760().method_14587(profile)||server.method_3760().method_14569(profile))return null;
   long tick=w.method_8510();Object nativeHit=attack.get(m);if(tick<0||tick>Long.MAX_VALUE-701||m.method_49107()!=p||nativeHit==null||!Long.valueOf(tick).equals(time.invoke(nativeHit))||!m.method_5752().contains("owng."+site.key)||!NativeGatherCallback.close(m.method_23317()-site.mx,m.method_23318()-site.my,m.method_23321()-site.mz,.04)||!NativeGatherCallback.close(p.method_23317()-site.x,p.method_23318()-site.y,p.method_23321()-site.z,site.radius)||!NativeGatherCallback.close(p.method_23317()-m.method_23317(),p.method_23320()-m.method_23318()-.48,p.method_23321()-m.method_23321(),2.75)||!p.method_6057(m)||!NativeGatherCallback.siteShape(w,site))return null;
   if(NativeGatherCallback.score(w,p,"owz_entry_safe")!=0||NativeGatherCallback.score(w,p,"owz_realm")!=site.realm||NativeGatherCallback.score(w,p,site.realm==1?"owze_id":"owrh_id")<=0||!FinalGatherXpWriter.oldWritersOff(w)||NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owng_gate")!=1||NativeGatherCallback.score(w,class_9015.method_55422("#native_host"),"owng_host")!=1)return null;
   String active=host.independentlyActivatedRuntime(w,p,site);if(!FinalGatherXpWriter.activeNotOff(active)||!active.equals(ACTIVE_RUNTIME)||!host.exactProviderAndNoLegacy(w,GEOMETRY,PROVIDER,active,m,site))return null;int state=NativeGatherCallback.score(w,class_9015.method_55422("#"+site.key),"owng_state");if(state<1||state>2)return null;var seat=host.independentSeat(w,p,m,site);if(seat==null||!seat.owner().equals(p.method_5667())||!WorkshopNativeProjection.uuid(seat.world())||!WorkshopNativeProjection.uuid(seat.session())||!WorkshopNativeProjection.uuid(seat.serial())||!FieldUseNativeProjection.mainTool(p.method_31548().method_5438(p.method_31548().field_7545),w.method_30349(),site.realm==1?"frostiron_brace":"cistern_fitting",seat.nativeToolDigest()))return null;
   return new Hit(event(seat.owner(),m.method_5667(),site,tick),seat.owner(),seat.world(),seat.session(),GEOMETRY,site.key,site.key,m.method_5667(),seat.serial(),tick,site.source,1,0);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refusal){return null;}
 }
}
