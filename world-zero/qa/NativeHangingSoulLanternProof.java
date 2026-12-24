import java.lang.reflect.Proxy;
import net.minecraft.*;
/** Detached genuine native block-state support and outline; no world/server boot. */
public class NativeHangingSoulLanternProof {
    static void need(boolean x,String message){if(!x)throw new AssertionError(message);}
    public static void main(String[]args){
        class_155.method_36208();class_2966.method_12851();
        var raw=new class_2487();raw.method_10582("Name","minecraft:soul_lantern");
        var props=new class_2487();props.method_10582("hanging","true");props.method_10582("waterlogged","false");raw.method_10566("Properties",props);
        var lamp=class_2680.field_24734.parse(class_2509.field_11560,raw).getOrThrow();
        need(raw.equals(class_2680.field_24734.encodeStart(class_2509.field_11560,lamp).getOrThrow()),"actual native hanging soul lantern exact round trip");
        var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow().method_9564();
        var timber=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:dark_oak_planks")).orElseThrow().method_9564();
        var pos=new class_2338(0,0,0);var support=new class_2338(0,1,0);
        boolean[] present={true};
        // Actual native state and stock predicate run against a minimal
        // read-only BlockView answering only the exact support position.
        class_4538 view=(class_4538) Proxy.newProxyInstance(class_4538.class.getClassLoader(),new Class<?>[]{class_4538.class},(o,m,a)->{
            if(m.getName().equals("method_8320"))return present[0]&&support.equals(a[0])?timber:air;
            if(m.getName().equals("method_8316"))return (present[0]&&support.equals(a[0])?timber:air).method_26227();
            if(m.getName().equals("method_8321"))return null;
            throw new IllegalStateException("Unexpected read-only view method "+m.getName());
        });
        need(lamp.method_26184(view,pos),"actual stock hanging lantern refuses full timber top support");
        present[0]=false;need(!lamp.method_26184(view,pos),"actual stock hanging lantern did not reject absent support");
        present[0]=true;
        var shape=lamp.method_26218(view,pos);
        need(!shape.method_1110(),"actual lantern native collision shape absent");
        var boxes=shape.method_1090();
        need(boxes.toString().equals("[AABB[0.3125, 0.0625, 0.3125] -> [0.6875, 0.5, 0.6875], AABB[0.375, 0.5, 0.375] -> [0.625, 0.625, 0.625]]"),"actual two native shape bounds differ");
        need(boxes.stream().anyMatch(b->b.method_1008(.5,.25,.5)),"actual native lantern center body absent");
        need(boxes.stream().noneMatch(b->b.method_1008(.05,.25,.05)),"native lantern is falsely full cube");
        need(boxes.stream().noneMatch(b->b.method_1008(.5,.01,.5)),"actual hanging lantern touches lower full-cell boundary");
        System.out.println("PASS exact native soul_lantern[hanging=true,waterlogged=false] round trip, stock canPlaceAt full timber support true, absent support false, genuine non-full native shape "+boxes);
    }
}
