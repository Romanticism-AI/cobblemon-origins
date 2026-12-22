package origins.equipment;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class Stage33BasicCraftProjectionTest {
    static int n;static void need(boolean b){n++;if(!b)throw new AssertionError("native basic craft "+n);}
    static Stage33GearSlotProjection.Snapshot snap(UUID owner,class_1799[] a){return new Stage33GearSlotProjection.Snapshot(owner,0,a,Map.of());}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var i=new Stage33BasicCraftProjection.Index(Files.readAllBytes(Path.of(args[0])),reg);var gear=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[1])));
        var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");var owner=UUID.randomUUID();
        for(String id:i.ids()){
            var recipe=i.recipe(id);var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);
            before[0]=i.common(recipe.common());before[0].method_7939(recipe.commonCount());
            before[1]=i.template(recipe.frame(),recipe.tier());before[1].method_7939(recipe.frameCount());
            int slot=3;for(var e:recipe.reserves().entrySet()){var p=i.template(e.getKey().replace("_q1",""),1);p.method_7939(e.getValue());before[slot++]=p;}
            before[40]=i.common(recipe.common());before[40].method_7939(1);
            var q=new Stage33BasicCraftProjection.Request(owner,UUID.randomUUID(),id,recipe.realm(),recipe.profession(),recipe.tier(),recipe.tier());
            var next=Stage33BasicCraftProjection.project(i,gear,q,snap(owner,before),key);
            need(next!=null&&next.outputSlot()==0&&next.grade()==recipe.tier()&&class_1799.method_31577(next.inventory()[40],before[40]));
            need(before[0].method_7947()==recipe.commonCount()&&before[1].method_7947()==recipe.frameCount()&&next.inventory()[1].method_7960());
            var bad=before.clone();bad[0]=class_1799.field_8037;need(Stage33BasicCraftProjection.project(i,gear,q,snap(owner,bad),key)==null);
            bad=before.clone();bad[3]=class_1799.field_8037;need(Stage33BasicCraftProjection.project(i,gear,q,snap(owner,bad),key)==null);
            need(Stage33BasicCraftProjection.project(i,gear,new Stage33BasicCraftProjection.Request(owner,q.instance(),id,"Other",recipe.profession(),recipe.tier(),recipe.tier()),snap(owner,before),key)==null);
        }
        var r=i.recipe("origins_equipment:moltres/ashford_copper_clasp");
        var cells=new class_1799[41];Arrays.fill(cells,class_1799.field_8037);
        cells[0]=i.common(r.common());cells[0].method_7939(r.commonCount());
        cells[1]=i.template(r.frame(),1);cells[1].method_7939(1);
        cells[2]=i.template(r.frame(),2);cells[2].method_7939(r.frameCount());
        cells[3]=i.template("blackglass_copper",1);cells[3].method_7939(3);
        var q=new Stage33BasicCraftProjection.Request(owner,UUID.randomUUID(),r.id(),r.realm(),r.profession(),2,1);
        var reserved=Stage33BasicCraftProjection.project(i,gear,q,snap(owner,cells),key);
        need(reserved!=null&&reserved.grade()==2&&class_1799.method_31577(reserved.inventory()[1],cells[1]));
        var stuffed=cells.clone();for(int ix=4;ix<36;ix++)stuffed[ix]=i.common(r.common());
        stuffed[0]=i.common(r.common());stuffed[0].method_7939(r.commonCount()+1);
        stuffed[2]=i.template(r.frame(),2);stuffed[2].method_7939(r.frameCount()+1);
        need(Stage33BasicCraftProjection.project(i,gear,q,snap(owner,stuffed),key)==null);
        var shadow=Stage33BasicNativeGear.detached(gear,r.id(),owner,q.instance(),2,1,key);
        var shadowed=new Stage33GearSlotProjection.Snapshot(owner,0,cells,Map.of(Stage33GearSlotProjection.Slot.RING_1,shadow));
        need(Stage33BasicCraftProjection.project(i,gear,q,shadowed,key)==null);
        System.out.println("PASS "+n+" native ordinary gear exact 126 craft projections, protected repair reserves, no issued gear or active writer");
    }
}
