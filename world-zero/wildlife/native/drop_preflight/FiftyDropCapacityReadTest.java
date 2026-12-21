package origins.wilddrops;
import com.mojang.serialization.JsonOps;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_6903;
import net.minecraft.class_7887;
final class FiftyDropCapacityReadTest{
    static int cases;static void need(boolean ok){if(!ok)throw new AssertionError("case "+cases);cases++;}
    static UUID u(int n){return new UUID(0,n);}
    public static void main(String[] args)throws Exception{
        byte[] bytes=Files.readAllBytes(Path.of(args[0]));var index=new FiftyDropCapacityRead.Index(bytes);need(index.items.size()==153&&index.slots.size()==50&&index.families.size()==90);
        byte[] changed=bytes.clone();changed[0]=' ';try{new FiftyDropCapacityRead.Index(changed);throw new AssertionError("altered index");}catch(IllegalArgumentException ok){cases++;}
        class_155.method_36208();class_2966.method_12851();var ops=class_6903.method_46632(JsonOps.INSTANCE,class_7887.method_46817());
        for(String name:index.items.keySet()){var item=index.decode(ops,name);need(!item.method_7960()&&item.method_7947()==1&&item.method_7914()==64);}
        var seat=new FiftyDropCapacityRead.Seat(u(1),u(3),u(2),u(4),123,1);String slot="frostpine-hollow/bed-01",terminal="a".repeat(64);
        String family=index.slots.getAsJsonObject(slot).get("family").getAsString();var identities=index.families.getAsJsonObject(family).getAsJsonArray("identities");
        var rows=List.of(new NativeDropCapacityRead.Row(identities.get(0).getAsString(),1),new NativeDropCapacityRead.Row(identities.get(1).getAsString(),1));
        String key=FiftyDropCapacityRead.claimKey(seat,slot,1,terminal);need(key.equals("c58bc2a284c0ff59d985a9fe569efc9deecce0662241624d580c07af90ac7fd5"));String policy=FiftyDropCapacityRead.LOOT_POLICY,digest=NativeDropCapacityRead.digest(key,seat.owner(),policy,rows);
        var c=new FiftyDropCapacityRead.Claim(key,digest,seat.owner(),family,slot,1,terminal,policy,rows);need(index.admits(seat,c));
        need(!index.admits(seat,new FiftyDropCapacityRead.Claim(key,digest,seat.owner(),family,slot,2,terminal,policy,rows)));
        need(!index.admits(new FiftyDropCapacityRead.Seat(u(1),u(3),u(9),u(4),123,1),c));
        var foreign=List.of(new NativeDropCapacityRead.Row("origins:drop_f001_basalt_knuckle",1));need(!index.admits(seat,new FiftyDropCapacityRead.Claim(key,NativeDropCapacityRead.digest(key,seat.owner(),policy,foreign),seat.owner(),family,slot,1,terminal,policy,foreign)));
        need(!index.admits(seat,new FiftyDropCapacityRead.Claim(key,digest,seat.owner(),family,slot,1,terminal,policy,rows.reversed())));
        var a=index.decode(ops,rows.getFirst().id());var b=index.decode(ops,rows.getLast().id());var full=a.method_7972();full.method_7939(64);var merge=a.method_7972();merge.method_7939(63);var inventory=new ArrayList<>(Collections.nCopies(36,full));inventory.set(4,merge);
        need(NativeDropCapacityRead.plan(inventory,rows,List.of(a,b)).isEmpty());inventory.set(35,class_1799.field_8037);need(NativeDropCapacityRead.plan(inventory,rows,List.of(a,b)).orElseThrow().size()==2);need(merge.method_7947()==63&&inventory.get(35).method_7960());
        need(FiftyDropCapacityRead.candidateOnly(false,null,null).preview(null,null,key)==null);
        System.out.println("PASS "+cases+" independent stage33 native 153 stack codecs, exact 50 habitat scope, cross-family and full inventory refusal; no live deposit");
        System.out.println("claimGolden="+key);
    }
}
