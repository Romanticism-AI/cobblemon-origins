package origins.iceglass;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.UUID;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7887;

final class IceglassFabricReceiptTest {
    static void need(boolean b){if(!b)throw new AssertionError("Iceglass Fabric same-file receipt");}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var type=AttachmentRegistry.<IceglassFabricReceipt.Mark>create(class_2960.method_60654(IceglassFabricReceipt.ID),
            b->b.persistent(IceglassFabricReceipt.CODEC).copyOnDeath());
        need(IceglassFabricReceipt.descriptor(type));
        UUID owner=UUID.randomUUID(),serial=UUID.randomUUID();
        var empty=new class_1799[41];Arrays.fill(empty,class_1799.field_8037);
        var issued=empty.clone();issued[0]=IceglassNativeReadTest.stack(IceglassNativeRead.pickText(owner,serial,18),reg);
        var seat=new IceglassNativeRead.Seat(owner,UUID.randomUUID(),UUID.randomUUID(),100,0);
        var plan=new IceglassNativeMutation.Plan(UUID.randomUUID(),seat,0,"0".repeat(64),"1".repeat(64),
            IceglassNativeRead.read(i->empty[i],0,reg),IceglassNativeRead.read(i->issued[i],0,reg));
        var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",owner);root.method_10569("SelectedItemSlot",0);
        var list=new class_2499();var cell=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),issued[0]).getOrThrow();
        cell.method_10567("Slot",(byte)0);list.add(cell);root.method_10566("Inventory",list);
        var foreign=new class_2487();foreign.method_10582("other:test","unchanged");root.method_10566("fabric:attachments",foreign);
        var sealed=IceglassFabricReceipt.fixtureRoot(root,IceglassFabricReceipt.mark(plan),type,reg);
        need("unchanged".equals(sealed.method_10562("fabric:attachments").method_10558("other:test")));
        var tmp=Files.createTempDirectory("origins-iceglass-native-save-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();
        var file=dir.resolve(owner+".dat");
        try{
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
            var proof=IceglassFabricReceipt.readback(dir,plan,type,reg);
            need(IceglassNativeMutation.matches(plan,proof));
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}
            need(IceglassFabricReceipt.readback(dir,plan,type,reg)==null); // saved inventory without receipt
            var absent=sealed.method_10553();absent.method_10566("Inventory",new class_2499());
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(absent,out);}
            need(IceglassFabricReceipt.readback(dir,plan,type,reg)==null); // receipt without exact result
            var alias=dir.resolve("alias.dat");Files.createLink(alias,file);
            need(IceglassFabricReceipt.readback(dir,plan,type,reg)==null);
            Files.delete(alias);
            var off=IceglassFabricReceipt.explicitReview(false,null,null);
            need(off.beginNativeSave(null,null,plan)==null);
            var resolved=IceglassFabricReceipt.explicitReview(true,new IceglassFabricReceipt.Host(){
                public boolean authorizedFrozen(class_3218 w,class_3222 p,IceglassNativeMutation.Plan q){return false;}
                public Path playerDataDirectory(class_3218 w){return null;}
                public boolean frozenTicket(IceglassFabricReceipt.SaveTicket t){return true;}
            },type);
            need(resolved.beginNativeSave(null,null,plan)==null); // actual save ABI resolved; never invoked
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
            var ticket=new IceglassFabricReceipt.SaveTicket(plan,dir,reg,Thread.currentThread());
            need(resolved.verifyOffThread(ticket)==null);
            var verified=new java.util.concurrent.atomic.AtomicReference<IceglassNativeMutation.DurableProof>();
            var worker=new Thread(()->verified.set(resolved.verifyOffThread(ticket)));worker.start();worker.join();
            need(IceglassNativeMutation.matches(plan,verified.get()));
            var currentSeat=new IceglassNativeRead.Seat(seat.owner(),seat.session(),seat.world(),seat.tick(),seat.revision(),IceglassAdmission.CURRENT_GEOMETRY);
            var currentPlan=new IceglassNativeMutation.Plan(plan.nonce(),currentSeat,plan.selected(),plan.beforeSha(),plan.afterSha(),plan.before(),plan.after());
            need(IceglassFabricReceipt.readback(dir,currentPlan,type,reg)==null); // exact historical marker cannot settle current scope
            var currentSealed=IceglassFabricReceipt.fixtureRoot(root,IceglassFabricReceipt.mark(currentPlan),type,reg);
            try(var out=Files.newOutputStream(file)){class_2507.method_10634(currentSealed,out);}
            need(IceglassNativeMutation.matches(currentPlan,IceglassFabricReceipt.readback(dir,currentPlan,type,reg)));
            need(IceglassFabricReceipt.readback(dir,plan,type,reg)==null); // current marker cannot masquerade as historical

        }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
        System.out.println("Iceglass Fabric receipt and exact native player-file forced readback passed");
    }
}
