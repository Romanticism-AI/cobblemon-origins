package origins.encounters.nativepair;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/** Unregistered candidate canonical pair issuer; only an explicit reviewed
 * native ticket authority could invoke it. No game was started for this code.
 * Same-server-thread compensation is not durable player-save atomicity.
 */
final class CanonicalPairNative {
    static final String GEOMETRY="fe06bf1e5f539f29045e4fd8037116c9a1274e3c46ea45b6d23406f622000c75";
    private static final String ADMIT="function origins_starter:authority/admit";
    record Pad(int x,int y,int z,String support) {}
    enum Site {
        MORAINE("moraine",1,1,3,new Pad(-1791,84,-1104,"andesite"),new Pad(-1792,84,-1104,"tuff")),
        CINDERLINE("cinderline",3,3,3,new Pad(-1784,96,1249,"tuff"),new Pad(-1785,96,1249,"tuff")),
        ICEGLASS("iceglass",4,1,6,new Pad(-1450,123,-1914,"andesite"),new Pad(-1450,123,-1915,"calcite")),
        FULGAR("fulgar",5,2,6,new Pad(2374,113,227,"tuff_bricks"),new Pad(2373,113,227,"tuff_bricks")),
        BLACKGLASS("blackglass",6,3,6,new Pad(-1204,102,2075,"smooth_basalt"),new Pad(-1205,102,2075,"smooth_basalt")),
        WHITEOUT("whiteout",7,1,10,new Pad(-662,156,-2324,"andesite"),new Pad(-663,156,-2324,"andesite")),
        THUNDERHEAD("thunderhead",8,2,10,new Pad(1952,137,-918,"polished_andesite"),new Pad(1951,137,-918,"polished_andesite")),
        ASHENCROWN("ashencrown",9,3,10,new Pad(107,161,2144,"tuff"),new Pad(106,161,2144,"basalt"));
        final String name;final int code,realm,minimum;final List<Pad> pads;
        Site(String name,int code,int realm,int minimum,Pad first,Pad second){
            this.name=name;this.code=code;this.realm=realm;this.minimum=minimum;pads=List.of(first,second);
        }
    }
    record Owner(UUID id,int level) {}
    record Ticket(String run,UUID deployment,Site site,List<Owner> owners,int nonce,int issuedTick,int expiresTick){
        Ticket {
            owners=List.copyOf(owners);
            if(run==null||!run.matches("[a-f0-9]{32}")||!valid(deployment)||site==null||owners.size()!=2
                ||owners.stream().anyMatch(o->o==null||!valid(o.id)||o.level<site.minimum||o.level>10)
                ||owners.getFirst().id.equals(owners.getLast().id)||nonce<1||issuedTick<0
                ||expiresTick<=issuedTick||expiresTick-issuedTick>12000)
                throw new IllegalArgumentException("exact candidate paired plan");
        }
        static boolean valid(UUID p){return p!=null&&(p.getLeastSignificantBits()!=0||p.getMostSignificantBits()!=0);}
    }
    /** Independently authenticated signed canonical admission plan; no provider installed. */
    interface Authority { boolean current(Ticket exact); }
    enum Result { REFUSED, BOUND, ROLLED_BACK, HOLD }
    interface Port {
        boolean preflight();
        boolean bind(int role);
        boolean verify();
        boolean rollback();
        boolean clean();
    }
    /** One attempted mutation: any partial issue invalidates both seats. */
    static final class Transaction {
        private boolean spent;
        Result execute(Port p){
            if(spent||p==null)return Result.REFUSED;
            try{if(!p.preflight())return Result.REFUSED;}catch(RuntimeException|LinkageError bad){return Result.REFUSED;}
            spent=true;
            try{if(p.bind(1)&&p.bind(2)&&p.verify())return Result.BOUND;}
            catch(RuntimeException|LinkageError refused){/* compensate below */}
            try{return p.rollback()&&p.clean()?Result.ROLLED_BACK:Result.HOLD;}
            catch(RuntimeException|LinkageError refused){return Result.HOLD;}
        }
    }
    private static final int MISSING=Integer.MIN_VALUE;
    private static final List<String> FIELDS=List.of("nonce","group","size","site","role","level","exp",
        "stage","bg","bz","bs","br","bw","min","dm");
    private final class_3218 world;
    private final Authority authority;
    private final Ticket ticket;
    private final Field channel;
    private final Transaction transaction=new Transaction();
    private final class_3222[] owners=new class_3222[2];
    private final Object[] connections=new Object[2];
    private CanonicalPairNative(class_3218 world,Authority authority,Ticket ticket,Field channel){
        this.world=world;this.authority=authority;this.ticket=ticket;this.channel=channel;
    }
    static CanonicalPairNative reviewedCandidateOnly(boolean enabled,class_3218 world,Authority authority,Ticket ticket,Path geometry)
            throws IOException,ReflectiveOperationException,NoSuchAlgorithmException {
        if(!enabled)return null;
        Objects.requireNonNull(world);Objects.requireNonNull(authority);Objects.requireNonNull(ticket);
        if(!Files.isRegularFile(geometry,LinkOption.NOFOLLOW_LINKS)||Files.size(geometry)>65536)
            throw new IOException("exact paired entrance source required");
        var raw=Files.readAllBytes(geometry);
        if(raw.length>65536||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(GEOMETRY))
            throw new IOException("wrong exact paired entrance source");
        var channel=class_8609.class.getDeclaredField("field_45013");
        if(!channel.trySetAccessible())throw new IllegalAccessException("native listener unavailable");
        return new CanonicalPairNative(world,authority,ticket,channel);
    }
    private boolean context(){
        var s=world.method_8503();
        return s.method_18854()&&s.method_3860()&&s.method_3828()&&s.method_30002()==world
            &&class_1937.field_25179.equals(world.method_27983())&&authority.current(ticket);
    }
    private int score(class_9015 holder,String key){
        var board=world.method_8503().method_3845();var objective=board.method_1170(key);
        if(objective==null)return MISSING;
        var v=board.method_55430(holder,objective);return v==null?MISSING:v.method_55397();
    }
    private int flag(String h,String key){return score(class_9015.method_55422(h),key);}
    private void set(class_9015 holder,String key,int value){
        var board=world.method_8503().method_3845();var obj=board.method_1170(key);
        if(obj==null)throw new IllegalStateException("missing canonical objective");
        board.method_55425(holder,obj,false).method_55410(value);
    }
    private void reset(class_9015 holder,String key){
        var board=world.method_8503().method_3845();var obj=board.method_1170(key);
        if(obj!=null)board.method_1155(holder,obj);
    }
    private String liveKey(){return "#r"+ticket.nonce;}
    private String at(int x,int y,int z){
        var chunk=world.method_14178().method_21730(x>>4,z>>4);
        if(chunk==null)return null;
        var st=chunk.method_8320(new class_2338(x,y,z));
        if(!st.method_26227().method_15771())return null;
        return class_7923.field_41175.method_10221(st.method_26204()).toString();
    }
    private boolean pad(class_3222 p,Pad floor){
        return p.method_24828()&&Math.abs(p.method_23317()-floor.x-.5)<=.34
            &&Math.abs(p.method_23318()-floor.y)<=.075&&Math.abs(p.method_23321()-floor.z-.5)<=.34
            &&("minecraft:"+floor.support).equals(at(floor.x,floor.y-1,floor.z))
            &&"minecraft:air".equals(at(floor.x,floor.y,floor.z))&&"minecraft:air".equals(at(floor.x,floor.y+1,floor.z));
    }
    private Object connection(class_3222 p){
        try{
            if(p==null||p.method_37908()!=world||!p.method_5805()||p.method_7325()||p.method_7337()
                ||p.field_13974.method_14257().method_8379()!=2||p.field_13987==null||p.field_13987.method_32311()!=p)return null;
            var conn=(class_2535)channel.get(p.field_13987);
            return conn!=null&&conn.method_10758()&&!conn.method_10756()?conn:null;
        }catch(IllegalAccessException|RuntimeException|LinkageError refused){return null;}
    }
    private boolean common(){
        long t=world.method_8510();
        return context()&&t>=ticket.issuedTick&&t<ticket.expiresTick&&t==flag("#now","ocs_clock")
            &&flag("#armed","owca_gate")==1&&flag("#armed","owpa_gate")==1&&flag("#armed","ocs_ctl")==1
            &&flag("#geometry","ocs_ctl")==1&&flag("#room_"+ticket.site.name,"ocs_ctl")==1;
    }
    private boolean owner(int i){
        var p=owners[i];var expected=ticket.owners.get(i);
        return p!=null&&expected.id.equals(p.method_5667())
            &&world.method_8503().method_3760().method_14602(expected.id)==p
            &&connections[i]!=null&&connection(p)==connections[i]&&pad(p,ticket.site.pads.get(i))
            &&score(p,"owz_realm")==ticket.site.realm&&score(p,"owpa_home")==ticket.site.realm
            &&score(p,"owpa_slot1")==1&&score(p,"owz_entry_safe")==0&&score(p,"owca_death")==0
            &&score(p,"owzp_lv")==expected.level&&score(p,"owzp_class")>=1&&score(p,"owzp_class")<=6;
    }
    private boolean absent(int i){
        var p=owners[i];
        return FIELDS.stream().allMatch(k->score(p,"ocs_"+k)==MISSING)
            &&score(p,"ocs_seen")<ticket.nonce&&score(p,"ocs_exit")!=ticket.nonce;
    }
    private boolean preflight(){
        if(!common()||flag(liveKey(),"ocs_live")!=MISSING)return false;
        var board=world.method_8503().method_3845();
        for(String k:FIELDS)if(board.method_1170("ocs_"+k)==null)return false;
        for(String k:List.of("ocs_seen","ocs_exit","ocs_deaths","ocs_live","ocs_ret"))
            if(board.method_1170(k)==null)return false;
        for(int i=0;i<2;i++){
            owners[i]=world.method_8503().method_3760().method_14602(ticket.owners.get(i).id);
            connections[i]=connection(owners[i]);
            if(!owner(i)||!absent(i))return false;
        }
        return owners[0]!=owners[1]&&connections[0]!=connections[1];
    }
    private boolean verified(int i){
        var p=owners[i];
        return owner(i)&&score(p,"ocs_nonce")==ticket.nonce&&score(p,"ocs_seen")==ticket.nonce
            &&score(p,"ocs_group")==ticket.nonce&&score(p,"ocs_bg")==ticket.nonce&&score(p,"ocs_size")==2&&score(p,"ocs_bz")==2
            &&score(p,"ocs_role")==i+1&&score(p,"ocs_br")==i+1&&score(p,"ocs_site")==ticket.site.code&&score(p,"ocs_bs")==ticket.site.code
            &&score(p,"ocs_bw")==ticket.site.realm&&score(p,"ocs_min")==ticket.site.minimum
            &&score(p,"ocs_level")==ticket.owners.get(i).level&&score(p,"ocs_exp")==ticket.expiresTick
            &&score(p,"ocs_stage")==0&&score(p,"ocs_deaths")>=0&&score(p,"ocs_dm")==score(p,"ocs_deaths")
            &&flag(liveKey(),"ocs_live")==1;
    }
    private boolean bind(int role){
        int i=role-1;
        if(!common()||!owner(i)||!absent(i))return false;
        if(i==0?flag(liveKey(),"ocs_live")!=MISSING:!verified(0))return false;
        var p=owners[i];
        set(p,"ocs_nonce",ticket.nonce);set(p,"ocs_group",ticket.nonce);set(p,"ocs_size",2);
        set(p,"ocs_role",role);set(p,"ocs_site",ticket.site.code);set(p,"ocs_level",ticket.owners.get(i).level);
        set(p,"ocs_exp",ticket.expiresTick);
        // Invoke only the canonical fixed function, not caller text.
        var server=world.method_8503();
        var source=server.method_3739().method_9232(p).method_9227(world)
            .method_9208(p.method_19538()).method_9206(2).method_9217();
        var cmd=server.method_3734();
        cmd.method_9249(cmd.method_9235().parse(ADMIT,source),ADMIT);
        return verified(i);
    }
    private boolean rollback(){
        // Only original captured native holders; never clear a replacement
        // player's new ticket. Burn the original nonce even on partial failure.
        if(!world.method_8503().method_18854())return false;
        set(class_9015.method_55422(liveKey()),"ocs_live",0);
        reset(class_9015.method_55422(liveKey()+"_1"),"ocs_ret");
        reset(class_9015.method_55422(liveKey()+"_2"),"ocs_ret");
        boolean all=true;
        for(int i=0;i<2;i++){
            var p=owners[i];if(p==null){all=false;continue;}
            try{
                int now=score(p,"ocs_nonce");
                if(now!=MISSING&&now!=ticket.nonce){all=false;continue;}
                for(String k:FIELDS)reset(p,"ocs_"+k);
            }catch(RuntimeException|LinkageError refused){all=false;}
        }
        return all;
    }
    private boolean clean(){
        return flag(liveKey(),"ocs_live")==0&&Arrays.stream(owners).allMatch(p->p!=null&&
            FIELDS.stream().allMatch(k->score(p,"ocs_"+k)==MISSING));
    }
    Result issue(){
        return transaction.execute(new Port(){
            public boolean preflight(){return CanonicalPairNative.this.preflight();}
            public boolean bind(int role){return CanonicalPairNative.this.bind(role);}
            public boolean verify(){return common()&&verified(0)&&verified(1);}
            public boolean rollback(){return CanonicalPairNative.this.rollback();}
            public boolean clean(){return CanonicalPairNative.this.clean();}
        });
    }
}
