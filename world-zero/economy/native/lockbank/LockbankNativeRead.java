package origins.lockbank;

import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;
import java.util.function.IntFunction;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_2487;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8150;
import net.minecraft.class_8609;
import net.minecraft.class_9015;
import net.minecraft.class_9334;

/** Read-only exact native observations. No callbacks, commands, placement or custody mutation. */
final class LockbankNativeRead {
    static final String TERRAIN="dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818";
    static final String V5="4aff1554904433d7bb12aed3d4745b75c8158ce0982617048a35f1eb470653e6";
    static final String TOOL="origins_tool.zapdos/lockbank_prospector_pick/t1";
    static final String MARKER="owxg.lockbank";
    private static final int[] XP={0,1,3,6,10,15,21,28,36,45};
    enum Supply { NONE,FIBER,WRAP }
    record Seat(UUID account,UUID world,UUID session,long tick,long inventoryRevision) {}
    record Stage(UUID world,UUID marker,long tick) {}
    record Pick(UUID owner,UUID serial,int uses) {}
    record Offer(Seat seat,int vacantSlot,int fiberQ1,int wrapsQ1,int classLevel,int classXp,int classId) {}
    interface Host {
        /** Independent existing authorized native session/world/pack authority; not item tags or test fixtures. */
        Seat seat(class_3218 world,class_3222 player,String pack,String geometry);
        /** Independent authorization of this exact installed stage/marker, not evidence inferred from coordinates. */
        boolean currentStage(class_3218 world,UUID worldId,UUID marker,long tick,String pack,String geometry);
        /** Independent durable registry custody for this exact owner, serial and current inventory state. */
        boolean paidCustody(Seat seat,Pick pick);
    }
    private final Host host;
    private final Field connection;
    private LockbankNativeRead(Host host,Field connection){this.host=host;this.connection=connection;}
    static LockbankNativeRead closed(){return new LockbankNativeRead(null,null);}
    static LockbankNativeRead explicitReview(boolean enabled,Host host) throws ReflectiveOperationException{
        if(!enabled)return closed();
        Objects.requireNonNull(host);
        var f=class_8609.class.getDeclaredField("field_45013");
        if(f.getType()!=class_2535.class||!f.trySetAccessible())
            throw new IllegalStateException("Native transport witness missing");
        return new LockbankNativeRead(host,f);
    }
    private static boolean uuid(UUID u){return u!=null&&(u.getMostSignificantBits()!=0||u.getLeastSignificantBits()!=0);}
    private static int score(class_3218 w,class_9015 p,String key){
        var board=w.method_8503().method_3845();
        var objective=board.method_1170(key);
        if(objective==null)return Integer.MIN_VALUE;
        var row=board.method_55430(p,objective);
        return row==null?Integer.MIN_VALUE:row.method_55397();
    }
    static boolean level(int level,int xp){
        return level>=3&&level<=10&&xp>=XP[level-1]&&(level<10?xp<XP[level]:xp==45);
    }
    static Supply material(class_1799 item){
        if(item==null||item.method_7960()||item.method_7947()<1||item.method_7947()>64)return Supply.NONE;
        var model=item.method_57824(class_9334.field_49637);
        var data=item.method_57824(class_9334.field_49628);
        if(model==null||data==null)return Supply.NONE;
        class_2487 tag=data.method_57461();
        if(item.method_7909()==class_1802.field_8276&&model.comp_2382()==423231
                &&tag.method_10573("origins_realm_harvest",10)){
            var sub=tag.method_10562("origins_realm_harvest");
            if(sub.method_10573("realm",3)&&sub.method_10550("realm")==2
                    &&sub.method_10573("quality",3)&&sub.method_10550("quality")==1
                    &&sub.method_10573("gather",1)&&sub.method_10571("gather")==1)return Supply.FIBER;
        }
        if(item.method_7909()==class_1802.field_8407&&model.comp_2382()==423241
                &&tag.method_10573("origins_craft",10)){
            var sub=tag.method_10562("origins_craft");
            if(sub.method_10573("key",8)&&sub.method_10558("key").equals("stormfern_wrap")
                    &&sub.method_10573("quality",3)&&sub.method_10550("quality")==1)return Supply.WRAP;
        }
        return Supply.NONE;
    }
    static Pick itemIdentity(class_1799 item,UUID owner){
        if(!uuid(owner)||item==null||item.method_7960()||item.method_7947()!=1
                ||item.method_7909()!=class_1802.field_8647||item.method_57824(class_9334.field_49637)!=null)return null;
        var data=item.method_57824(class_9334.field_49628);
        if(data==null)return null;
        var tag=data.method_57461();
        if(!tag.method_10573("origins_lockbank_tool",10))return null;
        var sub=tag.method_10562("origins_lockbank_tool");
        if(!sub.method_10541().equals(Set.of("key","schema","owner","serial","realm","tier","uses"))
                ||!sub.method_10573("schema",3)||sub.method_10550("schema")!=1
                ||!sub.method_10573("key",8)||!TOOL.equals(sub.method_10558("key"))
                ||!sub.method_25928("owner")||!owner.equals(sub.method_25926("owner"))
                ||!sub.method_25928("serial")||!sub.method_10573("realm",3)||sub.method_10550("realm")!=2
                ||!sub.method_10573("tier",3)||sub.method_10550("tier")!=1
                ||!sub.method_10573("uses",3))return null;
        var serial=sub.method_25926("serial");
        int uses=sub.method_10550("uses");
        return uuid(serial)&&uses>=1&&uses<=12?new Pick(owner,serial,uses):null;
    }
    static boolean uniqueInventorySerial(IntFunction<class_1799> slots,Pick pick){
        if(slots==null||pick==null)return false;
        int copies=0;
        for(int i=0;i<41;i++){ // native main 36, armor 4 and offhand 1
            var stack=slots.apply(i);
            if(stack==null||stack.method_7960())continue;
            var data=stack.method_57824(class_9334.field_49628);
            if(data==null)continue;
            var tag=data.method_57461();
            if(!tag.method_10573("origins_lockbank_tool",10))continue;
            var state=tag.method_10562("origins_lockbank_tool");
            // Even a malformed or differently named clone of the serial is ambiguous.
            if(state.method_25928("serial")&&pick.serial().equals(state.method_25926("serial")))
                copies+=stack.method_7947();
            if(copies>1)return false;
        }
        return copies==1;
    }
    private static boolean block(class_3218 w,int x,int y,int z,String key){
        return w.method_8398().method_12123(x>>4,z>>4)&&("minecraft:"+key).equals(class_7923.field_41175
                .method_10221(w.method_8320(new class_2338(x,y,z)).method_26204()).toString());
    }
    private static boolean near(class_3222 p,double x,double y,double z){
        double dx=p.method_23317()-x,dy=p.method_23318()-y,dz=p.method_23321()-z;
        double q=dx*dx+dy*dy+dz*dz;
        return Double.isFinite(q)&&q<=.30*.30;
    }
    private Seat checked(class_3218 w,class_3222 p) throws IllegalAccessException{
        if(host==null||w==null||p==null)return null;
        var s=w.method_8503();
        if(!(s instanceof class_3176)||!s.method_18854()||!s.method_3828()
                ||!s.method_3860()||s.method_3724()||!s.method_43500()
                ||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)
                ||p.method_37908()!=w||p.method_31481()||!p.method_5805()||!p.method_24828()
                ||s.method_3760().method_14602(p.method_5667())!=p
                ||p.field_13974.method_14257().method_8379()!=2)return null;
        var handler=p.field_13987;
        if(handler==null||handler.method_32311()!=p)return null;
        var peer=(class_2535)connection.get(handler);
        if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()
                ||!(peer.method_10755() instanceof InetSocketAddress ip)||ip.getAddress()==null)return null;
        var profile=p.method_7334();
        if(profile==null||!p.method_5667().equals(profile.getId())||!s.method_3760().method_14614()
                ||!s.method_3760().method_14587(profile)||s.method_3760().method_14569(profile))return null;
        if(score(w,p,"owz_realm")!=2||score(w,p,"owpa_home")!=2||score(w,p,"owz_entry_safe")!=0
                ||!p.method_5752().contains("owdsc.reedglass_sluice"))return null;
        int c=score(w,p,"owzp_class");
        if(c<1||c>5||!level(score(w,p,"owzp_lv"),score(w,p,"owzp_xp")))return null;
        var h=host.seat(w,p,V5,TERRAIN);
        if(h==null||!p.method_5667().equals(h.account())||!uuid(h.world())||!uuid(h.session())
                ||h.tick()<0||h.tick()!=w.method_8510()||h.inventoryRevision()<0)return null;
        return h;
    }
    Offer purchase(class_3218 w,class_3222 p,int slot){
        if(slot<0||slot>=36)return null;
        try {
            var seat=checked(w,p);
            if(seat==null||!near(p,672.5,79,290.5)||!block(w,672,78,290,"andesite")
                    ||!block(w,672,79,290,"air")||!block(w,672,80,290,"air"))return null;
            for(int x=671;x<=673;x++)for(int z=289;z<=291;z++){
                if(!block(w,x,78,z,"andesite")||!block(w,x,79,z,"air")||!block(w,x,80,z,"air"))return null;
            }
            var inventory=p.method_31548();
            if(!inventory.method_5438(slot).method_7960())return null;
            int fiber=0,wraps=0;
            for(int i=0;i<36;i++){
                var item=inventory.method_5438(i);
                switch(material(item)){
                    case FIBER -> fiber+=item.method_7947();
                    case WRAP -> wraps+=item.method_7947();
                    default -> {}
                }
            }
            if(fiber<2||wraps<2||!seat.equals(checked(w,p)))return null;
            return new Offer(seat,slot,fiber,wraps,score(w,p,"owzp_lv"),score(w,p,"owzp_xp"),score(w,p,"owzp_class"));
        } catch(ReflectiveOperationException|RuntimeException|LinkageError unverified){return null;}
    }
    Stage stage(class_3218 w,class_3222 p){
        try {
            var seat=checked(w,p);
            if(seat==null||!near(p,1398.5,67,318.5)
                    ||score(w,class_9015.method_55422("#lockbank_seam"),"owzs_stage")!=2
                    ||!block(w,1397,66,318,"clay")||!block(w,1398,66,318,"andesite")
                    ||!block(w,1398,67,318,"air")||!block(w,1398,68,318,"air")||!block(w,1397,67,318,"air"))return null;
            var markers=w.method_8390(class_8150.class,new class_238(1398.08,66.95,318.45,1398.18,67.05,318.55),
                m->{
                    double dx=m.method_23317()-1398.13,dy=m.method_23318()-67,dz=m.method_23321()-318.5;
                    return m.method_5752().contains(MARKER)&&dx*dx+dy*dy+dz*dz<=.04*.04;
                });
            if(markers.size()!=1)return null;
            var m=markers.getFirst();
            if(!m.method_5805()||w.method_14190(m.method_5667())!=m
                    ||!host.currentStage(w,seat.world(),m.method_5667(),seat.tick(),V5,TERRAIN)
                    ||!seat.equals(checked(w,p)))return null;
            return new Stage(seat.world(),m.method_5667(),seat.tick());
        } catch(ReflectiveOperationException|RuntimeException|LinkageError unverified){return null;}
    }
    Pick held(class_3218 w,class_3222 p){
        try {
            var seat=checked(w,p);
            if(seat==null)return null;
            var item=itemIdentity(p.method_6047(),seat.account());
            if(item==null||!uniqueInventorySerial(p.method_31548()::method_5438,item)
                    ||!host.paidCustody(seat,item)||!seat.equals(checked(w,p))
                    ||!item.equals(itemIdentity(p.method_6047(),seat.account()))
                    ||!uniqueInventorySerial(p.method_31548()::method_5438,item))return null;
            return item;
        } catch(ReflectiveOperationException|RuntimeException|LinkageError unverified){return null;}
    }
}
