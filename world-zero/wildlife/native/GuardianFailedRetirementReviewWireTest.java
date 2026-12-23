package origins.nativeproof;

import com.google.gson.*;
import java.nio.file.*;
import java.util.*;

/** Exact detached Python-to-Java review wire; not native safe-seat auth. */
final class GuardianFailedRetirementReviewWireTest {
    private static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
    public static void main(String[] args)throws Exception{
        var wrapper=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();
        var hex=HexFormat.of();byte[] raw=hex.parseHex(wrapper.get("raw").getAsString()),key=hex.parseHex(wrapper.get("key").getAsString());String tag=wrapper.get("tag").getAsString();
        var j=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();need(j.size()==2&&GuardianFailedRetirementAuthority.DOMAIN.equals(j.get(0).getAsString()),"domain");var v=j.get(1).getAsJsonObject();
        var expected=new TreeMap<String,Object>();var scope=new TreeMap<String,String>();v.getAsJsonObject("scope").entrySet().forEach(e->scope.put(e.getKey(),e.getValue().getAsString()));expected.put("scope",scope);
        for(String name:List.of("boot","run","nonce","permitSha","reason"))expected.put(name,v.get(name).getAsString());
        for(String name:List.of("seats","specimens")){var rows=new ArrayList<List<String>>();for(var element:v.getAsJsonArray(name)){var row=new ArrayList<String>();for(var x:element.getAsJsonArray())row.add(x.getAsString());rows.add(List.copyOf(row));}expected.put(name,List.copyOf(rows));}
        long n=v.get("issued").getAsLong(),end=v.get("expires").getAsLong();expected.put("issued",n);expected.put("expires",end);
        need(GuardianFailedRetirementAuthority.exactWire(raw,tag,key,expected,n,n,end),"actual Python canonical review");need(GuardianFailedRetirementAuthority.exactWire(raw,tag,key,expected,end-1,n,end),"inside short review");
        need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,expected,n-1,n,end),"future");need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,expected,end,n,end),"expired");
        need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,expected,n,n,n+121),"overlong");need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,new byte[32],expected,n,n,end),"wrong key");
        var wrong=new TreeMap<>(expected);wrong.put("reason","loss");need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,wrong,n,n,end),"changed native failure reason");
        wrong=new TreeMap<>(expected);wrong.put("permitSha","0".repeat(64));need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,wrong,n,n,end),"changed permit");
        wrong=new TreeMap<>(expected);wrong.put("boot","0".repeat(32));need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,wrong,n,n,end),"changed boot");
        wrong=new TreeMap<>(expected);wrong.put("seats",List.of());need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,wrong,n,n,end),"changed seats");
        wrong=new TreeMap<>(expected);wrong.put("specimens",List.of());need(!GuardianFailedRetirementAuthority.exactWire(raw,tag,key,wrong,n,n,end),"changed specimens");
        System.out.println("guardian failure review native canonical wire: PASS (11 checks, actual native safe-seat auth not mounted)");
    }
}
