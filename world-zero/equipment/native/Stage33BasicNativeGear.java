package origins.equipment;

import com.google.gson.*;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_7923;
import net.minecraft.class_9279;
import net.minecraft.class_9285;
import net.minecraft.class_9300;
import net.minecraft.class_9334;

/** Ordinary gear exact source factory and detached signed-roll stat projection. No native stat application or issuer. */
final class Stage33BasicNativeGear {
    static final String INDEX="9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0";
    static final String SOURCE="d69aaa49d4e06b1ea858574276b5f67823867ec34dbab5d120e7e08f5f730534";
    private static final byte[] DOMAIN="origins/stage33-basic-gear-quality/1\0".getBytes(StandardCharsets.US_ASCII);
    private static final List<String> ROLES=List.of("Warrior","Rogue","Hunter","Mage","Priest");
    private static final Map<String,String> CARRIERS=Map.of("head","minecraft:leather_helmet","chest","minecraft:leather_chestplate","legs","minecraft:leather_leggings",
        "feet","minecraft:leather_boots","shield","minecraft:shield","weapon","minecraft:heart_of_the_sea","ring","minecraft:heart_of_the_sea",
        "necklace","minecraft:heart_of_the_sea","relic","minecraft:heart_of_the_sea");
    private static final Map<String,Integer> CAPS=Map.ofEntries(Map.entry("power",1200),Map.entry("max_health",1200),Map.entry("damage_reduction",840),
        Map.entry("recovery",400),Map.entry("spirit",1200),Map.entry("movement",500),Map.entry("guard_recovery",500),Map.entry("healing",1200),
        Map.entry("resource_capacity",1200),Map.entry("aim",900));
    private record D(String item,String label,String slot,String carrier,int level,int tier,int mask,Map<String,Integer> stats,String group){}
    static final class Index{
        private final Map<String,D> rows;
        Index(byte[] raw)throws Exception{
            if(raw==null||!INDEX.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw))))throw new IllegalArgumentException("wrong exact basic gear index");
            var data=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
            if(!"origins/stage33-basic-native-index/1".equals(data.get("schema").getAsString())||!SOURCE.equals(data.get("source").getAsString())||data.get("nativeIssuance").getAsBoolean())throw new IllegalArgumentException("wrong basic proposal");
            var out=new TreeMap<String,D>();var caps=data.getAsJsonObject("statCaps");
            if(!caps.keySet().equals(CAPS.keySet())||CAPS.entrySet().stream().anyMatch(e->caps.get(e.getKey()).getAsInt()!=e.getValue()))throw new IllegalArgumentException("stat cap mismatch");
            for(var entry:data.getAsJsonArray("rows")){
                var r=entry.getAsJsonObject();String id=r.get("identity").getAsString(),slot=r.get("slot").getAsString(),carrier=r.get("nativeCarrierProposal").getAsString();
                int tier=r.get("tier").getAsInt(),level=r.get("requiredLevel").getAsInt(),mask=r.get("roleMask").getAsInt();
                var stats=new TreeMap<String,Integer>();for(var st:r.getAsJsonObject("maximumStatsBasisPoints").entrySet())stats.put(st.getKey(),st.getValue().getAsInt());
                String group=r.get("affixGroup").isJsonNull()?null:r.get("affixGroup").getAsString();
                if(!id.matches("origins_equipment:(articuno|zapdos|moltres)/[a-z0-9_]{1,64}")||!carrier.equals(CARRIERS.get(slot))||
                    tier<1||tier>3||level!=1+(tier-1)*3||mask<1||mask>31||stats.isEmpty()||stats.entrySet().stream().anyMatch(e->!CAPS.containsKey(e.getKey())||e.getValue()<=0||e.getValue()>CAPS.get(e.getKey()))||
                    ("ring".equals(slot)?!Set.of("ring_offense","ring_defense").contains(group):group!=null))throw new IllegalArgumentException("invalid basic native descriptor");
                if(out.putIfAbsent(id,new D(id,r.get("label").getAsString(),slot,carrier,level,tier,mask,Map.copyOf(stats),group))!=null)throw new IllegalArgumentException("duplicate basic ID");
            }
            if(out.size()!=126)throw new IllegalArgumentException("incomplete basic native roster");rows=Map.copyOf(out);
        }
        Set<String> identities(){return rows.keySet();}
        String label(String item){var d=rows.get(item);return d==null?null:d.label;}
        boolean exactCarrier(String item,String carrier,String slot,int tier){var d=rows.get(item);return d!=null&&d.tier==tier&&d.carrier.equals(carrier)&&d.slot.equals(slot);}
        boolean previewCarrier(String item,String carrier){var d=rows.get(item);return d!=null&&d.tier==1&&d.carrier.equals(carrier);}
    }
    private static int lo(int grade){return switch(grade){case 1->70;case 2->85;case 3->96;default->0;};}
    private static int hi(int grade){return switch(grade){case 1->80;case 2->92;case 3->100;default->-1;};}
    static int quality(UUID serial,String item,int grade,SecretKey key){
        if(serial==null||serial.equals(new UUID(0,0))||item==null||!item.matches("origins_equipment:(articuno|zapdos|moltres)/[a-z0-9_]{1,64}")||grade<1||grade>3||
            key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return -1;
        int count=hi(grade)-lo(grade)+1;
        try{
            var size=BigInteger.ONE.shiftLeft(256);var mod=BigInteger.valueOf(count);var limit=size.subtract(size.mod(mod));
            var mac=Mac.getInstance("HmacSHA256");mac.init(key);
            var seed=(serial+"\n"+item+"\n"+grade+"\n").getBytes(StandardCharsets.US_ASCII);
            for(int n=0;n<64;n++){
                mac.update(DOMAIN);mac.update(seed);var h=new BigInteger(1,mac.doFinal(new byte[]{0,0,0,(byte)n}));
                if(h.compareTo(limit)<0)return lo(grade)+h.mod(mod).intValueExact();
            }
        }catch(Exception refused){return -1;}return -1;
    }
    static class_1799 detached(Index i,String item,UUID owner,UUID serial,int grade,long epoch,SecretKey key){
        if(i==null||item==null||owner==null||serial==null||owner.equals(serial)||owner.equals(new UUID(0,0))||epoch<1)return null;
        var d=i.rows.get(item);int roll=quality(serial,item,grade,key);if(d==null||roll<0)return null;
        var base=class_7923.field_41178.method_10223(class_2960.method_60654(d.carrier));
        if(base==null||!d.carrier.equals(class_7923.field_41178.method_10221(base).toString()))return null;
        var stack=new class_1799(base,1);stack.method_57379(class_9334.field_50071,1);
        stack.method_57379(class_9334.field_50239,class_2561.method_43470(d.label));stack.method_57379(class_9334.field_49636,new class_9285(List.of(),false));
        if(stack.method_7936()>0)stack.method_57379(class_9334.field_49630,new class_9300(false));
        var mark=new class_2487();mark.method_10569("schema",1);mark.method_25927("owner",owner);mark.method_25927("instance",serial);
        mark.method_10582("item",d.item);mark.method_10582("slot",d.slot);mark.method_10569("grade",grade);mark.method_10544("custody_epoch",epoch);
        mark.method_10569("required_level",d.level);mark.method_10569("tier",d.tier);mark.method_10569("role_mask",d.mask);mark.method_10569("quality_roll",roll);
        var root=new class_2487();root.method_10566("origins_basic_equipment",mark);stack.method_57379(class_9334.field_49628,class_9279.method_57456(root));
        return Stage33GearSlotProjection.identity(stack)==null?null:stack;
    }
    static Map<String,Integer> project(Index book,Stage33GearSlotProjection.Snapshot s,Stage33GearSlotProjection.Authority titles,String role,int level,SecretKey key){
        return projectInternal(book,s,titles,role,level,key,null);
    }
    /** Explicit visual-only counterpart. Legacy projection never accepts visual components; no implicit title migration. */
    static Map<String,Integer> projectVisual(Index book,Stage33GearSlotProjection.Snapshot s,Stage33GearSlotProjection.Authority titles,String role,int level,SecretKey key,Stage33BasicVisualStackFactory.Seat visuals){
        if(visuals==null||!visuals.accepts(book))return null;
        return projectInternal(book,s,titles,role,level,key,visuals);
    }
    private static Map<String,Integer> projectInternal(Index book,Stage33GearSlotProjection.Snapshot s,Stage33GearSlotProjection.Authority titles,String role,int level,SecretKey key,Stage33BasicVisualStackFactory.Seat visuals){
        if(book==null||s==null||!ROLES.contains(role)||level<1||level>10)return null;
        var view=Stage33GearSlotProjection.view(s,titles);if(view==null)return null;
        var result=new TreeMap<String,Integer>();CAPS.keySet().forEach(k->result.put(k,0));
        record RingChoice(Map<String,Integer> stats,String serial){}
        var rings=new TreeMap<String,RingChoice>();
        for(var v:view){
            if(!v.identity().item().startsWith("origins_equipment:")||!v.eligible())continue;var d=book.rows.get(v.identity().item());
            if(d==null||level<d.level||(d.mask&(1<<ROLES.indexOf(role)))==0)return null;
            var stack=s.slot(v.slot());var expected=visuals==null?detached(book,d.item,s.owner(),v.identity().instance(),v.identity().grade(),v.identity().epoch(),key):visuals.expected(book,d.item,s.owner(),v.identity().instance(),v.identity().grade(),v.identity().epoch(),key);
            if(expected==null||!class_1799.method_31577(expected,stack))return null;
            int roll=quality(v.identity().instance(),d.item,v.identity().grade(),key);
            var stats=new TreeMap<String,Integer>();d.stats.forEach((k,n)->stats.put(k,n*roll/100));
            if(d.group!=null){
                var old=rings.get(d.group);
                int sum=stats.values().stream().mapToInt(Integer::intValue).sum(),oldSum=old==null?-1:old.stats.values().stream().mapToInt(Integer::intValue).sum();
                String serial=v.identity().instance().toString().replace("-","");
                if(old==null||sum>oldSum||sum==oldSum&&serial.compareTo(old.serial)>0)rings.put(d.group,new RingChoice(stats,serial));
            }else stats.forEach((k,n)->result.merge(k,n,Integer::sum));
        }
        rings.values().forEach(ring->ring.stats.forEach((k,n)->result.merge(k,n,Integer::sum)));
        result.replaceAll((k,n)->Math.min(n,CAPS.get(k)));return Collections.unmodifiableMap(result);
    }
    private Stage33BasicNativeGear(){}
}
