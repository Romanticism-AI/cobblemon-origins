package origins.partybond.root;
import java.nio.file.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import static origins.partybond.root.TideSlidePolicy.*;
/** Independently reviewed F007 movement strictly within the actual actor's
 * original live Mage class-field room. Recomputes exact native dry sweep;
 * no generic world/dungeon teleport, arbitrary target or gear Blink. */
public final class CorrectedAbraFieldMovementAuthority implements CorrectedAbraTeleportRuntimeAdapter.MovementAuthority{
 public static final String REVIEW="dff45e67715e00fd0ff2a1490588071e8095234158c8e6fbe4cc6876eb57bf9e";
 private final Thread game;private final CorrectedNativeOwnerFence.Scope scope;
 private CorrectedAbraFieldMovementAuthority(Thread game,CorrectedNativeOwnerFence.Scope scope){this.game=game;this.scope=scope;}
 public static CorrectedAbraFieldMovementAuthority prepareOffThread(boolean explicit,Thread game,CorrectedNativeOwnerFence.Scope scope,java.nio.file.Path review)throws Exception{
  if(!explicit||game==null||Thread.currentThread()==game||scope==null||!scope.valid()||review==null||!Files.isRegularFile(review,LinkOption.NOFOLLOW_LINKS)||Files.size(review)>8192||!REVIEW.equals(RootBondPolicy.digest(review)))return null;return new CorrectedAbraFieldMovementAuthority(game,scope);
 }
 public boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact){return Thread.currentThread()==game&&s!=null&&w!=null&&w.method_8503()==s&&s.method_18854()&&scope.equals(exact)&&w.method_27983().equals(class_1937.field_25179);}
 public CorrectedCombatRuntimeAssembly.RoomGeometry geometry(class_3218 w,class_3222 actor,int tick){
  if(w==null||actor==null||!exactReviewed(w.method_8503(),w,scope)||actor.method_37908()!=w||w.method_8503().method_3780()!=tick)return null;
  var g=CorrectedFieldCombatHost.classMovementRoom(w.method_8503(),actor,tick);return g==null?null:new CorrectedCombatRuntimeAssembly.RoomGeometry(g.collider(),g.collider(),g.minX(),g.minY(),g.minZ(),g.maxX(),g.maxY(),g.maxZ());
 }
 public boolean allowed(CorrectedAbraTeleportRuntimeAdapter.Motion m,int tick){
  if(m==null||m.actor()==null||!(m.actor().method_37908() instanceof class_3218 w))return false;var actor=m.actor();var r=geometry(w,actor,tick);
  if(r==null||!r.valid()||r.identity()!=m.room()||!actor.method_24828()||actor.method_5765()||actor.method_5799()||actor.method_5854()!=null)return false;
  var feet=actor.method_19538();var from=new V(feet.field_1352,feet.field_1351,feet.field_1350);var to=new V(m.toX(),m.toY(),m.toZ());if(!from.equals(new V(m.fromX(),m.fromY(),m.fromZ()))||!to.valid()||Double.compare(from.y(),to.y())!=0)return false;
  var b=actor.method_5829();var body=new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);var bounds=new Box(r.minX(),r.minY(),r.minZ(),r.maxX(),r.maxY(),r.maxZ());var look=actor.method_5828(1);
  var path=CorrectedAbraTeleportPath.plan(from,body,bounds,look.field_1352,look.field_1350,NativeAbraDryGround.exact(w,actor));return path!=null&&path.arrival().equals(to)&&r.equals(geometry(w,actor,tick));
 }
}
