package origins.equipment;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7225;
import net.minecraft.class_7887;
import net.minecraft.class_7923;
import net.minecraft.class_9279;
import net.minecraft.class_9334;

final class Stage33GearSlotProjectionTest {
    private static int checks;
    private static void check(boolean b){checks++;if(!b)throw new AssertionError("case "+checks);}
    static class_1799 item(String name,UUID owner,UUID serial,String slot,int family){
        var item=new class_1799(class_7923.field_41178.method_10223(class_2960.method_60654("minecraft:"+name)),1);
        item.method_57379(class_9334.field_50071,1);
        var tag=new class_2487();tag.method_10569("schema",2);tag.method_25927("owner",owner);tag.method_25927("instance",serial);
        String f=String.format(Locale.ROOT,"F%03d",family);
        tag.method_10582("item","origins_signature:"+f.toLowerCase(Locale.ROOT)+"/test_item");
        tag.method_10582("slot",slot);tag.method_10582("family",f);tag.method_10582("species","cobblemon:fixture");
        tag.method_10569("grade",1);tag.method_10544("custody_epoch",1);
        var r=new class_2487();r.method_10566("origins_equipment",tag);item.method_57379(class_9334.field_49628,class_9279.method_57456(r));return item;
    }
    static class_2487 saved(Stage33GearSlotProjection.Snapshot s,class_7225.class_7874 registry){
        var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",s.owner());root.method_10569("SelectedItemSlot",s.selected());
        var ops=registry.method_57093(class_2509.field_11560);var items=new class_2499();
        for(int i=0;i<41;i++){
            var stack=s.stack(i);if(stack.method_7960())continue;
            var tag=(class_2487)class_1799.field_24671.encodeStart(ops,stack).getOrThrow();
            int raw=i<36?i:i==40?150:i+64;tag.method_10567("Slot",(byte)raw);items.add(tag);
        }
        root.method_10566("Inventory",items);
        var data=new HashMap<String,class_1799>();s.virtual().forEach((k,v)->data.put(k.name(),v));
        var holder=new class_2487();holder.method_10566(Stage33GearSlotProjection.ATTACHMENT,Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,data).getOrThrow());
        root.method_10566("fabric:attachments",holder);return root;
    }
    public static void main(String[] args){
        class_155.method_36208();class_2966.method_12851();
        var reg=class_7887.method_46817();var ops=reg.method_57093(class_2509.field_11560);
        var owner=UUID.randomUUID();var slots=Stage33GearSlotProjection.Slot.values();
        String[] nativeNames={"iron_helmet","iron_chestplate","iron_leggings","iron_boots","amethyst_shard","amethyst_shard","gold_nugget","heart_of_the_sea","iron_sword","shield"};
        var titles=new HashMap<UUID,Stage33GearSlotProjection.Title>();var inv=new class_1799[41];Arrays.fill(inv,class_1799.field_8037);
        for(int i=0;i<slots.length;i++){
            var serial=UUID.randomUUID();var stack=item(nativeNames[i],owner,serial,slots[i].kind,i+1);inv[i+10]=stack;
            var id=Stage33GearSlotProjection.identity(stack);check(id!=null);
            titles.put(serial,new Stage33GearSlotProjection.Title(id,stack.method_7972(),"1".repeat(64),Stage33GearSlotProjection.STAGE));
        }
        Stage33GearSlotProjection.Authority auth=(o,i)->titles.get(i);
        var state=new Stage33GearSlotProjection.Snapshot(owner,0,inv,Map.of());
        check(Stage33GearSlotProjection.view(state,auth).isEmpty());
        for(int i=0;i<10;i++){
            var next=Stage33GearSlotProjection.move(state,slots[i],i+10,true,auth);check(next!=null&&next.stack(i+10).method_7960());
            check(class_1799.method_31577(next.slot(slots[i]),inv[i+10]));check(!state.stack(i+10).method_7960());
            check(Stage33GearSavedProjection.readback(saved(next,reg),state,slots[i],i+10,true,auth,reg));
            check(!Stage33GearSavedProjection.readback(saved(state,reg),state,slots[i],i+10,true,auth,reg));state=next;
        }
        check(Stage33GearSlotProjection.view(state,auth).size()==10&&state.virtual().size()==4);
        Stage33GearSlotProjection.Authority revoked=(o,i)->{var t=titles.get(i);return t==null?null:new Stage33GearSlotProjection.Title(t.identity(),t.issued(),null,t.stage());};
        check(Stage33GearSlotProjection.view(state,revoked).stream().noneMatch(Stage33GearSlotProjection.View::eligible));
        var removed=Stage33GearSlotProjection.move(state,slots[5],15,false,revoked);
        check(removed!=null&&removed.slot(slots[5]).method_7960());
        check(Stage33GearSlotProjection.move(removed,slots[5],15,true,revoked)==null);

        var exact=saved(state,reg);check(Stage33GearSavedProjection.same(state,Stage33GearSavedProjection.read(exact,owner,reg)));
        var absent=exact.method_10553();absent.method_10562("fabric:attachments").method_10551(Stage33GearSlotProjection.ATTACHMENT);
        check(Stage33GearSavedProjection.read(absent,owner,reg)==null);
        var dup=exact.method_10553();var items=(class_2499)dup.method_10580("Inventory");items.add(items.get(0));check(Stage33GearSavedProjection.read(dup,owner,reg)==null);
        var raw=new HashMap<String,class_1799>();state.virtual().forEach((k,v)->raw.put(k.name(),v));
        var coded=Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,raw).getOrThrow();
        var decoded=Stage33GearSlotProjection.VIRTUAL_CODEC.parse(ops,coded).getOrThrow();check(decoded.size()==4&&class_1799.method_31577(raw.get("RING_2"),decoded.get("RING_2")));
        var bad=new HashMap<>(raw);bad.put("RING_2",raw.get("RING_1"));check(Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,bad).error().isPresent());
        bad=new HashMap<>(raw);bad.put("SHIELD",raw.get("RELIC"));check(Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,bad).error().isPresent());
        bad=new HashMap<>(raw);bad.put("RING_2",item("gold_nugget",UUID.randomUUID(),UUID.randomUUID(),"ring",7));check(Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,bad).error().isPresent());
        check(Stage33GearSlotProjection.move(state,slots[4],20,true,auth)==null);check(Stage33GearSlotProjection.view(state,(o,i)->null)==null);
        var shadow=new class_1799[41];for(int i=0;i<41;i++)shadow[i]=state.stack(i);shadow[20]=state.slot(slots[5]);
        var duplicate=new Stage33GearSlotProjection.Snapshot(owner,0,shadow,state.virtual());check(Stage33GearSlotProjection.view(duplicate,auth)==null);
        for(int i=0;i<10;i++){
            var next=Stage33GearSlotProjection.move(state,slots[i],i+10,false,auth);
            check(next!=null&&next.slot(slots[i]).method_7960()&&class_1799.method_31577(next.stack(i+10),inv[i+10]));
            check(Stage33GearSavedProjection.readback(saved(next,reg),state,slots[i],i+10,false,auth,reg));state=next;
        }
        check(Stage33GearSlotProjection.view(state,auth).isEmpty()&&state.virtual().isEmpty());
        var falseHead=item("amethyst_shard",owner,UUID.randomUUID(),"head",1);inv[30]=falseHead;
        var falseId=Stage33GearSlotProjection.identity(falseHead);titles.put(falseId.instance(),new Stage33GearSlotProjection.Title(falseId,falseHead,"1".repeat(64),Stage33GearSlotProjection.STAGE));
        check(Stage33GearSlotProjection.move(new Stage33GearSlotProjection.Snapshot(owner,0,inv,Map.of()),slots[0],30,true,auth)==null);
        int[] reads={0};check(Stage33GearSlotProjection.move(state,slots[5],15,true,(o,i)->++reads[0]==1?titles.get(i):null)==null);
        check(!Stage33GearSlotProjection.mounted());
        System.out.println("PASS "+checks+" native physical/virtual equipment custody and exact same-file readback; detached only");
    }
}
