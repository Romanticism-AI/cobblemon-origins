package origins.iceglass;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HexFormat;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.function.IntFunction;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_7225;
import net.minecraft.class_9334;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Exact native slot and same-file receipt read boundary. No issuer/mutation/registration. */
final class IceglassNativeRead {
    record Pick(UUID owner,UUID serial,int uses,String hand){}
    record Cell(String unitDigest,int count,Integer material,Pick pick){}
    record Seat(UUID owner,UUID session,UUID world,long tick,long revision,String geometry){
        Seat(UUID owner,UUID session,UUID world,long tick,long revision){this(owner,session,world,tick,revision,IceglassAdmission.GEOMETRY);}
    }
    record Slots(Seat seat,int selected,List<Cell> cells){}
    record Saved(UUID nonce,UUID owner,UUID session,UUID world,long revision,
                 String beforeSha,String afterSha,int selected,List<Cell> cells,String geometry){
        Saved(UUID nonce,UUID owner,UUID session,UUID world,long revision,String beforeSha,String afterSha,int selected,List<Cell> cells){this(nonce,owner,session,world,revision,beforeSha,afterSha,selected,cells,IceglassAdmission.GEOMETRY);}
    }
    interface Host {
        /** Independently authenticated current world/session and durable revision, not scoreboard spoof. */
        Seat seat(class_3218 world,class_3222 player);
    }
    private final Host host;
    private IceglassNativeRead(Host host){this.host=host;}
    static IceglassNativeRead explicitReview(boolean approved,Host host){
        return new IceglassNativeRead(approved?java.util.Objects.requireNonNull(host):null);
    }
    static boolean uuid(UUID v){return v!=null&&(v.getMostSignificantBits()!=0||v.getLeastSignificantBits()!=0);}
    static boolean hash(String s){return s!=null&&s.matches("[0-9a-f]{64}");}
    static String digest(String s){
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(
            ("origins/iceglass-native-unit/1\n"+s).getBytes(StandardCharsets.UTF_8)));}
        catch(java.security.NoSuchAlgorithmException e){throw new IllegalStateException(e);}
    }
    private static String ints(UUID v){
        long a=v.getMostSignificantBits(),b=v.getLeastSignificantBits();
        return "[I;"+(int)(a>>>32)+","+(int)a+","+(int)(b>>>32)+","+(int)b+"]";
    }
    static String pickText(UUID owner,UUID serial,int uses){
        return "{components:{\"minecraft:custom_data\":{origins_forge:{commercial:1b,owner:"+ints(owner)+
            ",realm:1,serial:"+ints(serial)+",tier:2,uses:"+uses+
            "}},\"minecraft:custom_model_data\":423215,\"minecraft:custom_name\":'\"Moraine Pick\"',\"minecraft:unbreakable\":{}},count:1,id:\"minecraft:stone_pickaxe\"}";
    }
    static String materialText(int i){
        var kind=i<3?"ore":"ingot";int q=i%3+1;
        return "{components:{\"minecraft:custom_data\":{origins_forge:{"+kind+":1b,quality:"+q+
            ",realm:1}},\"minecraft:custom_model_data\":"+(i<3?423213:423214)+
            ",\"minecraft:custom_name\":'\"Frostiron "+(i<3?"Ore":"Ingot")+" Q"+q+
            "\"'},count:1,id:\"minecraft:"+(i<3?"raw_iron":"iron_ingot")+"\"}";
    }
    static Cell cell(class_1799 stack,int index,int selected,class_7225.class_7874 registry){
        if(stack==null||stack.method_7960())throw new IllegalArgumentException("not a complete nonempty slot");
        int count=stack.method_7947();
        if(count<1||count>64||count>stack.method_7914())throw new IllegalArgumentException("native stack count");
        var ops=registry.method_57093(class_2509.field_11560);
        var nbt=class_1799.field_24671.encodeStart(ops,stack.method_46651(1)).getOrThrow();
        if(!(nbt instanceof class_2487))throw new IllegalArgumentException("native compound");
        String text=nbt.toString();if(text.length()>131072)throw new IllegalArgumentException("oversized evidence");
        var d=stack.method_57824(class_9334.field_49628);
        if(d!=null){
            var root=d.method_57461();
            if(root.method_10573("origins_forge",10)){
                var tag=root.method_10562("origins_forge");
                boolean looksPick=tag.method_10541().stream().anyMatch(Set.of("commercial","owner","serial","uses")::contains);
                if(looksPick){
                    if(count!=1||!tag.method_25928("owner")||!tag.method_25928("serial")
                            ||!tag.method_10573("uses",3))throw new IllegalArgumentException("malformed commercial pick");
                    var owner=tag.method_25926("owner");var serial=tag.method_25926("serial");int uses=tag.method_10550("uses");
                    if(!uuid(owner)||!uuid(serial)||uses<0||uses>18||!text.equals(pickText(owner,serial,uses)))
                        throw new IllegalArgumentException("noncanonical commercial pick");
                    return new Cell(digest(text),1,null,new Pick(owner,serial,uses,index==selected?"mainhand":"inventory"));
                }
                if(tag.method_10573("realm",3)&&tag.method_10550("realm")==1){
                    boolean ore=tag.method_10541().contains("ore"),ingot=tag.method_10541().contains("ingot");
                    if(ore||ingot){
                        if(ore==ingot||!tag.method_10573("quality",3))throw new IllegalArgumentException("malformed material");
                        int q=tag.method_10550("quality");int i=(ore?0:3)+q-1;
                        if(q<1||q>3||!text.equals(materialText(i)))throw new IllegalArgumentException("noncanonical material");
                        return new Cell(digest(text),count,i,null);
                    }
                }
            }
        }
        return new Cell(digest(text),count,null,null);
    }
    static List<Cell> read(IntFunction<class_1799> slots,int selected,class_7225.class_7874 registry){
        if(slots==null||selected<0||selected>8||registry==null)return null;
        try{
            var out=new ArrayList<Cell>(41);var serials=new java.util.HashSet<UUID>();
            for(int i=0;i<41;i++){
                var a=slots.apply(i);if(a==null)return null;
                Cell c=a.method_7960()?null:cell(a,i,selected,registry);
                if(c!=null&&c.pick()!=null&&!serials.add(c.pick().serial()))return null;
                out.add(c);
            }
            return Collections.unmodifiableList(out);
        }catch(RuntimeException|LinkageError malformed){return null;}
    }
    Slots capture(class_3218 world,class_3222 player){
        if(host==null||world==null||player==null)return null;
        try{
            var server=world.method_8503();
            if(!server.method_18854()||!server.method_3828()||player.method_37908()!=world
                    ||server.method_3760().method_14602(player.method_5667())!=player
                    ||!player.method_5805()||player.method_31481())return null;
            Seat seat=host.seat(world,player);
            if(seat==null||!player.method_5667().equals(seat.owner())||!uuid(seat.world())||!uuid(seat.session())
                    ||seat.tick()!=world.method_8510()||seat.revision()<0)return null;
            var inv=player.method_31548();int selected=inv.field_7545;
            var first=read(i->inv.method_5438(i),selected,world.method_30349());
            var second=read(i->inv.method_5438(i),inv.field_7545,world.method_30349());
            if(first==null||!first.equals(second)||selected!=inv.field_7545||!seat.equals(host.seat(world,player)))return null;
            return new Slots(seat,selected,first);
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    static Saved readSaved(class_2487 root,class_7225.class_7874 registry){
        // The host must read actual durable player-file bytes and supply their
        // digest. This method only decodes one native root, never writes it.
        if(root==null||registry==null||!root.method_25928("UUID")
                ||!root.method_10573("origins_iceglass_receipt",10))return null;
        return readSavedWithReceipt(root,root.method_10562("origins_iceglass_receipt"),registry);
    }
    static Saved readSavedWithReceipt(class_2487 root,class_2487 receipt,class_7225.class_7874 registry){
        if(root==null||receipt==null||registry==null||!root.method_25928("UUID")
                ||!root.method_10573("Inventory",9)||!root.method_10573("SelectedItemSlot",3))return null;
        try{
            boolean scoped=receipt.method_10573("geometry",8);
            if(!(scoped?receipt.method_10541().equals(Set.of("schema","nonce","owner","session","world","revision","before","after","geometry")):receipt.method_10541().equals(Set.of("schema","nonce","owner","session","world","revision","before","after")))
                    ||!receipt.method_10573("schema",3)||receipt.method_10550("schema")!=1
                    ||!receipt.method_25928("nonce")||!receipt.method_25928("owner")||!receipt.method_25928("session")
                    ||!receipt.method_25928("world")||!receipt.method_10573("revision",4)
                    ||!receipt.method_10573("before",8)||!receipt.method_10573("after",8))return null;
            var owner=receipt.method_25926("owner");var nonce=receipt.method_25926("nonce");
            var world=receipt.method_25926("world");var session=receipt.method_25926("session");
            long revision=receipt.method_10537("revision");String before=receipt.method_10558("before"),after=receipt.method_10558("after");String geometry=scoped?receipt.method_10558("geometry"):IceglassAdmission.GEOMETRY;
            if(!geometry.equals(IceglassAdmission.GEOMETRY)&&!geometry.equals(IceglassAdmission.CURRENT_GEOMETRY))return null;
            if(!root.method_25926("UUID").equals(owner)||!uuid(owner)||!uuid(nonce)||!uuid(world)||!uuid(session)
                    ||revision<1||!hash(before)||!hash(after))return null;
            int selected=root.method_10550("SelectedItemSlot");
            if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return null;
            class_1799[] slots=new class_1799[41];java.util.Arrays.fill(slots,class_1799.field_8037);
            var seen=new boolean[41];var ops=registry.method_57093(class_2509.field_11560);
            for(var element:list){
                if(!(element instanceof class_2487 slot)||!slot.method_10573("Slot",1))return null;
                int raw=Byte.toUnsignedInt(slot.method_10571("Slot"));int i=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;
                if(i<0||seen[i])return null;seen[i]=true;
                slots[i]=class_1799.field_24671.parse(ops,slot).getOrThrow();
                if(slots[i].method_7960())return null;
            }
            var cells=read(i->slots[i],selected,registry);
            return cells==null?null:new Saved(nonce,owner,session,world,revision,before,after,selected,cells,geometry);
        }catch(RuntimeException|LinkageError refused){return null;}
    }
}
