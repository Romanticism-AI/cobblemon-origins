package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_7887;

final class NativeCaptureNurseryPaletteTest{
 static void need(boolean b){if(!b)throw new AssertionError("native nursery palette fixture");}
 public static void main(String[] args){
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  need(NativeCaptureNurseryPalette.decode(NativeCaptureNurseryPalette.ore(),reg)!=null);
  need(!NativeCaptureNurseryPalette.fullNative(reg));
  for(String face:List.of("north","south","east","west"))for(int a=0;a<=3;a++)need(NativeCaptureNurseryPalette.decode(NativeCaptureNurseryPalette.fruit(a,face),reg)==null);
  need(NativeCaptureNurseryPalette.decode(NativeCaptureNurseryPalette.leaf(1),reg)==null);
  need(NativeCaptureNurseryPalette.decode(NativeCaptureNurseryPalette.trunk(),reg)==null);
  need(NativeCaptureNurseryPalette.decode(new NativeCaptureNurseryPalette.State("minecraft:copper_ore",Map.of("age","3")),reg)==null);
  need(NativeCaptureNurseryPalette.decode(NativeCaptureNurseryPalette.fruit(4,"south"),reg)==null);
  need(!NativeCaptureNurseryPalette.attachedMature(null,null,null,"north",reg));
  System.out.println("PASS exact native copper BlockState codec; false/missing genuine Cobblemon palette and support tags refuse (no registry injection)");
 }
}
