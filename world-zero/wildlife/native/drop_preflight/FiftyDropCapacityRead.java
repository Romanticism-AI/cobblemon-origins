package origins.wilddrops;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import com.google.gson.JsonElement;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.regex.Pattern;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_6903;
import net.minecraft.class_8609;

/** Separate current stage33 native capacity read. The 153 proposed item descriptors
 * cannot become rewards unless independent held claim and stage authority ever mount. */
final class FiftyDropCapacityRead {
    static final String POLICY_INDEX="8efbd27786c9f0100bb41f5ef56f0d82a4db04ca7287cacc556658b1ea5acc30";
    static final String GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
    static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
    static final String PACKSET="8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873";
    static final String SLOT_POLICY="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296";
    static final String LOOT_POLICY="1a12f4df7184addc9c548afe416db82bfe2f0c15fce3fee26dc2ac8dc3e515bf";
    private static final Pattern HEX=Pattern.compile("[0-9a-f]{64}");
    private static final Pattern ITEM=Pattern.compile("origins:[a-z][a-z0-9_]{0,63}");
    record Seat(UUID owner,UUID session,UUID world,UUID deployment,long tick,long revision) {}
    record Claim(String key,String digest,UUID owner,String family,String slot,long generation,String terminal,String policy,List<NativeDropCapacityRead.Row> rows){Claim{rows=rows==null?null:List.copyOf(rows);}}
    record Capacity(Seat seat,String claim,String digest,List<NativeDropCapacityRead.Placement> placements){Capacity{placements=List.copyOf(placements);}}
    interface Host {
        /** Independently signed exact installed stage, actual authenticated seat, native inventory revision. */
        Seat seat(class_3218 world,class_3222 owner,String stage,String geometry,String packset,String manifest);
        /** Exact durable stage33 terminal loot claim and mailbox entitlement; no old/vault/fixture aliases. */
        Claim pending(Seat seat,String exactClaim);
    }
    static String hexid(UUID id){return id.toString().replace("-","");}
    static String claimKey(Seat seat,String slot,long generation,String terminal){
        if(seat==null||!present(seat.world())||!present(seat.deployment())||slot==null||!slot.matches("[a-z0-9_-]{1,90}/bed-01")||generation<1||!hex(terminal))throw new IllegalArgumentException("exact scoped claim identity");
        // Python canonical sorted scope fields; global loot policy separate from slot policy.
        String scope="{\"archive\":\""+GEOMETRY+"\",\"deployment\":\""+hexid(seat.deployment())+"\",\"packset\":\""+PACKSET+"\",\"policy\":\""+SLOT_POLICY+"\",\"stage\":\""+STAGE+"\",\"world\":\""+hexid(seat.world())+"\"}";
        return hash(("[\"ORIGINS/renewable-wild-loot-candidate/1\","+scope+",\""+slot+"\","+generation+",\""+terminal+"\",\""+LOOT_POLICY+"\"]").getBytes(StandardCharsets.US_ASCII));
    }
    static final class Index{
        final JsonObject families,items,slots;
        Index(byte[] raw){
            if(raw==null||raw.length<1||raw.length>150000||!POLICY_INDEX.equals(hash(raw)))throw new IllegalArgumentException("exact fifty candidate descriptor index required");
            var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
            if(!o.get("schema").getAsString().equals("origins/fifty-drop-capacity-off/1")||!o.get("geometry").getAsString().equals(GEOMETRY)||!o.get("stage").getAsString().equals(STAGE)||!o.get("packset").getAsString().equals(PACKSET)||!o.get("slotPolicy").getAsString().equals(SLOT_POLICY)||!o.get("lootPolicy").getAsString().equals(LOOT_POLICY)||o.get("nativeApproval").getAsBoolean())throw new IllegalArgumentException("wrong exact candidate policy scope");
            families=o.getAsJsonObject("families");items=o.getAsJsonObject("items");slots=o.getAsJsonObject("slots");if(families.size()!=90||items.size()!=153||slots.size()!=50)throw new IllegalArgumentException("wrong descriptor coverage");
        }
        boolean admits(Seat s,Claim c){
            if(s==null||c==null||!present(s.owner())||!present(s.session())||!present(s.world())||!present(s.deployment())||!s.owner().equals(c.owner())||!hex(c.key())||!hex(c.digest())||!hex(c.terminal())||!LOOT_POLICY.equals(c.policy())||c.rows()==null||c.rows().isEmpty()||c.rows().size()>2||c.generation()<1||!slots.has(c.slot())||!families.has(c.family()))return false;
            var slot=slots.getAsJsonObject(c.slot());var family=families.getAsJsonObject(c.family());if(!slot.get("family").getAsString().equals(c.family())||!slot.get("species").getAsString().equals(family.get("species").getAsString())||!c.key().equals(claimKey(s,c.slot(),c.generation(),c.terminal())))return false;
            String previous="";for(var row:c.rows()){
                if(row==null||row.units()!=1||row.id()==null||!ITEM.matcher(row.id()).matches()||row.id().compareTo(previous)<=0||!items.has(row.id()))return false;
                boolean exact=false;for(var id:family.getAsJsonArray("identities"))if(id.getAsString().equals(row.id()))exact=true;
                if(!exact)return false;previous=row.id();
            }
            return c.digest().equals(NativeDropCapacityRead.digest(c.key(),c.owner(),c.policy(),c.rows()));
        }
        class_1799 decode(DynamicOps<JsonElement> lookup,String item){var descriptor=items.getAsJsonObject(item);if(descriptor==null)throw new IllegalArgumentException("not in exact 153 source");return class_1799.field_24671.parse(lookup,descriptor).getOrThrow();}
    }
    private final Index index;private final Host host;private final Field connection;
    private FiftyDropCapacityRead(Index index,Host host,Field connection){this.index=index;this.host=host;this.connection=connection;}
    static FiftyDropCapacityRead candidateOnly(boolean enabled,byte[] raw,Host host)throws ReflectiveOperationException{
        if(!enabled)return new FiftyDropCapacityRead(null,null,null);Objects.requireNonNull(host);var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())throw new IllegalArgumentException("unexpected transport boundary");return new FiftyDropCapacityRead(new Index(raw),host,f);
    }
    private static boolean hex(String s){return s!=null&&HEX.matcher(s).matches()&&!s.equals("0".repeat(64));}
    private static boolean present(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static String hash(byte[] b){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private Seat seat(class_3218 w,class_3222 p) throws IllegalAccessException {
        if(host==null||w==null||p==null)return null;
        var s=w.method_8503();
        if(!(s instanceof class_3176)||!s.method_18854()||!s.method_3828()||!s.method_3860()
                ||!s.method_43500()||s.method_3724()||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)
                ||p.method_37908()!=w||p.method_31481()||!p.method_5805()
                ||p.field_13974.method_14257().method_8379()!=2||s.method_3760().method_14602(p.method_5667())!=p)
            return null;
        var handler=p.field_13987;
        if(handler==null||handler.method_32311()!=p)return null;
        var peer=(class_2535)connection.get(handler);
        if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()
                ||!(peer.method_10755() instanceof InetSocketAddress ip)||ip.getAddress()==null)return null;
        var profile=p.method_7334();
        if(profile==null||!p.method_5667().equals(profile.getId())||!s.method_3760().method_14614()
                ||!s.method_3760().method_14587(profile)||s.method_3760().method_14569(profile))return null;
        var result=host.seat(w,p,STAGE,GEOMETRY,PACKSET,POLICY_INDEX);
        return result!=null&&p.method_5667().equals(result.owner())&&present(result.session())
            &&present(result.world())&&present(result.deployment())&&!result.deployment().equals(result.world())&&result.tick()>=0&&result.tick()==w.method_8510()
            &&result.revision()>=0?result:null;
    }
    private static List<class_1799> snapshot(class_3222 p){
        var inv=p.method_31548();
        var out=new class_1799[36];
        for(int i=0;i<out.length;i++)out[i]=inv.method_5438(i).method_7972();
        return Arrays.asList(out);
    }
    private static boolean same(List<class_1799> prior,List<class_1799> fresh){
        for(int i=0;i<36;i++){
            var a=prior.get(i);var b=fresh.get(i);
            if(a.method_7960()!=b.method_7960()||!a.method_7960()
                &&(a.method_7947()!=b.method_7947()||!class_1799.method_31577(a,b)))return false;
        }
        return true;
    }
    Capacity preview(class_3218 w,class_3222 p,String key){
        if(!hex(key))return null;
        try {
            var first=seat(w,p); if(first==null)return null;
            var claim=host.pending(first,key);
            if(!index.admits(first,claim)||!claim.owner().equals(first.owner())||!key.equals(claim.key()))return null;
            var before=snapshot(p);
            var ops=class_6903.method_46632(JsonOps.INSTANCE,w.method_30349());
            var rows=claim.rows().stream().map(row->index.decode(ops,row.id())).toList();
            var path=NativeDropCapacityRead.plan(before,claim.rows(),rows);
            if(path.isEmpty()||!claim.equals(host.pending(first,key))||!first.equals(seat(w,p))
                    ||!same(before,snapshot(p)))return null;
            return new Capacity(first,key,claim.digest(),path.get());
        } catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
    }
}
