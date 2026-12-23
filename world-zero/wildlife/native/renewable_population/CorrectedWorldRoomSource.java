package origins.nativeproof;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedCharacterProfileFactory;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Actual world/exact private selected room identity. The exploration identity
 * is the original native ServerWorld, NOT a combat target permission.
 * Encounter collision/target authority stays independently scoped. */
public final class CorrectedWorldRoomSource implements CorrectedCharacterProfileFactory.RoomSource {
 public enum Kind{EXPLORATION,ACTIVE_DUNGEON,UNAVAILABLE}
 public record Room(Kind kind,Object identity){public Room{if(kind==null||kind==Kind.ACTIVE_DUNGEON&&identity==null||kind!=Kind.ACTIVE_DUNGEON&&identity!=null)throw new IllegalArgumentException("exact room identity");}}
 public interface DungeonRooms{
  boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  /** Actual retained selected actor/session/dungeon admission or explicit
   * absence. Unknown/held/expired is UNAVAILABLE, never exploration fallback. */
  Room current(class_3218 w,class_3222 p,int tick);
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final DungeonRooms rooms;
 private CorrectedWorldRoomSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness a,Full43RuntimeCodeWitness.Witness c,DungeonRooms rooms){server=s;world=w;fence=f;permit=p;files=a;code=c;this.rooms=rooms;}
 public static CorrectedWorldRoomSource candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness a,Full43RuntimeCodeWitness.Witness c,DungeonRooms rooms){
  if(!requested||s==null||w==null||f==null||p==null||a==null||c==null||rooms==null||s.method_3788()!=0||!s.method_18854()||!c.matchesActualClassOrigin(CorrectedWorldRoomSource.class)||!c.matches(p))return null;
  var value=new CorrectedWorldRoomSource(s,w,f,p,a,c,rooms);return value.exactReviewed(s,w,f.scope())?value:null;
 }
 public boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope){
  try{return s==server&&w==world&&scope.equals(fence.scope())&&fence.accepts(s,scope)&&code.matches(permit)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit)&&rooms.exactReviewed(s,w,scope);}
  catch(RuntimeException|LinkageError refused){return false;}
 }
 public Object originalRoom(class_3218 w,class_3222 p,int tick){
  if(w!=world||p==null||server.method_3780()!=tick||!exactReviewed(server,w,fence.scope())||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,w,p))return null;
  try{var a=rooms.current(w,p,tick);var b=rooms.current(w,p,tick);if(a==null||b==null||a.kind()!=b.kind()||a.identity()!=b.identity())return null;var field=CorrectedFieldCombatHost.profileRoom(server,p,tick);var again=CorrectedFieldCombatHost.profileRoom(server,p,tick);
   if(field.retained()!=again.retained()||field.identity()!=again.identity())return null;
   if(field.retained())return a.kind()==Kind.EXPLORATION?field.identity():null;
   return switch(a.kind()){case EXPLORATION->world;case ACTIVE_DUNGEON->a.identity();case UNAVAILABLE->null;};}
  catch(RuntimeException|LinkageError refused){return null;}
 }
}
