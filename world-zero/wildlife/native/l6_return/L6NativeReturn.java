package origins.nativeproof.l6return;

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

/** Closed, unregistered native observation at each exact L3/L6 dry return. */
final class L6NativeReturn {
    record CurrentVictory(L6ReturnEvidence.Victory victory,L6ReturnEvidence.NativeSession sameVictorySession) {}
    interface NativeVictoryAuthority {
        // Requires a private authoritative end-to-end native winner plus
        // exact live session references captured at that victory. The V1
        // receipt's UUIDs alone cannot recreate those references.
        CurrentVictory currentNativeVictory(class_3218 world,class_3222 player);
    }
    private static final Map<L6ReturnEvidence.Site,List<String>> PINS=Map.of(
        L6ReturnEvidence.Site.MORAINE,List.of(
            "4fbfebe8fa75cf8df6319f8632ade6673d6f60bc6e4956090d04b5c26876029a",
            "53ee2fb251c29a3e66b4646288777c667cecab1778e277ed32e1dda4101c205f",
            "bc4313e59afcca39f144a9523f58fb0af18e209fa2cfa1e362b5390105cc7858"),
        // The existing exact canonical Reedglass native debrief is solo;
        // these same reviewed sources support an independent closed observer.
        L6ReturnEvidence.Site.REEDGLASS,List.of(
            "f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf",
            "6abdbc57c1f85cb05fb67781926e1d405f042b91f54b2161c4a8d3d16357df34"),
        L6ReturnEvidence.Site.CINDERLINE,List.of(
            "466db0dc52ab3bdd6c97005944033a2e9f5d94990d62ea301abc12fb3130b792",
            "5482f1b6e34b3b245aa9a4005da1dd748ed697c891db950323504e3a55c58c49"),
        L6ReturnEvidence.Site.ICEGLASS,List.of(
            "0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687",
            "bbc2ad11fd68b11dd99b5233a27e52d2f6cc13072c7e5b163acc426f5392f193"),
        L6ReturnEvidence.Site.FULGAR,List.of(
            "4e993e54ff8fe0072200daec1a1d264b01e23a77c98128b9a87f5ea5ddc914e8",
            "d85c95e09a53891ed865f377b99f46b4fb8b54002b15417f4f0fbe9afbaae3d5"),
        L6ReturnEvidence.Site.BLACKGLASS,List.of(
            "7b070bfac69f031ba27451c3e00e6a31722465d952e7607261e43c4e3b866319",
            "f4d457d061970182bdc846b06f7aeb2e22eb7c6814b00c01e4e24ab7b4c2b620"));
    private final class_3218 exact;
    private final NativeVictoryAuthority authority;
    private final L6ReturnEvidence.Victory expected;
    private final L6ReturnEvidence witness;
    private final Field connection;
    private boolean retired;
    private L6NativeReturn(class_3218 world,NativeVictoryAuthority a,L6ReturnEvidence.Victory v,Field connection){
        exact=world;authority=a;expected=v;witness=new L6ReturnEvidence(v);this.connection=connection;
    }
    static L6NativeReturn reviewedCandidateOnly(boolean enabled,class_3218 world,NativeVictoryAuthority a,
            L6ReturnEvidence.Victory victory,Path proof,Path... jobs) throws IOException,ReflectiveOperationException,NoSuchAlgorithmException{
        if(!enabled)return null;
        Objects.requireNonNull(world);Objects.requireNonNull(a);Objects.requireNonNull(victory);
        verifyGeometryInputs(victory.site(),proof,jobs);
        var field=class_8609.class.getDeclaredField("field_45013");
        if(!field.trySetAccessible())throw new IllegalAccessException("Same native player connection required");
        return new L6NativeReturn(world,a,victory,field);
    }
    static void verifyGeometryInputs(L6ReturnEvidence.Site site,Path proof,Path... jobs)
            throws IOException,NoSuchAlgorithmException {
        var pins=PINS.get(site);
        if(jobs==null||jobs.length!=pins.size()-1||proof==null||Arrays.stream(jobs).anyMatch(Objects::isNull))
            throw new IOException("Complete original dungeon sparse proof/jobs required");
        pin(proof,pins.getFirst());
        for(int i=0;i<jobs.length;i++)pin(jobs[i],pins.get(i+1));
    }
    private static void pin(Path file,String expected) throws IOException,NoSuchAlgorithmException{
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||Files.size(file)>524288)
            throw new IOException("Original dungeon sparse proof/job required");
        var raw=Files.readAllBytes(file);
        if(raw.length>524288||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(expected))
            throw new IOException("Unreviewed dungeon proof/job");
    }
    private boolean context(){
        var s=exact.method_8503();
        return s.method_18854()&&s.method_3860()&&s.method_3828()&&s.method_30002()==exact
            &&class_1937.field_25179.equals(exact.method_27983());
    }
    private String at(int x,int y,int z){
        var chunk=exact.method_14178().method_21730(x>>4,z>>4);
        if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(x,y,z));
        if(!state.method_26227().method_15771())return null;
        return class_7923.field_41175.method_10221(state.method_26204()).toString();
    }
    private boolean exactPad(L6ReturnEvidence.Point p){
        return ("minecraft:"+p.support()).equals(at(p.x(),p.y()-1,p.z()))
            &&"minecraft:air".equals(at(p.x(),p.y(),p.z()))&&"minecraft:air".equals(at(p.x(),p.y()+1,p.z()));
    }
    private L6ReturnEvidence.Point returned(class_3222 p){
        var pad=expected.site().exit;
        return p.method_24828()&&Math.abs(p.method_23317()-pad.x()-.5)<=.34
            &&Math.abs(p.method_23318()-pad.y())<=.075&&Math.abs(p.method_23321()-pad.z()-.5)<=.34
            &&exactPad(pad)&&exactPad(expected.site().witness)?pad:null;
    }
    private int score(class_9015 holder,String name){
        var board=exact.method_8503().method_3845();
        var objective=board.method_1170(name);
        if(objective==null)return Integer.MIN_VALUE;
        var value=board.method_55430(holder,objective);
        return value==null?Integer.MIN_VALUE:value.method_55397();
    }
    private int fake(String who,String name){return score(class_9015.method_55422(who),name);}
    private boolean seat(class_3222 p,int role) {
        var s=expected.site();
        int level=score(p,"owzp_lv"),cl=score(p,"owzp_class"),boundLevel=score(p,"ocs_level");
        return score(p,"owz_realm")==s.realm&&score(p,"owpa_home")==s.realm&&score(p,"owpa_slot1")==1
            &&score(p,"owz_entry_safe")==0&&score(p,"owca_death")==0&&level>=s.minimumLevel&&level<=10&&boundLevel>=s.minimumLevel&&boundLevel<=level
            &&cl>=1&&cl<=6&&score(p,"ocs_nonce")==expected.ticket()&&score(p,"ocs_seen")==expected.ticket()
            &&score(p,"ocs_group")==expected.group()&&score(p,"ocs_bg")==expected.group()
            &&score(p,"ocs_site")==s.id&&score(p,"ocs_bs")==s.id&&score(p,"ocs_stage")==4
            &&score(p,"ocs_role")==role&&score(p,"ocs_br")==role&&score(p,"ocs_size")==expected.roleOwners().size()
            &&score(p,"ocs_bz")==expected.roleOwners().size()&&score(p,"ocs_deaths")>=0
            &&score(p,"ocs_deaths")==score(p,"ocs_dm")&&fake("#now","ocs_clock")>=0
            &&score(p,"ocs_exp")>fake("#now","ocs_clock")&&fake("#armed","owca_gate")==1&&fake("#armed","owpa_gate")==1
            &&fake("#armed","ocs_ctl")==1&&fake("#geometry","ocs_ctl")==1&&fake("#room_"+s.name,"ocs_ctl")==1
            &&fake("#r"+expected.ticket(),"ocs_live")==1;
    }
    private L6ReturnEvidence.NativeSession session(class_3222 p) throws IllegalAccessException{
        if(p==null||p.method_37908()!=exact||!p.method_5805()||p.method_7325()||p.method_7337()
                ||p.field_13974.method_14257().method_8379()!=2||p.field_13987==null
                ||p.field_13987.method_32311()!=p)return null;
        var listener=p.field_13987;
        var conn=(class_2535)connection.get(listener);
        return conn!=null&&conn.method_10758()&&!conn.method_10756()
            ?new L6ReturnEvidence.NativeSession(p,listener,conn,exact,score(p,"ocs_deaths")):null;
    }

    /** Explicit future host boundary; not wired to a listener or scheduler. */
    void endWorldTick(class_3218 world){
        if(retired||world!=exact||!context())return;
        long now=exact.method_8510();
        var manager=exact.method_8503().method_3760();
        for(int i=0;i<expected.roleOwners().size();i++){
            var owner=expected.roleOwners().get(i);
            try {
                var p=manager.method_14602(owner);
                var nativeSession=session(p);
                if(nativeSession==null||!owner.equals(p.method_5667())||!seat(p,i+1)){
                    witness.revoke(owner);continue;
                }
                var stamp=score(p,"ocs_exit");
                var dry=stamp==expected.ticket()?returned(p):null;
                var current=authority.currentNativeVictory(exact,p);
                if(current==null||now!=exact.method_8510()||manager.method_14602(owner)!=p
                        ||!nativeSession.same(session(p))||!seat(p,i+1)||stamp!=score(p,"ocs_exit")){
                    witness.revoke(owner);continue;
                }
                witness.observe(new L6ReturnEvidence.Tick(current.victory(),owner,i+1,now,
                    current.sameVictorySession(),nativeSession,true,stamp,p.method_24828(),dry));
            } catch(IllegalAccessException|RuntimeException|LinkageError denied){witness.revoke(owner);}
        }
    }
    List<L6ReturnEvidence.Observation> observations(){
        return !retired&&context()&&expected.during(exact.method_8510())?witness.read():List.of();
    }
    void retire(){if(context()){retired=true;witness.retire();}}
}
