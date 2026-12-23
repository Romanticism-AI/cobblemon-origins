package origins.nativeproof;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.battles.ErroredBattleStart;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/** One actual stock challenge callback, two separately retained ordinary
 * authorities. The marker tests also cover retired/in-flight native identity;
 * neither inactive authority grants an old marker and no alias can dispatch. */
public final class CorrectedOrdinaryCoexistence {
 enum Route {UNMANAGED,MODE,CORRECTED,ALIAS}
 private static Route route(BattleChallengePacket packet,MinecraftServer s,class_3222 actor){
  if(packet==null||s==null||actor==null||!s.method_18854())return Route.UNMANAGED;
  var raw=actor.method_37908().method_8469(packet.getTargetedEntityId());
  return raw instanceof PokemonEntity e?routeNativeTarget(s,e):Route.UNMANAGED;
 }
 static Route routeNativeTarget(MinecraftServer s,PokemonEntity e){
  if(s==null||e==null||!s.method_18854())return Route.UNMANAGED;
  boolean mode=ModeOrdinarySpawnHost.knownNative(s,e),corrected=CorrectedOrdinarySpawnHost.known(s,e);
  return mode?(corrected?Route.ALIAS:Route.MODE):(corrected?Route.CORRECTED:Route.UNMANAGED);
 }
 public static boolean withhold(BattleChallengePacket packet,MinecraftServer s,class_3222 a){
  try{return switch(route(packet,s,a)){
   case UNMANAGED->false;
   case ALIAS->true;
   case MODE->ModeOrdinaryFirstEngagementHost.withhold(packet,s,a);
   case CORRECTED->CorrectedOrdinaryFirstEngagementHost.withhold(packet,s,a);
  };}catch(RuntimeException|LinkageError denied){return true;}
 }
 public static void rejected(BattleChallengePacket packet,MinecraftServer s,class_3222 a,ErroredBattleStart result){
  // Never synthesize a native error. Both original hosts retain exact packet
  // identity, current saved tick, original actor, session and idle original.
  try{switch(route(packet,s,a)){
   case MODE->ModeOrdinaryFirstEngagementHost.observedNativeRejected(packet,s,a,result);
   case CORRECTED->CorrectedOrdinaryFirstEngagementHost.rejected(packet,s,a,result);
   default->{}
  }}catch(RuntimeException|LinkageError denied){}
 }
 private CorrectedOrdinaryCoexistence(){}
}
