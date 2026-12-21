package origins.wilddrops;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import com.mojang.serialization.JsonOps;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_6903;
import net.minecraft.class_7887;
final class FiftyDropGrantTest{
    static int cases;static void need(boolean x){if(!x)throw new AssertionError("case "+cases);cases++;}static UUID u(int n){return new UUID(0,n);}
    public static void main(String[] a)throws Exception{
        var index=new FiftyDropCapacityRead.Index(Files.readAllBytes(Path.of(a[0])));class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var ops=class_6903.method_46632(JsonOps.INSTANCE,reg);
        var type=AttachmentRegistry.<FiftyDropGrantReceipt.Mark>create(class_2960.method_60654(FiftyDropGrantReceipt.ID),b->b.persistent(FiftyDropGrantReceipt.CODEC).copyOnDeath());need(FiftyDropGrantReceipt.descriptor(type));
        String slot="frostpine-hollow/bed-01",terminal="a".repeat(64),family="F028",item="origins:drop_shared_glacial_shard";
        var seat=new FiftyDropCapacityRead.Seat(u(1),u(3),u(2),u(4),123,0);String claim=FiftyDropCapacityRead.claimKey(seat,slot,1,terminal),policy=FiftyDropCapacityRead.LOOT_POLICY;var rows=List.of(new NativeDropCapacityRead.Row(item,1));String entitlement=NativeDropCapacityRead.digest(claim,u(1),policy,rows);
        String intent=FiftyDropGrantReceipt.sha(("[\"origins/native-redemption/v1\",\""+FiftyDropGrantReceipt.hexid(u(2))+"\",\""+claim+"\",\""+FiftyDropGrantReceipt.hexid(u(1))+"\",\""+entitlement+"\"]").getBytes(java.nio.charset.StandardCharsets.US_ASCII));
        var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);var nativeItem=index.decode(ops,item);before[4]=nativeItem.method_46651(63);var foreign=index.decode(ops,"origins:drop_f001_basalt_knuckle");before[40]=foreign;var after=before.clone();after[4]=nativeItem.method_46651(64);
        var places=List.of(new NativeDropCapacityRead.Placement(item,4,63,64));var mark=new FiftyDropGrantReceipt.Mark(u(1),u(3),u(2),u(4),FiftyDropCapacityRead.GEOMETRY,FiftyDropCapacityRead.STAGE,FiftyDropCapacityRead.PACKSET,FiftyDropCapacityRead.SLOT_POLICY,claim,intent,entitlement,family,slot,1,terminal,policy,places,FiftyDropGrantReceipt.inventoryDigest(before,reg),FiftyDropGrantReceipt.inventoryDigest(after,reg),0,0);
        need(FiftyDropGrantReceipt.valid(mark)&&FiftyDropGrantReceipt.same(FiftyDropGrantReceipt.project(mark,before,index,reg),after));need(before[4].method_7947()==63);
        var wrong=before.clone();wrong[40]=class_1799.field_8037;need(FiftyDropGrantReceipt.project(mark,wrong,index,reg)==null);
        var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(1));root.method_10569("SelectedItemSlot",0);var list=new class_2499();for(int i:new int[]{4,40}){var row=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),after[i]).getOrThrow();row.method_10567("Slot",(byte)(i==40?150:i));list.add(row);}root.method_10566("Inventory",list);
        var sealed=FiftyDropGrantReceipt.fixtureRoot(root,mark,type,reg);need(mark.equals(FiftyDropGrantReceipt.extract(sealed,type,reg)));
        var dir=Files.createTempDirectory("origins-fifty-grant-");var pd=Files.createDirectory(dir.resolve("playerdata")).toRealPath();var file=pd.resolve(u(1)+".dat");
        try{try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}var ticket=new FiftyDropGrantReceipt.Ticket(mark,before,pd,reg,Thread.currentThread());need(FiftyDropGrantReceipt.readback(ticket,type,index,t->true)==null);
            AtomicReference<FiftyDropGrantReceipt.Durable> result=new AtomicReference<>();AtomicReference<Throwable> failure=new AtomicReference<>();Thread worker=new Thread(()->{try{result.set(FiftyDropGrantReceipt.readback(ticket,type,index,t->true));}catch(Throwable e){failure.set(e);}});worker.start();worker.join();need(result.get()!=null&&failure.get()==null);
            var key=new byte[32];Arrays.fill(key,(byte)7);need(FiftyDropGrantReceipt.sign(result.get(),key).startsWith(FiftyDropGrantReceipt.wirePrefix(mark)+"|"));
            var mutated=sealed.method_10553();mutated.method_10569("SelectedItemSlot",1);try(var out=Files.newOutputStream(file)){class_2507.method_10634(mutated,out);}worker=new Thread(()->{try{result.set(FiftyDropGrantReceipt.readback(ticket,type,index,t->true));}catch(Throwable e){failure.set(e);}});worker.start();worker.join();need(result.get()==null&&failure.get()==null);
        }finally{Files.deleteIfExists(file);Files.deleteIfExists(pd);Files.deleteIfExists(dir);}
        need(FiftyDropGrantWriter.candidateOnly(false,null,null,null).begin(null,null,null)==null);try{FiftyDropGrantWriter.candidateOnly(true,null,null,null);throw new AssertionError("no runtime");}catch(IllegalStateException expected){cases++;}
        System.out.println("wirePrefix="+FiftyDropGrantReceipt.wirePrefix(mark));
        System.out.println("PASS "+cases+" exact stage33 full 41-slot grant projection, same-file native marker, off-thread readback and disabled writer refusal");
    }
}
