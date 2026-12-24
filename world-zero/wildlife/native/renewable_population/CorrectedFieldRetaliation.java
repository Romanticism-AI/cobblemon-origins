package origins.nativeproof;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.entity.npc.ai.MeleeAttackTask;
import net.minecraft.*;
import java.util.*;
import java.security.MessageDigest;
import javax.crypto.SecretKey;
import com.google.gson.*;

/** Optional, separately authenticated defensive Swinub review, no base
 * class-field policy repin. Do not change the shared species FormData. */
public final class CorrectedFieldRetaliation{
 public static final String REVIEW="ea59321325cc9d99ad8d6de98467ce03995f6e7633b7eed52e2586de78975e2a";
 public static final String DOMAIN="ORIGINS-CORRECTED-CLASS-FIELD-DEFENSIVE-SWINUB-APPROVAL-V1";
 public interface Mounted{}
 private static final List<class_2960> STOCK=ids("fights_melee","core","pokemon_battles","looks_around","pokemon_sleeps","pokemon_herds","avoids_water","floats","wanders","panics");
 private static final List<class_2960> DEFENSIVE=ids("fights_melee","core","pokemon_battles","looks_around","pokemon_sleeps","pokemon_herds","avoids_water","floats","wanders","retaliates");
 private static List<class_2960> ids(String... names){return Arrays.stream(names).map(n->class_2960.method_60654("cobblemon:"+n)).toList();}
 public static boolean transformed(){return Mounted.class.isAssignableFrom(PokemonEntity.class);}
 public static final class Permit{
  private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final long issued,expires;
  private Permit(Thread game,CorrectedOriginScope scope,UUID boot,String runtime,long issued,long expires){this.game=game;this.scope=scope;this.boot=boot;this.runtime=runtime;this.issued=issued;this.expires=expires;}
  boolean current(CorrectedOriginScope s,UUID b,String code,long now){return Thread.currentThread()==game&&scope.equals(s)&&boot.equals(b)&&runtime.equals(code)&&issued<=now&&now<expires&&transformed();}
 }
 public static Permit prepareOffThread(boolean explicit,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,byte[] review,SecretKey key,String pin,Set<String> forbiddenPins,byte[] raw,byte[] tag,long savedNow){
  if(!explicit||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||boot.equals(scope.world())||boot.equals(scope.deployment())||!FiftyRegionalAdmission.digest(runtime)||key==null||key.getEncoded()==null||key.getEncoded().length!=32||!"HmacSHA256".equals(key.getAlgorithm())||forbiddenPins==null||forbiddenPins.contains(pin)||raw==null||tag==null||raw.length>4096||tag.length!=32)return null;
  try{if(Arrays.equals(key.getEncoded(),new byte[32])||!CorrectedOrdinarySiteCatalog.sha(key.getEncoded()).equals(pin)||!REVIEW.equals(CorrectedOrdinarySiteCatalog.sha(review))||!MessageDigest.isEqual(tag,ModeCaptureSpawnProof.mac(key,raw)))return null;
   var doc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();if(doc.size()!=2||!DOMAIN.equals(doc.get(0).getAsString()))return null;
   var obj=doc.get(1).getAsJsonObject();long issued=obj.get("issued").getAsLong(),expires=obj.get("expires").getAsLong();
   var exact=new TreeMap<String,Object>();exact.put("scope",scope.fields());exact.put("boot",FiftyRegionalAdmission.hex(boot));exact.put("runtimeSha",runtime);exact.put("classFieldPolicy",CorrectedFieldCombatHost.CLASS_POLICY);exact.put("defensiveReview",REVIEW);exact.put("keyPin",pin);exact.put("issued",issued);exact.put("expires",expires);exact.put("approval","explicit-defensive-swinub-no-reward");
   return issued>=0&&issued<=savedNow&&savedNow<expires&&expires-issued<=144000&&Arrays.equals(raw,CorrectedFieldCombatHost.canonicalField(DOMAIN,exact))?new Permit(game,scope,boot,runtime,issued,expires):null;
  }catch(Exception|LinkageError denied){return null;}
 }
 static boolean install(PokemonEntity e){
  if(e==null||!List.copyOf(e.getBehaviours()).equals(STOCK)||e.getBehavioursAreCustom()||e.getPokemon()==null||e.getPokemon().getSpecies()==null||!"cobblemon:swinub".equals(e.getPokemon().getSpecies().getResourceIdentifier().toString()))return false;
  var stock=e.getBehaviour().getCombat();if(stock.getWillDefendSelf()||!stock.getWillDefendOwner()||!stock.getWillFlee()||!stock.getFightsMelee())return false;
  e.setBehavioursAreCustom(true);e.updateBehaviours(DEFENSIVE);e.remakeBrain();return current(e);
 }
 static boolean current(PokemonEntity e){return e!=null&&e.getBehavioursAreCustom()&&List.copyOf(e.getBehaviours()).equals(DEFENSIVE)&&!e.getBehaviour().getCombat().getWillDefendSelf()&&e.getBehaviour().getCombat().getWillFlee();}
 static boolean originalStockMelee(){return StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(s->{var frames=s.limit(8).toList();for(int i=0;i+1<frames.size();i++){var f=frames.get(i);var after=frames.get(i+1);if(f.getDeclaringClass()==PokemonEntity.class&&f.getMethodName().equals("method_6121")&&f.getDescriptor().equals("(Lnet/minecraft/class_1297;)Z"))return after.getDeclaringClass()==MeleeAttackTask.class&&after.getMethodName().equals("create$lambda$0$0$0");}return false;});}
 /** Read-only proof from deeper native PlayerEntity damage callback, not
  * a replacement of original stock tryAttack admission. */
 static boolean originalStockMeleeDamage(){return StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(s->{
  var frames=s.limit(32).toList();int playerDamage=-1;
  for(int i=0;i+1<frames.size();i++){
   var f=frames.get(i);var after=frames.get(i+1);
   if(f.getDeclaringClass()==net.minecraft.class_1657.class&&f.getMethodName().equals("method_6074")&&f.getDescriptor().equals("(Lnet/minecraft/class_1282;F)V")){if(playerDamage>=0)return false;playerDamage=i;}
   if(f.getDeclaringClass()==PokemonEntity.class&&f.getMethodName().equals("method_6121")&&f.getDescriptor().equals("(Lnet/minecraft/class_1297;)Z"))
    return playerDamage>=0&&playerDamage<i&&after.getDeclaringClass()==MeleeAttackTask.class&&after.getMethodName().equals("create$lambda$0$0$0");
  }return false;
 });}
}
