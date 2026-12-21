package origins.iceglass;

import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/** Closed native login/profile admission and independently enforced exclusive freeze contract. */
final class IceglassAdmission {
    static final String GEOMETRY="b24e016d37e6d3836f200a092e0f5d2453464c45a4ba98ed507d6542d9acdeb8";
    static final String CURRENT_GEOMETRY="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    static final String CURRENT_PACK="889cf7b41ff257d345987e5b48a8d8da131efeb90becf7ded21e005b0964a968";
    static final String CURRENT_REGION="5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c";
    static final String CURRENT_QUALIFICATION="90dc9e5bc8470a6878ead43d05e8a08739629d8edb2190bf2ddc1d647d1d4605";
    static final String REGION="70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9";
    static final String PACK="f60e028563dfdac637116ddae1a17e1bfd5ebcf81375f29ca8ebb6c903968555";
    enum Site {FACE,BENCH}
    enum Barrier {MOVEMENT,ATTACK,INTERACT,INVENTORY_CLICK,SWAP_DROP,CRAFT,DEATH,DAMAGE,DIMENSION,
        DISCONNECT,SAVE,COMMAND,EXTERNAL_MOD_MUTATION}
    enum Phase {PREPARED,STARTED,QUARANTINED,SETTLED}
    static final Set<Barrier> ALL=Set.of(Barrier.values());
    record Lease(UUID token,UUID nonce,IceglassNativeRead.Seat seat,long expires,Set<Barrier> covered,Phase phase){
        Lease{covered=Set.copyOf(covered);}
    }
    interface Host {
        /** Independent actual authenticated session/world + durable revision and installed signed stage. */
        IceglassNativeRead.Seat authenticatedSeat(class_3218 w,class_3222 p,String geometry,String region,String pack,Site site);
        /** Current scope must independently prove all three earned real native sample work receipts and exact mounted qualification pack; old scoreboard values alone are insufficient. */
        default boolean qualificationVerified(class_3218 w,class_3222 p,IceglassNativeRead.Seat seat,String qualification){return false;}
        /** Independently prove the exact active site/marker or native shelf shape. */
        boolean siteVerified(class_3218 w,class_3222 p,IceglassNativeRead.Seat seat,Site site);
        /** Installed barrier authority must atomically freeze every listed path.
         * A score/tag alone is not a barrier. No host implementation/registration is included.
         */
        Lease acquireExclusive(IceglassNativeRead.Seat seat,UUID nonce,long expires,Set<Barrier> required);
        Lease current(UUID token);
    }
    private final Host host;
    private final Field connection;
    private final String geometry,region,pack;
    private IceglassAdmission(Host host,Field connection,String geometry,String region,String pack){this.host=host;this.connection=connection;this.geometry=geometry;this.region=region;this.pack=pack;}
    static IceglassAdmission explicitReview(boolean enabled,Host host)throws ReflectiveOperationException{
        return selected(enabled,host,GEOMETRY,REGION,PACK);
    }
    static IceglassAdmission explicitCurrentReview(boolean enabled,Host host)throws ReflectiveOperationException{
        return selected(enabled,host,CURRENT_GEOMETRY,CURRENT_REGION,CURRENT_PACK);
    }
    private static IceglassAdmission selected(boolean enabled,Host host,String geometry,String region,String pack)throws ReflectiveOperationException{
        if(!enabled)return new IceglassAdmission(null,null,geometry,region,pack);
        if(host==null)throw new IllegalArgumentException("independent admission authority absent");
        var f=class_8609.class.getDeclaredField("field_45013");
        if(f.getType()!=class_2535.class||!f.trySetAccessible())throw new IllegalStateException("native peer ABI absent");
        return new IceglassAdmission(host,f,geometry,region,pack);
    }
    private static int score(class_3218 w,class_9015 p,String k){
        var board=w.method_8503().method_3845();var objective=board.method_1170(k);
        if(objective==null)return Integer.MIN_VALUE;var row=board.method_55430(p,objective);
        return row==null?Integer.MIN_VALUE:row.method_55397();
    }
    private static boolean block(class_3218 w,int x,int y,int z,String k){
        return w.method_8398().method_12123(x>>4,z>>4)&&("minecraft:"+k).equals(class_7923.field_41175
            .method_10221(w.method_8320(new class_2338(x,y,z)).method_26204()).toString());
    }
    private static boolean near(class_3222 p,double x,double y,double z){
        double dx=p.method_23317()-x,dy=p.method_23318()-y,dz=p.method_23321()-z;
        double q=dx*dx+dy*dy+dz*dz;
        return Double.isFinite(q)&&q<=.72*.72;
    }
    static boolean currentShelf(class_3218 w){
        int[][] floor={{-1682,116,-1656},{-1681,116,-1656},{-1680,116,-1656},{-1679,116,-1657},{-1678,116,-1657},{-1677,116,-1657},{-1677,116,-1655},{-1677,116,-1654},{-1671,117,-1655},{-1671,117,-1654},{-1671,117,-1653}};
        for(int i=0;i<floor.length;i++){int[] p=floor[i];String b=i>=3&&i<=5?"tuff":"andesite";if(!block(w,p[0],p[1],p[2],b)||!block(w,p[0],p[1]+2,p[2],"air")||!block(w,p[0],p[1]+3,p[2],"air"))return false;}
        return block(w,-1677,117,-1655,"smithing_table")&&block(w,-1677,117,-1654,"air")
            &&block(w,-1682,117,-1656,"copper_ore")&&block(w,-1681,117,-1656,"air")&&block(w,-1680,117,-1656,"iron_ore")
            &&block(w,-1679,117,-1657,"copper_ore")&&block(w,-1678,117,-1657,"air")&&block(w,-1677,117,-1657,"iron_ore")
            &&block(w,-1671,118,-1653,"copper_ore")&&block(w,-1671,118,-1654,"air")&&block(w,-1671,118,-1655,"iron_ore");
    }
    static boolean level(int lv,int xp){
        int[] curve={0,1,3,6,10,15,21,28,36,45};
        return lv>=6&&lv<=10&&xp>=curve[lv-1]&&(lv<10?xp<curve[lv]:xp==45);
    }
    private IceglassNativeRead.Seat checked(class_3218 w,class_3222 p,Site site)throws IllegalAccessException{
        if(host==null||w==null||p==null||site==null)return null;
        var s=w.method_8503();
        if(!(s instanceof class_3176)||!s.method_18854()||!s.method_3828()||!s.method_3860()||s.method_3724()||!s.method_43500()
                ||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)
                ||p.method_37908()!=w||p.method_31481()||!p.method_5805()||!p.method_24828()
                ||s.method_3760().method_14602(p.method_5667())!=p||p.field_13974.method_14257().method_8379()!=2)return null;
        var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;
        var peer=(class_2535)connection.get(handler);
        if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()
                ||!(peer.method_10755() instanceof InetSocketAddress address)||address.getAddress()==null)return null;
        var profile=p.method_7334();
        if(profile==null||!p.method_5667().equals(profile.getId())||!s.method_3760().method_14614()
                ||!s.method_3760().method_14587(profile)||s.method_3760().method_14569(profile))return null;
        int id=score(w,p,"owze_id"),cls=score(w,p,"owzp_class"),step=score(w,p,"owsuv_step");
        if(id<=0||cls<1||cls>5||step<3||step>7||score(w,p,"owz_realm")!=1||score(w,p,"owpa_home")!=1
                ||score(w,p,"owpa_slot1")!=1||score(w,p,"owxw_r1")!=4||!level(score(w,p,"owzp_lv"),score(w,p,"owzp_xp")))return null;
        for(String k:ListNames.RECEIPTS)if(score(w,p,k)!=id)return null;
        for(String k:ListNames.GATES)if(score(w,class_9015.method_55422("#armed"),k)!=1)return null;
        if(score(w,class_9015.method_55422("#native_host"),"owic_host")!=1)return null;
        if(!p.method_5752().containsAll(Set.of("owxt.issued","owze.issued")))return null;
        if(site==Site.FACE){
            if(!near(p,-1692.5,84,-1966.5)||!block(w,-1694,86,-1967,"terracotta")||!block(w,-1693,83,-1967,"andesite")
                    ||!block(w,-1693,84,-1967,"air")||!block(w,-1693,85,-1967,"air"))return null;
        }else if(!near(p,-1676.5,117,-1653.5)||!(geometry.equals(CURRENT_GEOMETRY)?currentShelf(w):block(w,-1677,117,-1655,"blast_furnace")))return null;
        var seat=host.authenticatedSeat(w,p,geometry,region,pack,site);
        if(seat==null||!p.method_5667().equals(seat.owner())||!IceglassNativeRead.uuid(seat.session())||!IceglassNativeRead.uuid(seat.world())
                ||!geometry.equals(seat.geometry())||seat.tick()!=w.method_8510()||seat.tick()<0||seat.tick()>Long.MAX_VALUE-40||seat.revision()<0||!host.siteVerified(w,p,seat,site))return null;
        if(geometry.equals(CURRENT_GEOMETRY)&&!host.qualificationVerified(w,p,seat,CURRENT_QUALIFICATION))return null;
        return seat;
    }
    private static class ListNames{
        static final String[] RECEIPTS={"owxmf_west","owxmf_lee","owxmf_upper"};
        static final String[] GATES={"owca_gate","owpa_gate","owxmf_gate","owic_gate"};
    }
    static boolean matches(Lease l,IceglassNativeRead.Seat seat,UUID nonce){
        return l!=null&&IceglassNativeRead.uuid(l.token())&&nonce.equals(l.nonce())&&seat.equals(l.seat())
            &&l.expires()==seat.tick()+40&&l.covered().equals(ALL)&&l.phase()==Phase.PREPARED;
    }
    Lease admit(class_3218 w,class_3222 p,Site site,UUID nonce){
        if(!IceglassNativeRead.uuid(nonce))return null;
        try{
            var seat=checked(w,p,site);if(seat==null)return null;
            var lease=host.acquireExclusive(seat,nonce,seat.tick()+40,ALL);
            if(!matches(lease,seat,nonce)||!lease.equals(host.current(lease.token())))return null;
            return seat.equals(checked(w,p,site))?lease:null;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
    }
    /** Ready native mutation must have exact independently STARTED full freeze.
     * Expiry denies new mutation; it never authorizes release of unknown outcomes.
     */
    static boolean permitsStarted(Lease l,IceglassNativeMutation.Plan p,IceglassNativeRead.Seat current){
        return l!=null&&IceglassNativeMutation.valid(p)&&l.nonce().equals(p.nonce())&&l.seat().equals(p.beforeSeat())
            &&l.covered().equals(ALL)&&l.phase()==Phase.STARTED&&IceglassNativeMutation.sameFrozenSeat(p.beforeSeat(),current)
            &&l.expires()==p.beforeSeat().tick()+40&&current.tick()<=l.expires();
    }
    static boolean mayRelease(Lease l,boolean durableStarted,boolean independentSettledReceipt){
        return l!=null&&(l.phase()==Phase.PREPARED&&!durableStarted||l.phase()==Phase.SETTLED&&durableStarted&&independentSettledReceipt);
    }
}
