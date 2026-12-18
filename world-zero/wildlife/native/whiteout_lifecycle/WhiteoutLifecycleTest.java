package origins.whiteout;

import java.time.Instant;
import java.util.HashMap;
import java.util.List;
import java.util.UUID;

public final class WhiteoutLifecycleTest {
    private static final UUID A=UUID.fromString("20000000-0000-0000-0000-000000000001");
    private static final UUID B=UUID.fromString("20000000-0000-0000-0000-000000000002");
    private static final Instant NOW=Instant.ofEpochSecond(1000000);
    private static final class Fake implements WhiteoutLifecycle.Host {
        boolean gates=true, auth=true, footprint=true, prior=true, room=true, thread=true, sealed=true;
        int stage=0,death=0,level=10,size=2,site=7,bootNonce=47, clock=31;
        Instant now=NOW;
        WhiteoutLifecycle.Grant grant;
        public boolean dedicatedOnlineMainThread(){return thread;}
        public boolean exactPrivateFinalStageAttested(){return sealed;}
        public int score(String who,String key){return key.equals("ocs_clock")?clock:
            key.equals("ocs_live")?(who.equals("#r"+bootNonce)?1:0):gates?1:0;}
        public Instant now(){return now;}
        public WhiteoutLifecycle.Grant approvedGrant(int nonce){return grant;}
        public boolean verifiedPriorIceglass(UUID a){return prior;}
        public WhiteoutLifecycle.Read actor(UUID a,List<WhiteoutLifecycle.Pad> pads,boolean needRoom){
            int role=a.equals(A)?1:2;
            var s=new HashMap<String,Integer>();
            String[] names={"owz_realm","owpa_home","owpa_slot1","owz_entry_safe","owzp_class","owzp_lv","owca_death",
                "ocs_level","ocs_nonce","ocs_seen","ocs_group","ocs_bg","ocs_size","ocs_bz","ocs_role","ocs_br",
                "ocs_site","ocs_bs","ocs_bw","ocs_stage","ocs_deaths","ocs_dm","ocs_exp"};
            int[] values={1,1,1,0,4,level,0,10,bootNonce,bootNonce,62,62,size,size,role,role,site,site,1,stage,death,0,60};
            for(int i=0;i<names.length;i++)s.put(names[i],values[i]);
            boolean foot=footprint&&(pads.equals(WhiteoutLifecycle.EXIT)||
                (needRoom?WhiteoutLifecycle.LOOK:WhiteoutLifecycle.ENTRY).get(role-1).equals(pads.getFirst()));
            return new WhiteoutLifecycle.Read(a,auth,true,foot,room,s);
        }
        void provision(WhiteoutLifecycle policy,int nonce){
            bootNonce=nonce;
            grant=new WhiteoutLifecycle.Grant(policy.bootIdentity(),nonce,62,A,B,NOW.plusSeconds(5),0,0,WhiteoutLifecycle.SEAT);
        }
    }
    private static void eq(WhiteoutLifecycle.Phase actual,WhiteoutLifecycle.Phase expected){if(actual!=expected)throw new AssertionError(actual+" expected "+expected);}
    private static final WhiteoutLifecycle.Phase DENY=WhiteoutLifecycle.Phase.REFUSED;
    private static final WhiteoutLifecycle.Phase HOLD=WhiteoutLifecycle.Phase.APPROACH_HELD;
    private static final WhiteoutLifecycle.Phase READY=WhiteoutLifecycle.Phase.ENCOUNTER_READY_ONLY;
    private static final WhiteoutLifecycle.Phase EXIT=WhiteoutLifecycle.Phase.DRY_RETURN_OBSERVED_ONLY;
    public static void main(String[] args) {
        var f=new Fake();var policy=new WhiteoutLifecycle(true,f);
        eq(policy.approach(47,A,B),DENY);
        f.provision(policy,47);
        eq(new WhiteoutLifecycle(false,f).approach(47,A,B),DENY);
        eq(policy.approach(47,A,A),DENY);
        eq(policy.approach(47,B,A),DENY);
        eq(policy.atCrown(A,B),DENY);
        f.prior=false;eq(policy.approach(47,A,B),DENY);f.prior=true;
        f.auth=false;eq(policy.approach(47,A,B),DENY);f.auth=true;
        f.thread=false;eq(policy.approach(47,A,B),DENY);f.thread=true;
        f.sealed=false;eq(policy.approach(47,A,B),DENY);f.sealed=true;
        f.size=1;eq(policy.approach(47,A,B),DENY);f.size=2;
        f.site=1;eq(policy.approach(47,A,B),DENY);f.site=7;
        f.level=9;eq(policy.approach(47,A,B),DENY);f.level=10;
        f.footprint=false;eq(policy.approach(47,A,B),DENY);f.footprint=true;
        f.gates=false;eq(policy.approach(47,A,B),DENY);f.gates=true;
        f.now=NOW.plusSeconds(5);eq(policy.approach(47,A,B),DENY);f.now=NOW;
        eq(policy.approach(47,A,B),HOLD);
        f.stage=4;eq(policy.atCrown(A,B),READY);
        f.room=false;eq(policy.atCrown(A,B),DENY);f.room=true;
        f.stage=0;eq(policy.approach(47,A,B),DENY);
        f.provision(policy,48);eq(policy.approach(48,A,B),HOLD);
        policy.disconnected(B);
        f.stage=4;eq(policy.atCrown(A,B),DENY);
        f.stage=0;eq(policy.approach(48,A,B),DENY);
        f.provision(policy,49);eq(policy.approach(49,A,B),HOLD);
        f.death=1;f.stage=4;eq(policy.atCrown(A,B),DENY);f.death=0;
        f.stage=0;f.provision(policy,50);eq(policy.approach(50,A,B),HOLD);
        var restarted=new WhiteoutLifecycle(true,f);
        f.stage=4;eq(restarted.atCrown(A,B),DENY);
        f.stage=0;eq(restarted.approach(50,A,B),DENY);
        f.gates=false;f.prior=false;
        eq(restarted.observePhysicalReturn(A),EXIT);
        eq(restarted.observePhysicalReturn(B),EXIT);
        f.footprint=false;eq(restarted.observePhysicalReturn(A),DENY);
        System.out.println("Whiteout exact two-seat/boot/reconnect fail-closed policy checks passed");
    }
}
