package origins.whiteout;

import java.lang.reflect.Field;
import java.time.Instant;
import java.util.HashMap;
import java.util.List;
import java.util.UUID;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;

/** Exact intermediary 1.21.1 native read adapter, no entrypoint registered. */
final class WhiteoutNativeView implements WhiteoutLifecycle.Host {
    interface TrustedPrerequisites {
        WhiteoutLifecycle.Grant currentBootGrant(int nonce);
        boolean sealedWhiteoutFinalStageAttested(String stageSha256,String seatSha256);
        boolean independentlyVerifiedNativeIceglass(UUID actor);
    }
    record Block(int x,int y,int z,String id) {}
    private static final List<String> KEYS=List.of(
        "owz_realm","owpa_home","owpa_slot1","owz_entry_safe","owzp_class","owzp_lv","owca_death",
        "ocs_level","ocs_nonce","ocs_seen","ocs_group","ocs_bg","ocs_size","ocs_bz","ocs_role","ocs_br",
        "ocs_site","ocs_bs","ocs_bw","ocs_stage","ocs_deaths","ocs_dm","ocs_exp");
    private final MinecraftServer server;
    private final TrustedPrerequisites trusted;
    private final List<Block> room;
    private final Field link;
    WhiteoutNativeView(MinecraftServer server,TrustedPrerequisites trusted) throws ReflectiveOperationException {
        this.server=server;this.trusted=trusted;this.room=WhiteoutRoomPins.BLOCKS;
        if(this.room.size()!=64) throw new IllegalArgumentException("exact Whiteout room shape");
        link=class_8609.class.getDeclaredField("field_45013");
        if(link.getType()!=class_2535.class||!link.trySetAccessible())throw new IllegalStateException("pinned TCP channel unavailable");
    }
    public boolean dedicatedOnlineMainThread(){
        return server!=null&&server.method_18854()&&server.method_3828()&&server.method_3860();
    }
    public boolean exactPrivateFinalStageAttested(){
        return trusted!=null && trusted.sealedWhiteoutFinalStageAttested(
            "43a1846044ce094034a1fb840b72016153f57a5a1c9ba08cb86c7647f73ae0f4",WhiteoutLifecycle.SEAT);
    }
    private String at(int x,int y,int z) {
        var chunk=server.method_30002().method_14178().method_21730(x>>4,z>>4);
        if(chunk==null)return null;
        return class_7923.field_41175.method_10221(chunk.method_8320(new class_2338(x,y,z)).method_26204()).toString();
    }
    private int get(class_9015 who,String key){
        var board=server.method_3845();
        var objective=board.method_1170(key);
        if(objective==null)return Integer.MIN_VALUE;
        var row=board.method_55430(who,objective);
        return row==null?Integer.MIN_VALUE:row.method_55397();
    }
    public int score(String holder,String key){
        return dedicatedOnlineMainThread()?get(class_9015.method_55422(holder),key):Integer.MIN_VALUE;
    }
    public Instant now(){return Instant.now();}
    public WhiteoutLifecycle.Grant approvedGrant(int nonce){return trusted==null?null:trusted.currentBootGrant(nonce);}
    public boolean verifiedPriorIceglass(UUID actor){return trusted!=null&&trusted.independentlyVerifiedNativeIceglass(actor);}
    public WhiteoutLifecycle.Read actor(UUID id,List<WhiteoutLifecycle.Pad> pads,boolean checkRoom){
        if (!dedicatedOnlineMainThread() || id==null) return null;
        class_3222 p=server.method_3760().method_14602(id);
        if (p==null || p.method_37908()!=server.method_30002() || !p.method_5667().equals(id)) return null;
        try {
            var conn=(class_2535)link.get(p.field_13987);
            boolean authentic=conn!=null && conn.method_10758() && !conn.method_10756();
            boolean live=p.method_5805() && p.method_24828() && !p.method_7325() && !p.method_7337()
                && p.field_13974.method_14257().method_8379()==2;
            boolean onPad=pads.stream().anyMatch(v->Math.abs(p.method_23317()-(v.x()+.5))<=.32
                && Math.abs(p.method_23318()-v.y())<=.08 && Math.abs(p.method_23321()-(v.z()+.5))<=.32
                && ("minecraft:"+v.support()).equals(at(v.x(),v.y()-1,v.z()))
                && "minecraft:air".equals(at(v.x(),v.y(),v.z())) && "minecraft:air".equals(at(v.x(),v.y()+1,v.z())));
            boolean exact=checkRoom&&room.stream().allMatch(v->v.id().equals(at(v.x(),v.y(),v.z())));
            var scores=new HashMap<String,Integer>();
            for(var key:KEYS)scores.put(key,get(p,key));
            return new WhiteoutLifecycle.Read(id,authentic,live,onPad,exact, scores);
        } catch (ReflectiveOperationException|RuntimeException|LinkageError unavailable) {return null;}
    }
}
