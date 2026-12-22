package origins.equipment;

import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;

/** Exact corrected Woodland reused regional Workshop courts, same geometry as paid Workshop
 * native writer. No placeholder workstation or distant chat crafting. */
final class CorrectedGearCraftCourt{
 enum Court{
  ARTICUNO("Articuno",-1176,115,-502,"polished_andesite"),
  ZAPDOS("Zapdos",672,78,290,"andesite"),
  MOLTRES("Moltres",-896,103,673,"polished_tuff");
  final String realm,block;final int x,y,z;
  Court(String realm,int x,int y,int z,String block){this.realm=realm;this.x=x;this.y=y;this.z=z;this.block=block;}
 }
 static boolean near(Court c,double x,double y,double z){if(c==null)return false;double dx=x-(c.x+.5),dy=y-(c.y+1),dz=z-(c.z+.5),ds=dx*dx+dy*dy+dz*dz;return Double.isFinite(ds)&&ds<=9;}
 private static boolean block(class_3218 w,int x,int y,int z,String name){return w.method_8398().method_12123(x>>4,z>>4)&&("minecraft:"+name).equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(x,y,z)).method_26204()).toString());}
 static Court current(class_3218 w,class_3222 p){
  if(w==null||p==null)return null;
  try{var server=w.method_8503();if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||server.method_3760().method_14602(p.method_5667())!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||p.field_13987==null||p.field_13987.method_32311()!=p)return null;
   for(var c:Court.values())if(near(c,p.method_23317(),p.method_23318(),p.method_23321())){
    for(int x=c.x-1;x<=c.x+1;x++)for(int z=c.z-1;z<=c.z+1;z++)if(!block(w,x,c.y,z,c.block)||!block(w,x,c.y+1,z,"air")||!block(w,x,c.y+2,z,"air"))return null;
    return c;
   }return null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 static boolean current(class_3218 w,class_3222 p,String realm){var c=current(w,p);return c!=null&&c.realm.equals(realm);}
 private CorrectedGearCraftCourt(){}
}
