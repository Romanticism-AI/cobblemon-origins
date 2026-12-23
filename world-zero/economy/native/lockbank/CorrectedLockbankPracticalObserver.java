package origins.lockbank;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.GsonBuilder;
import net.minecraft.*;
import origins.qa.lifecycle.*;
import origins.huntxp.CorrectedCharacterTalentUnit;
/** Separate supervised native no-award practical; exact paid issuer + marker
 * evidence is required. Never interprets old scoreboard skill as earned. OFF. */
final class CorrectedLockbankPracticalObserver{
 static final String DOMAIN="origins/corrected-lockbank-supervised-practical/1";
 record Paid(CorrectedLockbankMarkerHost.Seat seat,byte[] seatTag,String markerProof,UUID serial,String issuerProof,String discovery,String source){Paid{seatTag=seatTag.clone();}@Override public byte[] seatTag(){return seatTag.clone();}@Override public boolean equals(Object o){return o instanceof Paid p&&seat.equals(p.seat)&&Arrays.equals(seatTag,p.seatTag)&&markerProof.equals(p.markerProof)&&serial.equals(p.serial)&&issuerProof.equals(p.issuerProof)&&discovery.equals(p.discovery)&&source.equals(p.source);}@Override public int hashCode(){return Objects.hash(seat,Arrays.hashCode(seatTag),markerProof,serial,issuerProof,discovery,source);}}
 interface Host{Paid exactReleasedIssuerAndMarker(class_3218 w,class_3222 p,class_8150 m);CorrectedLockbankMarkerHost markerHost();}
 record Wire(byte[] raw,byte[] tag){Wire{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 private final Host host;private final CorrectedNativeOwnerFence fence;private final CorrectedCharacterTalentUnit character;private final UUID boot;private final byte[] key;private final Field attack;private final Method hitTick,hitOwner;
 private CorrectedLockbankPracticalObserver(Host h,CorrectedNativeOwnerFence f,CorrectedCharacterTalentUnit c,UUID boot,byte[] key,Field a,Method t,Method o){host=h;fence=f;character=c;this.boot=boot;this.key=key.clone();attack=a;hitTick=t;hitOwner=o;}
 static CorrectedLockbankPracticalObserver candidate(boolean explicit,Host h,CorrectedNativeOwnerFence f,CorrectedCharacterTalentUnit c,UUID boot,byte[] key)throws ReflectiveOperationException{
  if(!explicit||h==null||f==null||c==null||boot==null||key==null||key.length!=32||Arrays.equals(key,new byte[32]))return null;var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");var o=a.getType().getDeclaredMethod("comp_1284");if(t.getReturnType()!=long.class||o.getReturnType()!=UUID.class||!a.trySetAccessible()||!t.trySetAccessible()||!o.trySetAccessible())return null;return new CorrectedLockbankPracticalObserver(h,f,c,boot,key,a,t,o);
 }
 static byte[] raw(CorrectedNativeOwnerFence.Scope sc,UUID owner,UUID session,UUID boot,UUID marker,UUID serial,String source,String markerProof,String paid,String discovery,long tick,int callback,int selected,String tool){
  var d=new TreeMap<String,Object>();d.put("schema",DOMAIN);d.put("owner",owner.toString());d.put("session",session.toString());d.put("world",sc.world().toString());d.put("deployment",sc.deployment().toString());d.put("boot",boot.toString());d.put("stage",sc.stage());d.put("geometry",sc.geometry());d.put("packset",sc.packset());d.put("runtime",sc.runtime());d.put("source",source);d.put("marker",marker.toString());d.put("markerProof",markerProof);d.put("serial",serial.toString());d.put("paidToolProof",paid);d.put("discovery",discovery);d.put("event",UUID.nameUUIDFromBytes((DOMAIN+"/"+sc.stage()+"/"+sc.geometry()+"/"+owner+"/"+marker+"/"+serial+"/"+tick).getBytes(StandardCharsets.US_ASCII)).toString());d.put("tick",tick);d.put("callback",callback);d.put("selected",selected);d.put("toolDigest",tool);return new GsonBuilder().disableHtmlEscaping().create().toJson(d).getBytes(StandardCharsets.US_ASCII);
 }
 static byte[] sign(byte[] raw,byte[] key)throws Exception{var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return mac.doFinal(raw);}
 Wire observe(class_3218 w,class_3222 p,class_8150 m){
  try{if(w==null||p==null||m==null||!w.method_8503().method_18854()||!fence.accepts(w.method_8503(),fence.scope())||fence.frozen(p.method_5667())||!CorrectedLiveOwnerFenceHost.authenticatedNative(w.method_8503(),w,p)||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!CorrectedLockbankNativeObserver.shape(w)||!CorrectedLockbankMarkerHost.legacyOff(w)||m.method_49107()!=p||!m.method_5752().equals(Set.of(CorrectedLockbankMarkerHost.TAG))||!CorrectedLockbankNativeObserver.close(p.method_23317()-1398.5,p.method_23318()-67,p.method_23321()-318.5,.79)||!p.method_6057(m)||!w.method_37116(new class_1923(87,19).method_8324()))return null;
   long tick=w.method_8510();Object hit=attack.get(m);if(hit==null||!Long.valueOf(tick).equals(hitTick.invoke(hit))||!p.method_5667().equals(hitOwner.invoke(hit)))return null;
   var profile=character.currentEarnedProof(w,p);if(profile==null||!(profile.fields().get("characterLevel") instanceof Number level)||level.intValue()<3||level.intValue()>10||!"Zapdos".equalsIgnoreCase(String.valueOf(profile.fields().get("realm"))))return null;
   var paid=host.exactReleasedIssuerAndMarker(w,p,m);if(paid==null||!paid.seat.scope().equals(fence.scope())||!paid.seat.marker().equals(m.method_5667())||!List.of(paid.source,paid.markerProof,paid.issuerProof,paid.discovery).stream().allMatch(CorrectedLockbankNativeObserver::sh)||host.markerHost()==null||host.markerHost().existing(w,paid.seat,paid.seatTag)!=m)return null;
   var inv=p.method_31548();int selected=inv.field_7545;if(selected<0||selected>8)return null;var stack=inv.method_5438(selected);var pick=LockbankNativeRead.itemIdentity(stack,p.method_5667());if(pick==null||!pick.serial().equals(paid.serial)||pick.uses()!=12||!LockbankNativeRead.uniqueInventorySerial(inv::method_5438,pick)||!paid.equals(host.exactReleasedIssuerAndMarker(w,p,m)))return null;
   String tool=CorrectedLockbankNativeObserver.digest(stack,w.method_30349());if(!CorrectedLockbankNativeObserver.sh(tool))return null;byte[] raw=raw(fence.scope(),p.method_5667(),p.method_45163().comp_1085(),boot,m.method_5667(),paid.serial,paid.source,paid.markerProof,paid.issuerProof,paid.discovery,tick,w.method_8503().method_3780(),selected,tool);return new Wire(raw,sign(raw,key));
  }catch(Exception|LinkageError denied){return null;}
 }
}
