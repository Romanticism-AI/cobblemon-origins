package origins.whiteout;

import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Private read-only containment policy. It issues no grant, spawns nothing, and has no battle or reward method. */
final class WhiteoutLifecycle {
    static final int SITE=7, REALM=1, LEVEL=10;
    static final String SEAT="2051b551996baf0ee87fa8fa7c26d954d881358adf935fe12f7a48a4e00db82d";
    record Pad(int x,int y,int z,String support) {}
    static final List<Pad> ENTRY=List.of(new Pad(-662,156,-2324,"andesite"),new Pad(-662,156,-2323,"andesite"));
    static final List<Pad> LOOK=List.of(new Pad(-606,162,-2256,"polished_andesite"),new Pad(-605,162,-2253,"polished_andesite"));
    static final List<Pad> EXIT=List.of(new Pad(-675,156,-2326,"andesite"),new Pad(-675,156,-2327,"polished_tuff"));
    enum Phase { REFUSED, APPROACH_HELD, ENCOUNTER_READY_ONLY, DRY_RETURN_OBSERVED_ONLY }
    record Read(UUID id, boolean authenticTcp, boolean aliveAdventureGrounded, boolean exactFooting,
                boolean exactRoomLocalWitnesses, Map<String,Integer> scores) {
        int s(String key) { return scores.getOrDefault(key,Integer.MIN_VALUE); }
    }
    // Created only by a separately trusted operator-owned issuer on the current JVM;
    // this policy never mints it from scoreboard or client-supplied values.
    record Grant(UUID boot,int nonce,int group,UUID first,UUID second,Instant expires,int death1,int death2,
                 String seatDigest) {
        boolean samePair(UUID a,UUID b) { return a.equals(first)&&b.equals(second); }
    }
    interface Host {
        Read actor(UUID id,List<Pad> pads,boolean roomWitnesses);
        boolean dedicatedOnlineMainThread();
        boolean exactPrivateFinalStageAttested();
        int score(String holder,String key);
        // Both provider methods remain unset by default. Native Iceglass evidence
        // must come from a separate accepted issuer, never a claimed flag.
        Grant approvedGrant(int nonce);
        boolean verifiedPriorIceglass(UUID actor);
        Instant now();
    }

    private final UUID boot=UUID.randomUUID();
    private final boolean privateArmed;
    private final Host host;
    private Grant active;
    private int highestAcceptedNonce;
    WhiteoutLifecycle(boolean privateArmed,Host host) { this.privateArmed=privateArmed;this.host=host; }
    UUID bootIdentity(){return boot;}
    private boolean gate() {
        return privateArmed && host!=null && host.dedicatedOnlineMainThread() && host.exactPrivateFinalStageAttested()
            && host.score("#armed","owca_gate")==1 && host.score("#armed","owpa_gate")==1
            && host.score("#armed","ocs_ctl")==1 && host.score("#geometry","ocs_ctl")==1
            && host.score("#room_whiteout","ocs_ctl")==1;
    }
    private boolean validGrant(Grant g,UUID a,UUID b) {
        var now=host.now();
        return g!=null && a!=null && b!=null && !a.equals(b) && boot.equals(g.boot())
            && g.samePair(a,b) && SEAT.equals(g.seatDigest()) && g.nonce()>0 && g.group()>0
            && g.death1()>=0 && g.death2()>=0 && g.expires()!=null && g.expires().isAfter(now)
            && !g.expires().isAfter(now.plusSeconds(3600))
            && host.verifiedPriorIceglass(a) && host.verifiedPriorIceglass(b)
            && host.score("#r"+g.nonce(),"ocs_live")==1;
    }
    private boolean role(Read p,UUID id,Grant g,int r,int stage,int deaths) {
        return p!=null && p.id().equals(id) && profile(p) && p.exactFooting()
            && (stage!=4 || p.exactRoomLocalWitnesses())
            && p.s("owca_death")==0 && p.s("ocs_level")==LEVEL
            && p.s("ocs_nonce")==g.nonce() && p.s("ocs_seen")==g.nonce()
            && p.s("ocs_group")==g.group() && p.s("ocs_bg")==g.group()
            && p.s("ocs_size")==2 && p.s("ocs_bz")==2 && p.s("ocs_role")==r && p.s("ocs_br")==r
            && p.s("ocs_site")==SITE && p.s("ocs_bs")==SITE && p.s("ocs_bw")==REALM
            && p.s("ocs_stage")==stage && p.s("ocs_deaths")==deaths && p.s("ocs_dm")==deaths
            && host.score("#now","ocs_clock")>=0 && p.s("ocs_exp")>host.score("#now","ocs_clock");
    }
    private static boolean profile(Read p) {
        return p.authenticTcp() && p.aliveAdventureGrounded() && p.s("owz_realm")==REALM
            && p.s("owpa_home")==REALM && p.s("owpa_slot1")==1 && p.s("owz_entry_safe")==0
            && p.s("owzp_class")>=1 && p.s("owzp_class")<=6 && p.s("owzp_lv")==LEVEL;
    }
    Phase approach(int nonce,UUID a,UUID b) {
        if (!gate() || active!=null || nonce<=highestAcceptedNonce) return Phase.REFUSED;
        var g=host.approvedGrant(nonce);
        if (!validGrant(g,a,b) || g.nonce()!=nonce) return Phase.REFUSED;
        if (!role(host.actor(a,List.of(ENTRY.get(0)),false),a,g,1,0,g.death1()) ||
            !role(host.actor(b,List.of(ENTRY.get(1)),false),b,g,2,0,g.death2())) return Phase.REFUSED;
        active=g;
        highestAcceptedNonce=g.nonce();
        return Phase.APPROACH_HELD;
    }
    Phase atCrown(UUID a,UUID b) {
        var g=active;
        // Invalid requests do not mint alternate seats. Any live failure clears
        // solely this process's early readiness record, not the original room.
        if (!gate() || !validGrant(g,a,b) || !g.equals(host.approvedGrant(g.nonce())) ||
            !role(host.actor(a,List.of(LOOK.get(0)),true),a,g,1,4,g.death1()) ||
            !role(host.actor(b,List.of(LOOK.get(1)),true),b,g,2,4,g.death2())) {
            active=null;
            return Phase.REFUSED;
        }
        return Phase.ENCOUNTER_READY_ONLY;
    }
    void disconnected(UUID player) {
        if (active!=null && (active.first().equals(player)||active.second().equals(player))) active=null;
    }
    Phase observePhysicalReturn(UUID current) {
        // The world never requires the latch, a proof, original owner, outcome,
        // current gates, old nonce, party, or record to physically use the exit.
        // This optional observation does not grant credit or modify movement.
        if (!privateArmed || host==null || !host.dedicatedOnlineMainThread() || current==null) return Phase.REFUSED;
        var p=host.actor(current,EXIT,false);
        return p!=null && p.id().equals(current) && profile(p) && p.exactFooting()
            ?Phase.DRY_RETURN_OBSERVED_ONLY:Phase.REFUSED;
    }
}
