package origins.partybond.root;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** Real first living body along exact actor gaze; never a client target or an
 * occluded/retargeted second hostile. Shared geometry only, not damage authority. */
final class CorrectedNativeFirstContact {
 record Hit(PokemonEntity target,V eye,V gaze,V contact,Body targetBody){}
 static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 static Body body(class_1297 e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
 static boolean wild(class_3218 w,PokemonEntity e){
  if(w==null||e==null||e.method_37908()!=w||!e.method_5805()||e.method_31481()||w.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
 }
 static boolean ray(class_3218 w,class_3222 p,NativeLitwickWicklight.Room room,V a,V b){
  if(a==null||b==null||!a.valid()||!b.valid()||room==null||!room.contains(a)||!room.contains(b))return false;
  var border=w.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return false;
  for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)if(w.method_14178().method_21730(x,z)==null)return false;
  return w.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,p)).method_17783()==class_239.class_240.field_1333;
 }
 static boolean clearBoundTarget(class_3218 w,class_3222 p,NativeLitwickWicklight.Room room,PokemonEntity target,double range){
  if(!wild(w,target)||p==null||room==null||!Double.isFinite(range)||range<=0)return false;
  var eye=v(p.method_33571());var b=body(target);var contact=NativeBeldumPolarity.nearest(eye,b);
  if(contact==null||eye.distance2(contact)>range*range||!ray(w,p,room,eye,contact))return false;
  double d=Math.sqrt(eye.distance2(contact));if(d<=1e-6)return false;
  var dir=new V((contact.x()-eye.x())/d,(contact.y()-eye.y())/d,(contact.z()-eye.z())/d);
  var box=new class_238(Math.min(eye.x(),contact.x())-.001,Math.min(eye.y(),contact.y())-.001,Math.min(eye.z(),contact.z())-.001,Math.max(eye.x(),contact.x())+.001,Math.max(eye.y(),contact.y())+.001,Math.max(eye.z(),contact.z())+.001);
  for(var other:w.method_8333(p,box,e->e instanceof class_1309&&e!=target&&e.method_5805())){var q=body(other);if(NativeVanilliteIceBeam.contact(eye,dir,q.min(),q.max(),d)!=null)return false;}
  return eye.equals(v(p.method_33571()))&&b.equals(body(target))&&wild(w,target);
 }
 static Hit first(class_3218 w,class_3222 p,NativeLitwickWicklight.Room room,double range){
  if(w==null||p==null||room==null||!w.method_8503().method_18854()||p.method_37908()!=w||!Double.isFinite(range)||range<1||range>12)return null;
  var eye=v(p.method_33571());var look=v(p.method_5828(1));if(!eye.valid()||!look.valid())return null;var end=new V(eye.x()+range*look.x(),eye.y()+range*look.y(),eye.z()+range*look.z());
  if(!end.valid()||!room.contains(eye)||!room.contains(end))return null;
  var box=new class_238(Math.min(eye.x(),end.x())-.001,Math.min(eye.y(),end.y())-.001,Math.min(eye.z(),end.z())-.001,Math.max(eye.x(),end.x())+.001,Math.max(eye.y(),end.y())+.001,Math.max(eye.z(),end.z())+.001);
  for(int x=(int)Math.floor(box.field_1323)>>4;x<=((int)Math.floor(box.field_1320)>>4);x++)for(int z=(int)Math.floor(box.field_1321)>>4;z<=((int)Math.floor(box.field_1324)>>4);z++)if(w.method_14178().method_21730(x,z)==null)return null;
  class_1297 closest=null;V contact=null;Body nearestBody=null;double best=Double.POSITIVE_INFINITY;boolean tie=false;
  for(var entity:w.method_8333(p,box,q->q instanceof class_1309&&q.method_5805())){var b=body(entity);var at=NativeVanilliteIceBeam.contact(eye,look,b.min(),b.max(),range);if(at==null)continue;double d=eye.distance2(at);if(d<best){closest=entity;contact=at;nearestBody=b;best=d;tie=false;}else if(d==best)tie=true;}
  if(tie||!(closest instanceof PokemonEntity q)||!wild(w,q)||!ray(w,p,room,eye,contact)||!eye.equals(v(p.method_33571()))||!look.equals(v(p.method_5828(1)))||!nearestBody.equals(body(q)))return null;
  return new Hit(q,eye,look,contact,nearestBody);
 }
}
