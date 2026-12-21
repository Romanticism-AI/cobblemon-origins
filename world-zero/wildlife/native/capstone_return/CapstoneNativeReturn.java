package origins.nativeproof.capstonereturn;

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

/** Unregistered private observer for historical dry exits. Never writes native state. */
final class CapstoneNativeReturn {
    interface SealAuthority {
        /** Exact current verified guardian/ritual/owner binding. No native provider is configured. */
        CapstoneReturnWitness.Seal current(class_3218 world,class_3222 owner);
    }
    private static final Map<CapstoneReturnWitness.Route,List<String>> PINS=Map.of(
        CapstoneReturnWitness.Route.WHITEOUT,List.of(
            "53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c",
            "7563e36ddc34edc8cab97eead7137edb4c7175124d1eb4b5ecf0a2b963502051",
            "fc72133cab076ed6d3132593a8276a4d97bc66d094438e7c766e79a9daa6870c"),
        CapstoneReturnWitness.Route.THUNDERHEAD,List.of(
            "c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a",
            "ca076a661c89788f526bb9a7265171bf37518f5f44a963d943af635913182f24"),
        CapstoneReturnWitness.Route.ASHENCROWN,List.of(
            "14f347f164f0d43a47c2ed7117b3f36e49993674a654767351e42d2c39dbd6ca",
            "f5fc6643384b52db4c73a3fdca46068ef43262f1faf9d970df6f892678af8718"));
    private final class_3218 exact;
    private final SealAuthority authority;
    private final CapstoneReturnWitness.Seal expected;
    private final CapstoneReturnWitness witness;
    private final Field nativeChannel;
    private boolean retired;
    private CapstoneNativeReturn(class_3218 level,SealAuthority a,CapstoneReturnWitness.Seal s,Field channel){
        exact=level;authority=a;expected=s;nativeChannel=channel;witness=new CapstoneReturnWitness(s);
    }
    static CapstoneNativeReturn reviewedCandidateOnly(boolean enabled,class_3218 world,SealAuthority authority,
            CapstoneReturnWitness.Seal expected,List<Path> geometry) throws IOException,ReflectiveOperationException,NoSuchAlgorithmException {
        if(!enabled)return null;
        Objects.requireNonNull(world);Objects.requireNonNull(authority);Objects.requireNonNull(expected);
        var pins=PINS.get(expected.route());
        if(pins.size()!=geometry.size())throw new IOException("Exact canonical egress proof and source Jobs required");
        for(int i=0;i<pins.size();i++){
            var p=geometry.get(i);
            if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||Files.size(p)>524288)
                throw new IOException("Missing exact egress source");
            byte[] data=Files.readAllBytes(p);
            if(data.length>524288||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data)).equals(pins.get(i)))
                throw new IOException("Wrong historic capstone geometry evidence");
        }
        var f=class_8609.class.getDeclaredField("field_45013");
        if(!f.trySetAccessible())throw new IllegalAccessException("exact native listener unavailable");
        return new CapstoneNativeReturn(world,authority,expected,f);
    }
    private boolean serverContext(){
        var s=exact.method_8503();
        return s.method_18854()&&s.method_3860()&&s.method_3828()&&s.method_30002()==exact
            &&class_1937.field_25179.equals(exact.method_27983());
    }
    private class_2535 channel(class_3222 p) throws IllegalAccessException{
        if(p==null||p.method_37908()!=exact||!p.method_5805()||p.method_7325()||p.method_7337()
                ||p.field_13974.method_14257().method_8379()!=2||p.field_13987==null
                ||p.field_13987.method_32311()!=p)return null;
        var conn=(class_2535)nativeChannel.get(p.field_13987);
        return conn!=null&&conn.method_10758()&&!conn.method_10756()?conn:null;
    }
    private String at(int x,int y,int z){
        var chunk=exact.method_14178().method_21730(x>>4,z>>4);
        if(chunk==null)return null;
        var s=chunk.method_8320(new class_2338(x,y,z));
        if(!s.method_26227().method_15771())return null;
        return class_7923.field_41175.method_10221(s.method_26204()).toString();
    }
    private CapstoneReturnWitness.Pad witnessed(CapstoneReturnWitness.Position pos){
        for(var p:expected.route().pads)if(pos.on(p)
                &&("minecraft:"+p.floor()).equals(at(p.x(),p.y()-1,p.z()))
                &&"minecraft:air".equals(at(p.x(),p.y(),p.z()))
                &&"minecraft:air".equals(at(p.x(),p.y()+1,p.z())))return p;
        return null;
    }
    private int score(class_9015 h,String name){
        var board=exact.method_8503().method_3845();
        var obj=board.method_1170(name);
        if(obj==null)return Integer.MIN_VALUE;
        var v=board.method_55430(h,obj);
        return v==null?Integer.MIN_VALUE:v.method_55397();
    }
    private int flag(String h,String n){return score(class_9015.method_55422(h),n);}
    private boolean exactSeat(class_3222 p,int role){
        var r=expected.route();
        return score(p,"owz_realm")==r.realm&&score(p,"owpa_home")==r.realm&&score(p,"owpa_slot1")==1
            &&score(p,"owz_entry_safe")==0&&score(p,"owzp_lv")==10&&score(p,"ocs_level")==10
            &&score(p,"owzp_class")>=1&&score(p,"owzp_class")<=6
            &&score(p,"ocs_nonce")==expected.ticket()&&score(p,"ocs_seen")==expected.ticket()
            &&score(p,"ocs_group")==expected.group()&&score(p,"ocs_bg")==expected.group()
            &&score(p,"ocs_role")==role&&score(p,"ocs_br")==role&&score(p,"ocs_size")==2&&score(p,"ocs_bz")==2
            &&score(p,"ocs_site")==r.code&&score(p,"ocs_bs")==r.code&&score(p,"ocs_stage")==4
            &&score(p,"ocs_deaths")>=0&&score(p,"ocs_dm")==score(p,"ocs_deaths")
            &&flag("#now","ocs_clock")>=0&&score(p,"ocs_exp")>flag("#now","ocs_clock")
            &&flag("#armed","owca_gate")==1&&flag("#armed","owpa_gate")==1&&flag("#armed","ocs_ctl")==1
            &&flag("#geometry","ocs_ctl")==1&&flag("#room_"+r.site,"ocs_ctl")==1
            &&flag("#r"+expected.ticket(),"ocs_live")==1;
    }
    /** A future private host must invoke once per exact native world tick; not registered here. */
    void endWorldTick(class_3218 event){
        if(retired||event!=exact||!serverContext())return;
        long t=exact.method_8510();
        if(!expected.current(t)){
            for(UUID owner:expected.owners())witness.absent(owner);
            return;
        }
        var users=exact.method_8503().method_3760();
        for(int i=0;i<expected.owners().size();i++){
            var id=expected.owners().get(i);
            try {
                var p=users.method_14602(id);
                var conn=channel(p);
                if(conn==null||!id.equals(p.method_5667())||!exactSeat(p,i+1)||!expected.equals(authority.current(exact,p))){
                    witness.absent(id);continue;
                }
                var position=new CapstoneReturnWitness.Position(p.method_23317(),p.method_23318(),p.method_23321());
                boolean ground=p.method_24828();
                var pad=ground?witnessed(position):null;
                var current=authority.current(exact,p);
                if(t!=exact.method_8510()||p!=users.method_14602(id)||conn!=channel(p)
                        ||!expected.equals(current)||!exactSeat(p,i+1)){
                    witness.absent(id);continue;
                }
                witness.observe(new CapstoneReturnWitness.Tick(current,id,t,p,conn,position,true,ground,pad));
            } catch(IllegalAccessException|RuntimeException|LinkageError unavailable){witness.absent(id);}
        }
    }
    List<CapstoneReturnWitness.Sample> observations(){
        return !retired&&serverContext()&&expected.current(exact.method_8510())?witness.observations():List.of();
    }
    void retire(){if(exact.method_8503().method_18854()){retired=true;witness.retire();}}
}
