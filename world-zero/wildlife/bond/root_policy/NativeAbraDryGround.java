package origins.partybond.root;
import java.util.Set;
import net.minecraft.*;
import static origins.partybond.root.TideSlidePolicy.*;
/** F007 exact safe native terrain. Includes normal stable natural paths in
 * all kingdoms, unlike the old Stone-only private Piplup trial. No powder
 * snow, lava, water, falling sand/gravel, slabs/steps or dangerous support. */
final class NativeAbraDryGround{
 private static final Set<String> FLOOR=Set.of("minecraft:stone","minecraft:andesite","minecraft:polished_andesite","minecraft:cobblestone","minecraft:stone_bricks","minecraft:calcite","minecraft:tuff","minecraft:packed_mud","minecraft:basalt","minecraft:polished_basalt","minecraft:deepslate","minecraft:grass_block","minecraft:dirt","minecraft:coarse_dirt","minecraft:rooted_dirt","minecraft:podzol","minecraft:mycelium","minecraft:moss_block","minecraft:snow_block","minecraft:packed_ice","minecraft:blue_ice","minecraft:blackstone","minecraft:polished_blackstone","minecraft:terracotta","minecraft:bricks","minecraft:clay");
 static Ground exact(class_3218 w,class_1657 actor){if(w==null||actor==null||actor.method_37908()!=w||!w.method_8503().method_18854())return null;
  return new Ground(){
   public boolean loaded(int x,int z){return w.method_14178().method_21730(x>>4,z>>4)!=null;}
   public boolean drySupport(int x,int y,int z){var at=new class_2338(x,y,z);var b=w.method_8320(at);return b.method_26227().method_15769()&&b.method_26206(w,at,class_2350.field_11036)&&FLOOR.contains(class_7923.field_41175.method_10221(b.method_26204()).toString());}
   public boolean dryAir(int x,int y,int z){var b=w.method_8320(new class_2338(x,y,z));return b.method_26215()&&b.method_26227().method_15769();}
   public boolean collisionFree(Box q){var b=w.method_8621();return b.method_35317(q.x0(),q.z0())&&b.method_35317(q.x0(),q.z1())&&b.method_35317(q.x1(),q.z0())&&b.method_35317(q.x1(),q.z1())&&w.method_8587(actor,new class_238(q.x0(),q.y0(),q.z0(),q.x1(),q.y1(),q.z1()));}
  };
 }
 private NativeAbraDryGround(){}
}
