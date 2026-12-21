package origins.qa.lifecycle;

import java.util.List;
import java.util.Objects;
import java.util.Optional;
import net.minecraft.class_1937;
import net.minecraft.class_269;
import net.minecraft.class_274;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.qa.lifecycle.ArrivalClassSnapshot.Session;

/** Exact regional, read-only first-service/class/XP projection precondition.
 * No legacy survey advance, profile write, native victory assertion or registration. */
final class FabricHuntProgressionSnapshot {
    private static final int MISSING=Integer.MIN_VALUE;
    private static final int[] CURVE={0,1,3,6,10,15,21,28,36,45};
    record Scores(int realm,int home,int slot,int role,int level,int xp,int points,
                  int serviceStep,int serviceRealm,int protection,int death,
                  int arrivalGate,int classGate,int surveyGate,int priorSurvey,
                  int guardianEnrollment,List<Integer> talents) {
        boolean valid(){
            if(realm<1||realm>3||home!=realm||slot!=1||role<1||role>6||level<3||level>10
                ||xp<CURVE[level-1]||xp>(level==10?45:CURVE[level]-1)||points<0||points>level-1
                ||serviceStep!=3||serviceRealm!=4||protection!=0||death!=0
                ||arrivalGate!=1||classGate!=1||surveyGate!=0||priorSurvey!=0&&priorSurvey!=MISSING
                ||role==6&&guardianEnrollment!=1||role!=6&&guardianEnrollment!=0&&guardianEnrollment!=MISSING
                ||talents==null||talents.size()!=4)return false;
            int chosen=0;int[] thresholds={2,4,7,10};
            for(int i=0;i<4;i++){
                Integer t=talents.get(i);if(t==null||t<0||t>2||t!=0&&level<thresholds[i])return false;
                if(t!=0)chosen++;
            }
            return points+chosen==level-1;
        }
    }
    record Frame(Object server,Object world,Object actor,Object handler,Session session,int tick,long savedTick,int leave) {
        boolean same(Frame x){return x!=null&&server!=null&&world!=null&&actor!=null&&handler!=null&&session!=null
            &&server==x.server&&world==x.world&&actor==x.actor&&handler==x.handler&&session.equals(x.session)
            &&tick>=0&&tick==x.tick&&savedTick>=0&&savedTick==x.savedTick&&leave>=0&&leave==x.leave;}
    }
    record Snapshot(Frame frame,Scores scores){}
    static Optional<Snapshot> sample(Frame before,Scores first,Frame after,Scores second){
        return before!=null&&before.same(after)&&first!=null&&first.valid()&&first.equals(second)
            ?Optional.of(new Snapshot(before,first)):Optional.empty();
    }
    private final MinecraftServer server;
    private final FabricArrivalClassSnapshot.Admission admission;
    private FabricHuntProgressionSnapshot(MinecraftServer s,FabricArrivalClassSnapshot.Admission a){server=s;admission=a;}
    static FabricHuntProgressionSnapshot candidateOnly(boolean armed,MinecraftServer s,FabricArrivalClassSnapshot.Admission a){
        return armed?new FabricHuntProgressionSnapshot(Objects.requireNonNull(s),Objects.requireNonNull(a)):new FabricHuntProgressionSnapshot(null,null);
    }
    private static int score(class_269 b,class_9015 h,String key){
        var o=b.method_1170(key);if(o==null||o.method_1116()!=class_274.field_1468)return MISSING;
        var value=b.method_55430(h,o);return value==null?MISSING:value.method_55397();
    }
    private Scores scores(class_3218 w,class_3222 p){
        var b=w.method_8428();var armed=class_9015.method_55422("#armed");var survey=class_9015.method_55422("#survey");
        int realm=score(b,p,"owz_realm");
        return new Scores(realm,score(b,p,"owpa_home"),score(b,p,"owpa_slot1"),score(b,p,"owzp_class"),
            score(b,p,"owzp_lv"),score(b,p,"owzp_xp"),score(b,p,"owzp_pt"),score(b,p,"owxw_xp_step"),
            realm>=1&&realm<=3?score(b,p,"owxw_r"+realm):MISSING,score(b,p,"owz_entry_safe"),score(b,p,"owca_death"),
            score(b,armed,"owca_gate"),score(b,armed,"owpa_gate"),score(b,survey,"owsuv_gate"),score(b,p,"owsuv_step"),
            score(b,p,"owg6_enrolled"),List.of(score(b,p,"owzp_t2"),score(b,p,"owzp_t4"),score(b,p,"owzp_t7"),score(b,p,"owzp_t10")));
    }
    private Frame frame(class_3218 w,class_3222 p,int t){
        if(server==null||w==null||p==null||t<0||w.method_8503()!=server||p.method_37908()!=w||!server.method_18854()
            ||!server.method_3860()||!server.method_3828()||!server.method_43500()||server.method_3724()||server.method_3780()!=t
            ||server.method_3760().method_14602(p.method_5667())!=p||!class_1937.field_25179.equals(w.method_27983())
            ||!p.method_5805()||p.method_31481()||p.field_13974.method_14257().method_8379()!=2||p.field_13987==null||p.field_13987.method_32311()!=p)return null;
        var h=p.field_13987;var a=admission.current(server,w,p,h,t);
        if(a==null||h!=p.field_13987||p.method_37908()!=w||server.method_3780()!=t)return null;
        var leave=net.minecraft.class_3468.field_15419.method_14956(net.minecraft.class_3468.field_15389);
        return new Frame(server,w,p,h,a,t,w.method_8510(),p.method_14248().method_15025(leave));
    }
    Optional<Snapshot> read(class_3218 w,class_3222 p,int t){
        if(admission==null)return Optional.empty();
        try{var before=frame(w,p,t);if(before==null)return Optional.empty();
            var first=scores(w,p);var after=frame(w,p,t);if(after==null)return Optional.empty();
            var second=scores(w,p);return sample(before,first,after,second);
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
}
