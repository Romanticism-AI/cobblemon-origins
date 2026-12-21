package origins.workshop;
import java.util.*;
import com.cobblemon.mod.common.item.ApricornItem;
import com.cobblemon.mod.common.item.PokeBallItem;
import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_2960;
import net.minecraft.class_7225;
import net.minecraft.class_7923;
/** Native released stock item identity, no registry injection or ball granting. */
final class NativeCaptureBallStock{
 static final String APR="cobblemon:red_apricorn",RAW="minecraft:raw_copper",METAL="minecraft:copper_ingot",BALL="cobblemon:poke_ball";
 static final String RELEASE="77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
 static class_1792 item(String id){if(!Set.of(APR,RAW,METAL,BALL).contains(id))return null;try{var key=class_2960.method_60654(id);var item=class_7923.field_41178.method_17966(key).orElse(null);if(item==null||!key.equals(class_7923.field_41178.method_10221(item)))return null;if(id.equals(APR)&&!(item instanceof ApricornItem))return null;if(id.equals(BALL)){if(!(item instanceof PokeBallItem ball)||ball.getPokeBall()==null||!key.equals(ball.getPokeBall().getName())||ball.getPokeBall().getAncient()||ball.getPokeBall().item()!=ball)return null;}return item;}catch(RuntimeException|LinkageError unverified){return null;}}
 static class_1799 stock(String id,int n){if(n<1||n>64)return null;var item=item(id);if(item==null)return null;var stack=new class_1799(item,n);return stack.method_7914()>=n?stack:null;}
 static String unitDigest(String id,class_7225.class_7874 reg){var item=stock(id,1);if(item==null||reg==null)return null;try{return WorkshopNativeProjection.cell(item,reg).digest();}catch(RuntimeException|LinkageError refusal){return null;}}
 static boolean plain(class_1799 stack,String id,class_7225.class_7874 reg){if(stack==null||stack.method_7960())return false;try{var item=item(id);var digest=unitDigest(id,reg);return item!=null&&digest!=null&&stack.method_7909()==item&&digest.equals(WorkshopNativeProjection.cell(stack,reg).digest());}catch(RuntimeException|LinkageError refusal){return false;}}
 static Map<String,String> fingerprints(class_7225.class_7874 registry){Map<String,String> found=new TreeMap<>();for(String id:List.of(APR,RAW,METAL,BALL)){String sha=unitDigest(id,registry);if(sha==null||stock(id,64)==null)return null;found.put(id,sha);}return Set.copyOf(found.values()).size()==4?Map.copyOf(found):null;}
}
