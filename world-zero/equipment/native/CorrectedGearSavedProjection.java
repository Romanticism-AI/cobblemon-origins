package origins.equipment;

import java.io.*;
import java.security.*;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2520;
import net.minecraft.class_7225;

/** Corrected-only same-file inventory and virtual attachment: old metadata cannot alias a fresh profile. */
final class CorrectedGearSavedProjection {
    static final String VIRTUAL="origins:corrected_woodland_virtual_gear_v1";
    static final String DOMAIN="origins/corrected-woodland-gear-inventory/1";
    private static final int LIMIT=2*1024*1024;
    private CorrectedGearSavedProjection(){}
    static boolean legacyAbsent(class_2487 attachments){return attachments!=null&&!attachments.method_10541().contains(Stage33GearSlotProjection.ATTACHMENT)&&!attachments.method_10541().contains(Stage33GearOperationReceipt.ID)&&!attachments.method_10541().contains(Stage33BasicCraftReceipt.ID);}
    static Stage33GearSlotProjection.Snapshot read(class_2487 root,UUID owner,class_7225.class_7874 registry){
        if(root==null||registry==null||owner==null||!root.method_10573("DataVersion",3)||root.method_10550("DataVersion")!=Stage33GearSavedProjection.VERSION||!root.method_25928("UUID")||!owner.equals(root.method_25926("UUID"))||!root.method_10573("SelectedItemSlot",3)||!root.method_10573("fabric:attachments",10))return null;
        int selected=root.method_10550("SelectedItemSlot");if(selected<0||selected>8)return null;var attachments=root.method_10562("fabric:attachments");if(!legacyAbsent(attachments)||!attachments.method_10573(VIRTUAL,10)||!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return null;
        try{var inventory=new class_1799[41];Arrays.fill(inventory,class_1799.field_8037);var seen=new boolean[41];var ops=registry.method_57093(class_2509.field_11560);
            for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return null;int raw=Byte.toUnsignedInt(n.method_10571("Slot"));int i=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(i<0||seen[i])return null;seen[i]=true;inventory[i]=class_1799.field_24671.parse(ops,n).getOrThrow();if(inventory[i].method_7960())return null;}
            var gear=Stage33GearSlotProjection.VIRTUAL_CODEC.parse(ops,attachments.method_10580(VIRTUAL)).getOrThrow();var virtual=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);for(var e:gear.entrySet())virtual.put(Stage33GearSlotProjection.Slot.valueOf(e.getKey()),e.getValue());return new Stage33GearSlotProjection.Snapshot(owner,selected,inventory,virtual);
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    static boolean same(Stage33GearSlotProjection.Snapshot a,Stage33GearSlotProjection.Snapshot b){
        if(a==null||b==null||!a.owner().equals(b.owner())||a.selected()!=b.selected())return false;
        for(int i=0;i<41;i++)if(!class_1799.method_7973(a.stack(i),b.stack(i)))return false;
        for(var slot:Stage33GearSlotProjection.Slot.values())if(slot.virtual()&&!class_1799.method_7973(a.slot(slot),b.slot(slot)))return false;
        return true;
    }
    private static void nbt(DataOutputStream d,class_2520 v,int depth)throws IOException{
        if(depth>32)throw new IOException("nested item data");d.writeByte(v.method_10711());
        if(v instanceof class_2487 c){var keys=c.method_10541().stream().sorted().toList();d.writeInt(keys.size());for(var k:keys){d.writeUTF(k);nbt(d,c.method_10580(k),depth+1);}}
        else if(v instanceof class_2499 l){d.writeInt(l.size());for(var t:l)nbt(d,t,depth+1);}else v.method_10713(d);
    }
    static String digest(Stage33GearSlotProjection.Snapshot s,class_7225.class_7874 registry){
        if(s==null||registry==null)return null;try{var ops=registry.method_57093(class_2509.field_11560);var bytes=new ByteArrayOutputStream(){@Override public synchronized void write(int b){if(count>=LIMIT)throw new IllegalArgumentException("inventory limit");super.write(b);}@Override public synchronized void write(byte[] b,int off,int len){if(len<0||len>LIMIT-count)throw new IllegalArgumentException("inventory limit");super.write(b,off,len);}};
            try(var out=new DataOutputStream(bytes)){out.writeUTF(DOMAIN);out.writeUTF(s.owner().toString());out.writeInt(s.selected());var cells=new ArrayList<class_1799>();for(int i=0;i<41;i++)cells.add(s.stack(i));for(var slot:Stage33GearSlotProjection.Slot.values())if(slot.virtual())cells.add(s.slot(slot));for(var stack:cells){out.writeBoolean(!stack.method_7960());if(!stack.method_7960())nbt(out,class_1799.field_24671.encodeStart(ops,stack).getOrThrow(),0);}}
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes.toByteArray()));
        }catch(IOException|GeneralSecurityException|RuntimeException|LinkageError denied){return null;}
    }
}
