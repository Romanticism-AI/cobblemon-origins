package origins.nativeproof.capstonecontacts;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.class_1268;
import net.minecraft.class_1269;
import net.minecraft.class_1657;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3965;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/**
 * Unapproved geometry proposal, unregistered server-thread candidate. Every click PASSes.
 * There is deliberately no initializer, registrar, receipt sink or grant.
 */
final class CapstoneContactAction implements UseBlockCallback {
    static final String PROPOSAL="668e6a283c13ee13cfb2b09ed55e73bee2dfb2080f7c4737d7af1cfe4958a1a5";
    interface VictoryAuthority {
        // Must be backed by the exact native victory, native actor admission,
        // and server-owned same-faction roster (not a scoreboard/client claim).
        // start is the durable world clock from that verified
        // victory, never an epoch conversion or the process-local server tick.
        CapstoneContactWitness.Victory current(class_3218 world,class_3222 player);
    }
    private final class_3218 world;
    private final Field channel;
    private final VictoryAuthority authority;
    private final CapstoneContactWitness.Victory expected;
    private final CapstoneContactWitness observation;

    private CapstoneContactAction(class_3218 world,VictoryAuthority authority,CapstoneContactWitness.Victory v,Field channel){
        this.world=world;this.authority=authority;expected=v;this.channel=channel;
        observation=new CapstoneContactWitness(v);
    }
    static CapstoneContactAction reviewedCandidateOnly(boolean enabled,class_3218 world,VictoryAuthority authority,
            CapstoneContactWitness.Victory expected,Path proposal) throws IOException,ReflectiveOperationException,NoSuchAlgorithmException {
        if(!enabled)return null;
        Objects.requireNonNull(world);Objects.requireNonNull(authority);Objects.requireNonNull(expected);
        exact(proposal,65536,PROPOSAL);
        var channel=class_8609.class.getDeclaredField("field_45013");
        if(!channel.trySetAccessible())throw new IllegalAccessException("native authenticated listener inaccessible");
        return new CapstoneContactAction(world,authority,expected,channel);
    }
    private static void exact(Path p,int max,String digest) throws IOException,NoSuchAlgorithmException{
        if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||Files.size(p)>max)
            throw new IOException("exact proposed capstone geometry required");
        var raw=Files.readAllBytes(p);
        if(raw.length>max || !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(digest))
            throw new IOException("unreviewed capstone contact proposal");
    }
    private String at(CapstoneContactWitness.Cell p) {
        var chunk=world.method_14178().method_21730(p.x()>>4,p.z()>>4);
        if(chunk==null)return null; // Never request load, generation or tickets.
        var state=chunk.method_8320(new class_2338(p.x(),p.y(),p.z()));
        return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    private static CapstoneContactWitness.Cell cell(class_3965 hit) {
        if(hit==null||!"BLOCK".equals(hit.method_17783().name()))return null;
        var p=hit.method_17777();
        return new CapstoneContactWitness.Cell(p.method_10263(),p.method_10264(),p.method_10260());
    }
    private static CapstoneContactWitness.Cell y(CapstoneContactWitness.Cell p,int d){return new CapstoneContactWitness.Cell(p.x(),p.y()+d,p.z());}
    private boolean exactGeometry() {
        if(!expected.site().contactMaterial.equals(at(expected.site().contact))
                ||!expected.site().baseMaterial.equals(at(expected.site().base))
                ||!"minecraft:air".equals(at(y(expected.site().contact,1))))return false;
        for(int i=0;i<expected.site().pads.size();i++){
            var p=expected.site().pads.get(i);
            if(!expected.site().floors.get(i).equals(at(y(p,-1)))||!"minecraft:air".equals(at(p))
                    ||!"minecraft:air".equals(at(y(p,1))))return false;
        }
        return true;
    }
    private boolean loadedRayEnvelope(CapstoneContactWitness.Cell p){
        // Ray budget is 4.25 blocks. Check every chunk in an enclosing
        // box before native raycast can read any state.
        for(int cx=(p.x()-5)>>4;cx<=(p.x()+5)>>4;cx++)
            for(int cz=(p.z()-5)>>4;cz<=(p.z()+5)>>4;cz++)
                if(world.method_14178().method_21730(cx,cz)==null)return false;
        return true;
    }
    private boolean auth(class_3222 p) throws IllegalAccessException {
        var server=world.method_8503();
        if(!server.method_18854()||!server.method_3860()||!server.method_3828()
                ||server.method_30002()!=world||!class_1937.field_25179.equals(world.method_27983())
                ||p.method_37908()!=world||server.method_3760().method_14602(p.method_5667())!=p
                ||!p.method_5805()||!p.method_24828()||p.method_7325()||p.method_7337()
                ||p.field_13974.method_14257().method_8379()!=2||p.field_13987==null
                ||p.field_13987.method_32311()!=p)return false;
        var conn=(class_2535)channel.get(p.field_13987);
        return conn!=null&&conn.method_10758()&&!conn.method_10756();
    }
    private int score(class_9015 holder,String key) {
        var board=world.method_8503().method_3845();
        var criterion=board.method_1170(key);
        if(criterion==null)return Integer.MIN_VALUE;
        var v=board.method_55430(holder,criterion);
        return v==null?Integer.MIN_VALUE:v.method_55397();
    }
    private int flag(String h,String k){return score(class_9015.method_55422(h),k);}
    private boolean seat(class_3222 p,int i) {
        int role=i+1;
        return score(p,"owz_realm")==expected.site().realm&&score(p,"owpa_home")==expected.site().realm&&score(p,"owpa_slot1")==1
            &&score(p,"owz_entry_safe")==0&&score(p,"owzp_lv")==10&&score(p,"ocs_level")==10
            &&score(p,"owzp_class")>=1&&score(p,"owzp_class")<=6
            &&score(p,"ocs_nonce")==expected.ticket()&&score(p,"ocs_seen")==expected.ticket()
            &&score(p,"ocs_group")==expected.group()&&score(p,"ocs_bg")==expected.group()
            &&score(p,"ocs_role")==role&&score(p,"ocs_br")==role
            &&score(p,"ocs_size")==2&&score(p,"ocs_bz")==2
            &&score(p,"ocs_site")==expected.site().code&&score(p,"ocs_bs")==expected.site().code&&score(p,"ocs_stage")==4
            &&score(p,"ocs_deaths")>=0&&score(p,"ocs_dm")==score(p,"ocs_deaths")
            &&score(p,"ocs_exp")>flag("#now","ocs_clock")&&flag("#now","ocs_clock")>=0
            &&flag("#armed","owca_gate")==1&&flag("#armed","owpa_gate")==1
            &&flag("#armed","ocs_ctl")==1&&flag("#geometry","ocs_ctl")==1
            &&flag("#room_"+expected.site().name,"ocs_ctl")==1&&flag("#r"+expected.ticket(),"ocs_live")==1;
    }
    private boolean onPad(class_3222 p,CapstoneContactWitness.Cell feet){
        return Math.abs(p.method_23317()-(feet.x()+.5))<=.30
            &&Math.abs(p.method_23318()-feet.y())<=.075&&Math.abs(p.method_23321()-(feet.z()+.5))<=.30;
    }
    @Override public class_1269 interact(class_1657 actor,class_1937 level,class_1268 hand,class_3965 hit) {
        try {
            if(level!=world||!(actor instanceof class_3222 p)||hand!=class_1268.field_5808
                    ||!expected.site().contact.equals(cell(hit))) return class_1269.field_5811;
            UUID id=p.method_5667();
            int i=expected.role(id);
            if(i<0||!auth(p)||!p.method_5998(hand).method_7960()||!seat(p,i))
                return class_1269.field_5811;
            var pos=expected.site().pads.get(i);
            long tick=world.method_8510(); // Saved world clock rather than JVM restart epoch.
            if(!expected.current(tick)||!onPad(p,pos)||!exactGeometry()||!loadedRayEnvelope(pos)
                    ||!expected.equals(authority.current(world,p)))return class_1269.field_5811;
            // A block-use packet alone is not evidence: obtain the first
            // block again from the server's own eyes and look vector.
            if (!(p.method_5745(4.25,1.0f,false) instanceof class_3965 ray)
                    ||!expected.site().contact.equals(cell(ray))||hit.method_17780()!=ray.method_17780())
                return class_1269.field_5811;
            var held=authority.current(world,p);
            if(tick==world.method_8510() && auth(p) && expected.equals(held) && seat(p,i)
                    && onPad(p,pos) && exactGeometry() && p.method_5998(hand).method_7960()) {
                // No in-world change, persistence, seal, entitlement, chat,
                // authority write, or native grant from this observation.
                observation.observe(new CapstoneContactWitness.Seen(held,id,tick,pos,cell(hit),cell(ray),
                    true,true,true,true,true,true,true));
            }
        } catch(IllegalAccessException | RuntimeException | LinkageError unavailable) { /* Deny incomplete evidence. */ }
        return class_1269.field_5811;
    }
    List<CapstoneContactWitness.Sample> observations(){
        if(!world.method_8503().method_18854()||!expected.current(world.method_8510()))return List.of();
        try {
            var result=new ArrayList<CapstoneContactWitness.Sample>();
            for(var note:observation.observations()){
                var p=world.method_8503().method_3760().method_14602(note.owner());
                if(p!=null&&auth(p)&&seat(p,note.role()-1)&&expected.equals(authority.current(world,p)))result.add(note);
            }
            return List.copyOf(result);
        } catch(IllegalAccessException | RuntimeException | LinkageError unavailable) { return List.of(); }
    }
    void retire(){if(world.method_8503().method_18854())observation.retire();}
}
