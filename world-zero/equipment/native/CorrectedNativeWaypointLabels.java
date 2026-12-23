package origins.equipment;
import java.util.*;
import java.util.function.Predicate;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Read-only physical landmark label on the exact Woodland gameplay geometry.
 * Does not grant discovery credit, use faction as location, mount packs, or load chunks. */
final class CorrectedNativeWaypointLabels {
 static final String GEOMETRY="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba";
 record Site(String name,String realm,String category,int x,int y,int z,String floor){}
 static final List<Site> SITES=List.of(
  new Site("Stillwing Sanctuary","articuno","sanctuary",-1176,116,-502,"minecraft:polished_andesite"),
  new Site("Stormlee Sanctuary","zapdos","sanctuary",672,79,290,"minecraft:andesite"),
  new Site("Emberwell Sanctuary","moltres","sanctuary",-896,104,673,"minecraft:polished_tuff"),
  new Site("Frostpine Hollow","articuno","hunt",-1285,108,-472,"minecraft:andesite"),
  new Site("Rushwater Flats","zapdos","hunt",919,69,614,"minecraft:polished_tuff"),
  new Site("Ember Scrape","moltres","hunt",-1009,87,614,"minecraft:tuff"),
  new Site("Moraine Intake","articuno","dungeon",-1791,84,-1092,"minecraft:andesite"),
  new Site("Reedglass Sluice","zapdos","dungeon",1534,69,672,"minecraft:stone_bricks"),
  new Site("Cinderline Quarry","moltres","dungeon",-1755,96,1249,"minecraft:tuff_bricks"),
  new Site("Whiteout Roost","articuno","dungeon",-645,158,-2298,"minecraft:polished_tuff"),
  new Site("Iceglass Relay","articuno","dungeon",-1450,123,-1902,"minecraft:andesite"),
  new Site("Fulgar Runworks","zapdos","dungeon",2381,113,227,"minecraft:tuff_bricks"),
  new Site("Blackglass Hoist","moltres","dungeon",-1208,101,2053,"minecraft:andesite"),
  new Site("Thunderhead Array","zapdos","dungeon",1945,137,-918,"minecraft:polished_andesite"),
  new Site("Ashen Crown","moltres","dungeon",132,162,2128,"minecraft:polished_andesite"),
  new Site("Frostpine Woodland","articuno","field",-1265,103,-423,"minecraft:andesite"),
  new Site("Rushwater Washlands","zapdos","field",828,72,524,"minecraft:polished_tuff"),
  new Site("Scoria Foothills","moltres","field",-1040,94,661,"minecraft:polished_tuff"),
  new Site("Hangingwater Cirque","articuno","field",-1731,111,-1603,"minecraft:andesite"),
  new Site("Galespine Pasture","zapdos","field",2228,143,-581,"minecraft:polished_tuff"),
  new Site("Clinker Lee","moltres","field",-1179,125,2422,"minecraft:polished_tuff"));
 static Site resolve(double x,double y,double z,Predicate<Site> exact){
  if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)||exact==null)return null;
  Site result=null;
  for(var s:SITES){
   double dx=x-s.x()-.5,dz=z-s.z()-.5;
   if(Math.abs(y-s.y())>.15||dx*dx+dz*dz>2.25*2.25||!exact.test(s))continue;
   if(result!=null)return null;
   result=s;
  }
  return result;
 }
 private static String material(class_3218 w,int x,int y,int z){
  var state=w.method_8320(new class_2338(x,y,z));
  return class_7923.field_41175.method_10221(state.method_26204()).toString();
 }
 static Site current(MinecraftServer server,class_3218 world,class_3222 p,String geometry){
  if(!GEOMETRY.equals(geometry)||server==null||world==null||p==null||!server.method_18854()||world.method_8503()!=server||p.method_37908()!=world||!p.method_5805()||!p.method_24828()||server.method_3760().method_14602(p.method_5667())!=p)return null;
  return resolve(p.method_23317(),p.method_23318(),p.method_23321(),s->world.method_14178().method_21730(s.x()>>4,s.z()>>4)!=null&&s.floor().equals(material(world,s.x(),s.y()-1,s.z()))&&"minecraft:air".equals(material(world,s.x(),s.y(),s.z()))&&"minecraft:air".equals(material(world,s.x(),s.y()+1,s.z())));
 }
}
