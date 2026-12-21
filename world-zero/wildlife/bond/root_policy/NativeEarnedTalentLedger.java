package origins.partybond.root;

import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_269;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.EarnedTalentLedger.*;

/** OFF stable current native earned profile revision, read-only existing scoreboard. No points, choices or effects granted. */
final class NativeEarnedTalentLedger {
    private static final int MISSING=Integer.MIN_VALUE;
    static final class Revision{
        private final Object session;private final class_3222 actor;private final Object connection;private final int realm;
        private final Profile profile;
        private Revision(Object session,class_3222 actor,Object connection,int realm,Profile profile){
            this.session=session;this.actor=actor;this.connection=connection;this.realm=realm;this.profile=profile;
        }
        Profile profile(){return profile;} int realm(){return realm;} Object session(){return session;}
        Practice reviewedPrivatePractice(){return profile.exactPrivatePractice();}
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility.PrivateAdmission admission;private final boolean requireTalentGate;
    private Revision revision;private boolean retired,busy;
    private NativeEarnedTalentLedger(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission,boolean requireTalentGate){
        server=s;world=w;actor=a;this.admission=admission;this.requireTalentGate=requireTalentGate;
    }
    static NativeEarnedTalentLedger candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission){
        return open(on,s,w,a,admission,true);
    }
    /** Base-class Bond profile proof: existing canonical gate may be OFF; no talent effect is granted. */
    static NativeEarnedTalentLedger candidateProfileOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission){
        return open(on,s,w,a,admission,false);
    }
    private static NativeEarnedTalentLedger open(boolean on,MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission,boolean requireTalentGate){
        if(!on)return new NativeEarnedTalentLedger(null,null,null,null,requireTalentGate);
        if(s==null||w==null||a==null||admission==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)
            throw new IllegalArgumentException("exact private earned talent scope");
        return new NativeEarnedTalentLedger(s,w,a,admission,requireTalentGate);
    }
    private static int score(class_269 board,class_9015 holder,String key){
        var objective=board.method_1170(key);if(objective==null)return MISSING;
        var row=board.method_55430(holder,objective);return row==null?MISSING:row.method_55397();
    }
    /** Used by existing strictly scoped practice adapters; all existing arena/gate/admission predicates must remain. */
    static Profile readExisting(class_269 board,class_9015 actor){
        if(board==null||actor==null)return null;
        return exact(score(board,actor,"owzp_class"),score(board,actor,"owzp_lv"),score(board,actor,"owzp_xp"),score(board,actor,"owzp_pt"),
            score(board,actor,"owzp_t2"),score(board,actor,"owzp_t4"),score(board,actor,"owzp_t7"),score(board,actor,"owzp_t10"));
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&server.method_3816()&&server.method_3860()
        &&server.method_3828()&&server.method_43500()&&!server.method_3724()&&world.method_27983().equals(class_1937.field_25179)
        &&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor
        &&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    static boolean eligibleTalentGate(int score,boolean requireArmed){return requireArmed?score==1:score==0||score==1;}
    private int realm(class_269 board){
        var armed=class_9015.method_55422("#armed");
        if(score(board,armed,"owca_gate")!=1||score(board,armed,"owpa_gate")!=1||!eligibleTalentGate(score(board,class_9015.method_55422("#talents"),"owtal_gate"),requireTalentGate)
            ||score(board,actor,"owpa_slot1")!=1||score(board,actor,"owca_death")!=0||score(board,actor,"owz_entry_safe")!=0)return -1;
        int realm=score(board,actor,"owz_realm"),home=score(board,actor,"owpa_home");
        return realm>=1&&realm<=3&&realm==home?realm:-1;
    }
    Revision current(int t){
        if(server==null||!server.method_18854()||busy)return null;
        if(!live(t)){revision=null;return null;}
        busy=true;
        try{
            var handler=actor.field_13987;var session=admission.current(server,world,actor,t);var board=server.method_3845();
            if(session==null||board==null||world.method_8428()!=board){revision=null;return null;}
            int r=realm(board);var a=readExisting(board,actor);
            if(r<1||a==null||realm(board)!=r||!a.equals(readExisting(board,actor))||server.method_3845()!=board
                ||admission.current(server,world,actor,t)!=session||actor.field_13987!=handler||!live(t)){
                revision=null;return null;
            }
            if(revision==null||revision.session!=session||revision.actor!=actor||revision.connection!=handler||revision.realm!=r||!revision.profile.equals(a))
                revision=new Revision(session,actor,handler,r,a);
            return revision;
        }catch(RuntimeException|LinkageError uncertain){revision=null;return null;}
        finally{busy=false;}
    }
    boolean stillCurrent(Revision exact,int t){return exact!=null&&current(t)==exact;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;revision=null;}}
}
