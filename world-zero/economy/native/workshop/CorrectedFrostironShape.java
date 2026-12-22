package origins.workshop;
import net.minecraft.*;
/** Exact corrected Woodland native commercial shelf and workface guards. */
final class CorrectedFrostironShape{
 record Guard(int x,int y,int z,String block){}
 private static final Guard[] ALL={
  new Guard(-1682,116,-1656,"minecraft:andesite"),
  new Guard(-1681,116,-1656,"minecraft:andesite"),
  new Guard(-1680,116,-1656,"minecraft:andesite"),
  new Guard(-1679,116,-1657,"minecraft:tuff"),
  new Guard(-1678,116,-1657,"minecraft:tuff"),
  new Guard(-1677,116,-1657,"minecraft:tuff"),
  new Guard(-1677,116,-1655,"minecraft:andesite"),
  new Guard(-1677,116,-1654,"minecraft:andesite"),
  new Guard(-1671,117,-1655,"minecraft:andesite"),
  new Guard(-1671,117,-1654,"minecraft:andesite"),
  new Guard(-1671,117,-1653,"minecraft:andesite"),
  new Guard(-1682,118,-1656,"minecraft:air"),
  new Guard(-1682,119,-1656,"minecraft:air"),
  new Guard(-1681,118,-1656,"minecraft:air"),
  new Guard(-1681,119,-1656,"minecraft:air"),
  new Guard(-1680,118,-1656,"minecraft:air"),
  new Guard(-1680,119,-1656,"minecraft:air"),
  new Guard(-1679,118,-1657,"minecraft:air"),
  new Guard(-1679,119,-1657,"minecraft:air"),
  new Guard(-1678,118,-1657,"minecraft:air"),
  new Guard(-1678,119,-1657,"minecraft:air"),
  new Guard(-1677,118,-1657,"minecraft:air"),
  new Guard(-1677,119,-1657,"minecraft:air"),
  new Guard(-1677,118,-1655,"minecraft:air"),
  new Guard(-1677,119,-1655,"minecraft:air"),
  new Guard(-1677,118,-1654,"minecraft:air"),
  new Guard(-1677,119,-1654,"minecraft:air"),
  new Guard(-1671,119,-1655,"minecraft:air"),
  new Guard(-1671,120,-1655,"minecraft:air"),
  new Guard(-1671,119,-1654,"minecraft:air"),
  new Guard(-1671,120,-1654,"minecraft:air"),
  new Guard(-1671,119,-1653,"minecraft:air"),
  new Guard(-1671,120,-1653,"minecraft:air"),
  new Guard(-1671,118,-1654,"minecraft:air"),
  new Guard(-1677,117,-1654,"minecraft:air"),
  new Guard(-1678,117,-1657,"minecraft:air"),
  new Guard(-1681,117,-1656,"minecraft:air"),
  new Guard(-1677,117,-1655,"minecraft:smithing_table"),
  new Guard(-1682,117,-1656,"minecraft:copper_ore"),
  new Guard(-1680,117,-1656,"minecraft:iron_ore"),
  new Guard(-1679,117,-1657,"minecraft:copper_ore"),
  new Guard(-1677,117,-1657,"minecraft:iron_ore"),
  new Guard(-1671,118,-1653,"minecraft:copper_ore"),
  new Guard(-1671,118,-1655,"minecraft:iron_ore"),
  new Guard(-1694,86,-1967,"minecraft:terracotta"),
  new Guard(-1693,83,-1967,"minecraft:andesite"),
  new Guard(-1693,84,-1967,"minecraft:air"),
  new Guard(-1693,85,-1967,"minecraft:air"),
 };
 static boolean exact(class_3218 w,class_3222 p,boolean harvest){
  if(w==null||p==null||p.method_37908()!=w||!p.method_5805()||!p.method_24828()||NativeGatherCallback.score(w,p,"owz_realm")!=1)return false;
  double dx=p.method_23317()-(harvest?-1692.5:-1676.5),dy=p.method_23318()-(harvest?84:117),dz=p.method_23321()-(harvest?-1966.5:-1653.5);if(dx*dx+dy*dy+dz*dz>(harvest?2.25:9))return false;
  return blocks(w,harvest);
 }
 static boolean blocks(class_3218 w,boolean harvest){
  if(w==null)return false;for(int i=harvest?44:0;i<(harvest?48:44);i++){var g=ALL[i];if(!w.method_8398().method_12123(g.x>>4,g.z>>4)||!g.block.equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(g.x,g.y,g.z)).method_26204()).toString()))return false;}return true;
 }
 private CorrectedFrostironShape(){}
}
