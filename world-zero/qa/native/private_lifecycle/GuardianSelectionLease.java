package origins.qa.lifecycle;

import java.util.Objects;
import net.minecraft.class_1937;
import net.minecraft.class_266;
import net.minecraft.class_269;
import net.minecraft.class_274;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3468;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.qa.lifecycle.ArrivalClassSnapshot.*;

/** Separate closed native issuer for the existing V8 Guardian class candidate.
 * It writes only ephemeral selection-custody objectives, never class/XP/talents.
 * No registration, no deployed grant, and no signed live authority supplied. */
final class GuardianSelectionLease {
    static final String GEOMETRY="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    static final String CLASS_PACK="561fc42ba3823d90b1029bff2954bd6a7d405e3344a1289e159bbccd6a7e6f14";
    static final int MISSING=Integer.MIN_VALUE;
    enum Outcome{OFF,REFUSED,LEASED,UNCERTAIN}
    record Request(MinecraftServer server,class_3218 world,class_3222 actor,Object handler,Session session,
                   int tick,long savedTick,int realm,int role){}
    record Review(Request request,String geometry,String classPack,int sessionCode,
                  boolean exactEnabledPrivateClassPack,boolean independentSameSessionApproval,
                  boolean actualNativeAuth,boolean noLegacyMigration){}
    @FunctionalInterface interface Authority{Review current(Request r);}
    interface Port {
        boolean valid(); boolean clearSeen(); boolean setSession(int n); boolean syncNativeLeave(int n);
        boolean setLeave(int n); boolean setSeen(int n); boolean setGlobalGate();boolean readBack(int n,int leave,int time);
        void revoke();
    }
    static int queryTime(long worldTick){if(worldTick<0)throw new IllegalArgumentException("negative native world clock");return (int)(worldTick%2147483647L);}
    static boolean scope(Review r,Request q){return scope(r,q,GEOMETRY);}
    static boolean scope(Review r,Request q,String geometry){
        return (GEOMETRY.equals(geometry)||LateCommercialRehearsalAdmission.GEOMETRY.equals(geometry))&&r!=null&&q!=null&&r.request==q&&geometry.equals(r.geometry)&&CLASS_PACK.equals(r.classPack)
            &&r.sessionCode>0&&r.exactEnabledPrivateClassPack&&r.independentSameSessionApproval&&r.actualNativeAuth&&r.noLegacyMigration;
    }
    static Outcome transaction(Port p,int sessionCode,int leave,long worldTime){
        if(p==null||sessionCode<=0||leave<0||worldTime<0)return Outcome.REFUSED;
        boolean consumed=false;
        try{
            if(!p.valid())return Outcome.REFUSED;
            consumed=true;
            int time=queryTime(worldTime);
            // Last per-player write is the exact current time; stale previous
            // lease is removed before anything else. No class/profile writer.
            if(p.clearSeen()&&p.setSession(sessionCode)&&p.syncNativeLeave(leave)&&p.setLeave(leave)
                &&p.valid()&&p.setSeen(time)&&p.setGlobalGate()&&p.valid()&&p.readBack(sessionCode,leave,time))
                return Outcome.LEASED;
        }catch(RuntimeException|LinkageError refused){/* revoke only this player's ephemeral lease */}
        if(consumed)try{p.revoke();}catch(RuntimeException|LinkageError uncertain){return Outcome.UNCERTAIN;}
        return Outcome.REFUSED;
    }
    private final MinecraftServer server;
    private final FabricArrivalClassSnapshot.Admission admission;
    private final Authority authority;
    private final String geometry;
    private GuardianSelectionLease(MinecraftServer s,FabricArrivalClassSnapshot.Admission a,Authority p,String g){server=s;admission=a;authority=p;geometry=g;}
    static GuardianSelectionLease candidateOnly(boolean enabled,MinecraftServer s,FabricArrivalClassSnapshot.Admission a,Authority p){
        return enabled?new GuardianSelectionLease(Objects.requireNonNull(s),Objects.requireNonNull(a),Objects.requireNonNull(p),GEOMETRY)
            :new GuardianSelectionLease(null,null,null,GEOMETRY);
    }
    static GuardianSelectionLease lateCandidateOnly(boolean enabled,MinecraftServer s,FabricArrivalClassSnapshot.Admission a,Authority p){
        return enabled?new GuardianSelectionLease(Objects.requireNonNull(s),Objects.requireNonNull(a),Objects.requireNonNull(p),LateCommercialRehearsalAdmission.GEOMETRY)
            :new GuardianSelectionLease(null,null,null,LateCommercialRehearsalAdmission.GEOMETRY);
    }
    private static int score(class_269 b,class_9015 who,String k){
        class_266 o=b.method_1170(k);if(o==null)return MISSING;
        var v=b.method_55430(who,o);return v==null?MISSING:v.method_55397();
    }
    private static void set(class_269 b,class_9015 who,String k,int n){
        class_266 o=b.method_1170(k);if(o==null)throw new IllegalStateException("missing reviewed objective");
        b.method_55425(who,o,false).method_55410(n);
    }
    private static void clear(class_269 b,class_9015 who,String k){
        var o=b.method_1170(k);if(o!=null)b.method_1155(who,o);
    }
    private static boolean existsCriterion(class_269 b,String name,class_274 criterion){
        var o=b.method_1170(name);return o!=null&&o.method_1116()==criterion;
    }
    private boolean live(class_3218 w,class_3222 p,int tick){
        return server!=null&&w!=null&&p!=null&&w.method_8503()==server&&p.method_37908()==w
            &&server.method_18854()&&server.method_3860()&&server.method_3828()&&server.method_43500()&&!server.method_3724()
            &&server.method_3780()==tick&&server.method_3760().method_14602(p.method_5667())==p
            &&class_1937.field_25179.equals(w.method_27983())&&p.method_5805()&&!p.method_31481()
            &&p.field_13974.method_14257().method_8379()==2&&p.field_13987!=null&&p.field_13987.method_32311()==p;
    }
    Outcome refresh(class_3218 w,class_3222 p,int tick){
        if(authority==null)return Outcome.OFF;
        try{
            if(!live(w,p,tick))return Outcome.REFUSED;
            var board=w.method_8428();var armed=class_9015.method_55422("#armed");var guardian=class_9015.method_55422("#guardian");
            var stat=class_3468.field_15419.method_14956(class_3468.field_15389);
            if(!existsCriterion(board,"owg6_leave",stat))return Outcome.REFUSED;
            for(String k:new String[]{"owg6_gate","owg6_session","owg6_seen","owg6_left","owg6_now","owg6_enrolled"})
                if(!existsCriterion(board,k,class_274.field_1468))return Outcome.REFUSED;
            int realm=score(board,p,"owz_realm"),role=score(board,p,"owzp_class");
            if(role==MISSING)role=0;
            if(realm<1||realm>3||score(board,armed,"owca_gate")!=1||score(board,armed,"owpa_gate")!=1
                ||score(board,p,"owz_entry_safe")!=0||score(board,p,"owca_death")!=0)return Outcome.REFUSED;
            if(role==0){
                var snap=FabricArrivalClassSnapshot.candidateOnly(true,server,admission).read(
                    new Scope(Window.HOME_CLASS_COURT,Realm.values()[realm]),tick,w,p);
                if(snap.isEmpty()||!p.method_24828())return Outcome.REFUSED;
                for(String k:new String[]{"owzp_class","owpa_home","owpa_slot1","owzc_class","owzp_lv","owzp_xp","owzp_pt","owzp_t2","owzp_t4","owzp_t7","owzp_t10","owg6_enrolled"}){
                    int v=score(board,p,k);if(v!=MISSING&&v!=0)return Outcome.REFUSED;
                }
            }else if(role!=6||score(board,p,"owg6_enrolled")!=1||score(board,p,"owpa_home")!=realm
                ||score(board,p,"owpa_slot1")!=1||score(board,p,"owzp_lv")<1||score(board,p,"owzp_lv")>10)
                return Outcome.REFUSED;
            var handler=p.field_13987;var session=admission.current(server,w,p,handler,tick);
            if(session==null)return Outcome.REFUSED;
            long saved=w.method_8510();
            int leave=p.method_14248().method_15025(stat);int existing=score(board,p,"owg6_leave");
            if(leave<0||existing!=MISSING&&existing!=leave)return Outcome.REFUSED;
            var request=new Request(server,w,p,handler,session,tick,saved,realm,role);
            var proof=authority.current(request);
            if(!scope(proof,request,geometry))return Outcome.REFUSED;
            return transaction(new Port(){
                public boolean valid(){
                    if(!live(w,p,tick)||w.method_8510()!=saved||p.field_13987!=handler
                        ||!session.equals(admission.current(server,w,p,handler,tick))||p.method_14248().method_15025(stat)!=leave)return false;
                    var current=authority.current(request);
                    return scope(current,request,geometry)&&current.sessionCode==proof.sessionCode;
                }
                public boolean clearSeen(){clear(board,p,"owg6_seen");return score(board,p,"owg6_seen")==MISSING;}
                public boolean setSession(int n){set(board,p,"owg6_session",n);return score(board,p,"owg6_session")==n;}
                public boolean syncNativeLeave(int n){int v=score(board,p,"owg6_leave");if(v==MISSING)set(board,p,"owg6_leave",n);return score(board,p,"owg6_leave")==n;}
                public boolean setLeave(int n){set(board,p,"owg6_left",n);return score(board,p,"owg6_left")==n;}
                public boolean setSeen(int n){set(board,p,"owg6_seen",n);return score(board,p,"owg6_seen")==n;}
                public boolean setGlobalGate(){set(board,guardian,"owg6_gate",1);return score(board,guardian,"owg6_gate")==1;}
                public boolean readBack(int n,int l,int t){return score(board,p,"owg6_session")==n&&score(board,p,"owg6_left")==l
                    &&score(board,p,"owg6_leave")==l&&score(board,p,"owg6_seen")==t&&score(board,guardian,"owg6_gate")==1;}
                public void revoke(){clear(board,p,"owg6_seen");clear(board,p,"owg6_session");clear(board,p,"owg6_left");}
            },proof.sessionCode,leave,saved);
        }catch(RuntimeException|LinkageError denied){return Outcome.REFUSED;}
    }
}
