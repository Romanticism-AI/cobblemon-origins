package origins.wilddrops;

import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_6903;
import net.minecraft.class_7887;
import net.minecraft.class_9280;
import net.minecraft.class_9334;

final class NativeDropCapacityReadTest {
    private NativeDropCapacityReadTest(){}
    private static void need(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    private static final UUID OWNER=UUID.fromString("01234567-89ab-cdef-0123-456789abcdef");
    private static final String KEY="a".repeat(64);
    private static final String POLICY="a55e3553062f97d0ee9f74afbe7e0c8e3a4414bd32a4f840649ab8a529727471";
    private static final String DIGEST="557bf086bcb73644ebcd7a572b66265e725a5fc7a6261d03fc6547f12e697a86";
    private static final String RARE="origins:drop_f039_venom_seal";
    private static final String COMMON="origins:drop_shared_marsh_hide";
    public static void main(String[] args)throws Exception{
        byte[] input=Files.readAllBytes(Path.of(args[0]));
        var index=new NativeDropCapacityRead.Index(input);
        try{
            byte[] edited=input.clone();edited[edited.length-1]=' ';
            new NativeDropCapacityRead.Index(edited);throw new AssertionError("edited manifest accepted");
        }catch(IllegalArgumentException expected){/* exact pin */}
        var rows=List.of(new NativeDropCapacityRead.Row(RARE,1),new NativeDropCapacityRead.Row(COMMON,1));
        need(index.admits(new NativeDropCapacityRead.Claim(KEY,DIGEST,OWNER,POLICY,rows)),"actual Python outbox digest differs");
        need(!index.admits(new NativeDropCapacityRead.Claim(KEY,DIGEST,UUID.randomUUID(),POLICY,rows)),"wrong owner");
        need(!index.admits(new NativeDropCapacityRead.Claim(KEY,DIGEST,OWNER,POLICY,rows.reversed())),"reordered delivery");
        for(String bad:List.of("origins:drop_f014_wick_wax","origins:drop_f002_lullaby_topknot","origins:fake")){
            var mixed=List.of(new NativeDropCapacityRead.Row(bad,1));
            var forged=NativeDropCapacityRead.digest(KEY,OWNER,POLICY,mixed);
            need(!index.admits(new NativeDropCapacityRead.Claim(KEY,forged,OWNER,POLICY,mixed)),"unauthorized catalog row");
        }
        need(NativeDropCapacityRead.reviewed(false,null,null).preview(null,null,KEY)==null,"closed live reader");
        try {
            NativeDropCapacityRead.reviewed(true,input,null);
            throw new AssertionError("host authority missing");
        }catch(NullPointerException expected){/* closed */}
        class_155.method_36208();
        class_2966.method_12851();
        var ops=class_6903.method_46632(JsonOps.INSTANCE,class_7887.method_46817());
        for(String k:JsonParser.parseString(new String(input,StandardCharsets.UTF_8)).getAsJsonObject()
                .getAsJsonObject("items").keySet()){
            var nativeItem=index.decode(ops,k);
            need(!nativeItem.method_7960()&&nativeItem.method_7947()==1&&nativeItem.method_7914()==64,
                 "actual codec failed for "+k);
        }
        var r=index.decode(ops,RARE);var c=index.decode(ops,COMMON);
        var full=r.method_7972();full.method_7939(64);
        var merge=r.method_7972();merge.method_7939(63);
        var main=new ArrayList<>(Collections.nCopies(36,full));
        need(NativeDropCapacityRead.plan(main,rows,List.of(r,c)).isEmpty(),"full accepted");
        main.set(4,merge);
        need(NativeDropCapacityRead.plan(main,rows,List.of(r,c)).isEmpty(),"one available for two escaped");
        need(merge.method_7947()==63,"partial capacity mutated existing native stack");
        main.set(35,class_1799.field_8037);
        var want=List.of(new NativeDropCapacityRead.Placement(RARE,4,63,64),new NativeDropCapacityRead.Placement(COMMON,35,0,1));
        need(NativeDropCapacityRead.plan(main,rows,List.of(r,c)).orElseThrow().equals(want),"merge plus concrete free slot");
        need(main.get(35).method_7960()&&main.get(4).method_7947()==63,"preflight produced material or mutated stack");
        var large=full.method_7972();
        large.method_57379(class_9334.field_50071,99);
        large.method_7939(72);
        main.set(12,large);
        need(large.method_7914()==99&&NativeDropCapacityRead.plan(main,rows,List.of(r,c)).orElseThrow().equals(want),
             "valid occupied native 99-cap stack should not block another pair");
        need(large.method_7947()==72,"unrelated legitimate stack changed");
        var fake=merge.method_7972();
        fake.method_57379(class_9334.field_49637,new class_9280(641999));
        main.set(4,fake);
        need(NativeDropCapacityRead.plan(main,rows,List.of(r,c)).isEmpty(),"same carrier wrong component merged");
        main.add(class_1799.field_8037);
        need(NativeDropCapacityRead.plan(main,rows,List.of(r,c)).isEmpty(),"offhand/excess slot used");
        System.out.println("Canonical native drop preflight and all 136 codecs passed");
    }
}
