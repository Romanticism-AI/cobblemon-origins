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

/** Unregistered exact inventory capacity observation. Neither an inventory writer nor a receipt authority. */
final class NativeDropCapacityRead {
    static final String POLICY_INDEX="15eaa3deaddef866535056cbfb053cef0416150b18f74338d1296044289aa52f";
    static final String BASE_RUNTIME="c3980ea5c25865dd9b3d270bcc2e180c6618a7a5ce9629038165f88af582d275";
    private static final Pattern HEX=Pattern.compile("[0-9a-f]{64}");
    private static final Pattern ITEM=Pattern.compile("origins:[a-z][a-z0-9_]{0,63}");
    record Seat(UUID owner,UUID session,UUID world,long tick,long revision) {}
    record Row(String id,int units) {}
    record Claim(String key,String digest,UUID owner,String policy,List<Row> rows) {
        Claim {rows=rows==null?null:List.copyOf(rows);}
    }
    record Placement(String item,int slot,int priorCount,int newCount) {}
    record Capacity(Seat seat,String claim,String digest,List<Placement> placements) {
        Capacity {placements=List.copyOf(placements);}
    }
    interface Host {
        /** Current authenticated installed deployment and persistent inventory revision.
         * No fixture, login bypass, role spoof or client-supplied revision. */
        Seat seat(class_3218 world,class_3222 owner,String reviewedRuntime,String manifest);
        /** Return only the independently authorized, currently pending exactly owned outbox claim.
         * Unknown or settled claims are absent here; this does not supplement sink receipt lookup. */
        Claim pending(Seat seat,String exactClaim);
    }
    static final class Index {
        private final JsonObject policy,items;
        Index(byte[] raw) {
            if(raw==null||raw.length<1||raw.length>150_000||!POLICY_INDEX.equals(hash(raw)))
                throw new IllegalArgumentException("Only the exact reviewed canonical policy index is accepted");
            var outer=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
            if(!outer.get("schema").getAsString().equals("origins/drop-capacity-preflight/1")
                    ||!outer.get("runtime").getAsString().equals(BASE_RUNTIME))
                throw new IllegalArgumentException("Unreviewed policy schema");
            policy=outer.getAsJsonObject("policies");items=outer.getAsJsonObject("items");
            if(policy.size()!=77||items.size()!=136)
                throw new IllegalArgumentException("Unexpected policy coverage");
        }
        boolean admits(Claim c){
            if(c==null||!hex(c.key())||!hex(c.digest())||!present(c.owner())||!hex(c.policy())
                    ||c.rows()==null||c.rows().isEmpty()||c.rows().size()>2)return false;
            var rules=policy.getAsJsonObject(c.policy());
            // Physical vault deposits use a distinct deterministic policy domain,
            // never pretend to be a species victory. Host.pending must still
            // attest the exact durable paid debit/vault claim.
            boolean deposit=rules==null&&c.rows().size()==1&&c.rows().getFirst()!=null&&c.rows().getFirst().id()!=null&&items.has(c.rows().getFirst().id())
                &&c.policy().equals(depositPolicy(c.rows().getFirst().id()));
            if(rules==null&&!deposit)return false;
            var keys=rules==null?null:rules.getAsJsonArray("identities");
            String previous="";
            for(var r:c.rows()){
                if(r==null||r.units()!=1||r.id()==null||!ITEM.matcher(r.id()).matches()
                        ||r.id().compareTo(previous)<=0||!items.has(r.id()))return false;
                boolean conforms=deposit;
                if(keys!=null)for(var k:keys)if(k.getAsString().equals(r.id()))conforms=true;
                if(!conforms)return false;
                previous=r.id();
            }
            return c.digest().equals(digest(c.key(),c.owner(),c.policy(),c.rows()));
        }
        String unitFingerprint(String item){
            var descriptor=items.getAsJsonObject(item);
            if(descriptor==null)throw new IllegalArgumentException("Not a canonical item");
            return hash(descriptor.toString().getBytes(StandardCharsets.UTF_8));
        }
        class_1799 decode(DynamicOps<JsonElement> lookup,String item){
            var descriptor=items.getAsJsonObject(item);
            if(descriptor==null)throw new IllegalArgumentException("Not a canonical item");
            return class_1799.field_24671.parse(lookup,descriptor).getOrThrow();
        }
    }
    private final Index index;
    private final Host host;
    private final Field connection;
    private NativeDropCapacityRead(Index index,Host host,Field connection){
        this.index=index;this.host=host;this.connection=connection;
    }
    static NativeDropCapacityRead closed(){return new NativeDropCapacityRead(null,null,null);}
    static NativeDropCapacityRead reviewed(boolean optIn,byte[] raw,Host host) throws ReflectiveOperationException{
        if(!optIn)return closed();
        Objects.requireNonNull(host);
        var f=class_8609.class.getDeclaredField("field_45013");
        if(f.getType()!=class_2535.class||!f.trySetAccessible())
            throw new IllegalArgumentException("Unexpected native public transport boundary");
        return new NativeDropCapacityRead(new Index(raw),host,f);
    }
    private static boolean hex(String s){return s!=null&&HEX.matcher(s).matches();}
    private static boolean present(UUID u){return u!=null&&(u.getMostSignificantBits()!=0||u.getLeastSignificantBits()!=0);}
    private static String hash(byte[] b){
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
        catch(NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
    static String depositPolicy(String item){
        if(item==null||!ITEM.matcher(item).matches())throw new IllegalArgumentException("invalid deposited identity");
        return hash(("origins/owner-vault-deposit-policy/v1\0"+POLICY_INDEX+"\0"+item).getBytes(StandardCharsets.US_ASCII));
    }
    static String digest(String key,UUID owner,String policy,List<Row> rows){
        // All strings have passed ASCII hex/identifier allowlists in admits().
        // The fixture checks against the actual Python canonical outbox digest.
        var out=new StringBuilder("[\"origins/drop-outbox/v1\",\"").append(key)
            .append("\",\"").append(owner.toString().replace("-","")).append("\",\"").append(policy).append("\",[");
        for(int i=0;i<rows.size();i++){
            if(i!=0)out.append(',');
            var r=rows.get(i);
            out.append("[\"").append(r.id()).append("\",").append(r.units()).append(']');
        }
        return hash(out.append("]]").toString().getBytes(StandardCharsets.US_ASCII));
    }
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
        var result=host.seat(w,p,BASE_RUNTIME,POLICY_INDEX);
        return result!=null&&p.method_5667().equals(result.owner())&&present(result.session())
            &&present(result.world())&&result.tick()>=0&&result.tick()==w.method_8510()
            &&result.revision()>=0?result:null;
    }
    static Optional<List<Placement>> plan(List<class_1799> before,List<Row> rows,List<class_1799> arrivals) {
        if(before==null||before.size()!=36||rows==null||rows.isEmpty()||rows.size()>2
            ||arrivals==null||arrivals.size()!=rows.size())return Optional.empty();
        var view=new class_1799[36];
        var counts=new int[36];
        for(int j=0;j<36;j++){
            var stack=before.get(j);
            if(stack==null)return Optional.empty();
            if(!stack.method_7960()){
                int max=stack.method_7914(),num=stack.method_7947();
                if(max<1||max>99||num<1||num>max)return Optional.empty();
                counts[j]=num;view[j]=stack;
            }
        }
        var result=new ArrayList<Placement>(2);
        for(int r=0;r<arrivals.size();r++){
            var item=arrivals.get(r);
            var row=rows.get(r);
            if(item==null||row==null||row.units()!=1||item.method_7960()||item.method_7947()!=1
                    ||item.method_7914()!=64||(r>0&&(rows.getFirst().id().equals(row.id())
                    ||class_1799.method_31577(arrivals.getFirst(),item))))return Optional.empty();
            int chosen=-1;
            for(int j=0;j<36;j++)if(view[j]!=null&&counts[j]<64&&class_1799.method_31577(view[j],item)){
                chosen=j;break;
            }
            if(chosen==-1)for(int j=0;j<36;j++)if(view[j]==null){chosen=j;break;}
            if(chosen==-1)return Optional.empty();
            view[chosen]=item;
            int previous=counts[chosen];counts[chosen]++;
            result.add(new Placement(row.id(),chosen,previous,counts[chosen]));
        }
        return Optional.of(List.copyOf(result));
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
            if(!index.admits(claim)||!claim.owner().equals(first.owner())||!key.equals(claim.key()))return null;
            var before=snapshot(p);
            var ops=class_6903.method_46632(JsonOps.INSTANCE,w.method_30349());
            var rows=claim.rows().stream().map(row->index.decode(ops,row.id())).toList();
            var path=plan(before,claim.rows(),rows);
            if(path.isEmpty()||!claim.equals(host.pending(first,key))||!first.equals(seat(w,p))
                    ||!same(before,snapshot(p)))return null;
            return new Capacity(first,key,claim.digest(),path.get());
        } catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
    }
}
