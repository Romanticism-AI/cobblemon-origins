package origins.nativeproof;

import java.lang.reflect.Field;
import java.time.Instant;
import java.util.*;
import java.util.function.ToIntFunction;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8609;
import net.minecraft.class_9015;

/** Read-only post-control canonical pair checks. Geometry and signed upstream
 * reservation remain independently supplied; no provider or registration. */
final class GuardianMultiSeatAuthority implements GuardianMultiRoster.Authority {
    record Site(int code,int realm,int minimum) {}
    static Site site(String id){
        if(id==null)return null;
        return switch(id){
            case "moraine" -> new Site(1,1,3);case "cinderline" -> new Site(3,3,3);
            case "iceglass" -> new Site(4,1,6);case "fulgar" -> new Site(5,2,6);
            case "blackglass" -> new Site(6,3,6);case "whiteout" -> new Site(7,1,10);
            case "thunderhead" -> new Site(8,2,10);case "ashencrown" -> new Site(9,3,10);
            default -> null;
        };
    }
    static Site site(String id,GuardianMultiArena.Scope scope){
        if(GuardianMultiArena.STAGE33_REEDGLASS_PAIR.equals(scope))return "reedglass".equals(id)?new Site(2,2,3):null;
        return site(id);
    }
    record Ticket(String run,String site,UUID first,UUID second,int firstLevel,int secondLevel,
                  int nonce,int issuedTick,int expiresTick,Instant expires) {}
    interface Upstream {
        /** Includes signed independent ordered ticket, exact original role/session and
         * native approved arena geometry, including both separately reserved specimens. */
        Optional<Ticket> current(GuardianMultiEvidence.Reservation reservation);
        boolean arena(GuardianMultiEvidence.Reservation reservation,Ticket exact);
        boolean linkedRoot(GuardianMultiEvidence.Reservation reservation,GuardianMultiRoster.Lead exact);
        /** Independent installed-world selection; missing scope fails closed in session. */
        default Optional<GuardianMultiArena.Scope> geometryScope(GuardianMultiEvidence.Reservation reservation){return Optional.empty();}
    }
    private static final int MISSING=Integer.MIN_VALUE;
    private final Upstream upstream;
    private final Field channel;
    private final GuardianMultiEvidence.Reservation pinned;
    private final Ticket ticket;
    private final GuardianMultiArena.Scope scope;
    private GuardianMultiSeatAuthority(Upstream upstream,Field channel,GuardianMultiEvidence.Reservation pinned,Ticket ticket,GuardianMultiArena.Scope scope){
        this.upstream=upstream;this.channel=channel;this.pinned=pinned;this.ticket=ticket;this.scope=scope;
    }
    static Optional<GuardianMultiSeatAuthority> reviewedCandidateOnly(boolean enabled,Upstream upstream,
                                                               GuardianMultiEvidence.Reservation reservation){
        if(!enabled||upstream==null||reservation==null)return Optional.empty();
        try{
            var t=upstream.current(reservation).orElse(null);
            var scope=upstream.geometryScope(reservation).orElse(GuardianMultiArena.ROOM_ONLY);
            if(!matches(t,reservation,scope))return Optional.empty();
            var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return Optional.empty();
            var c=new GuardianMultiSeatAuthority(upstream,f,reservation,t,scope);
            return c.current(reservation)?Optional.of(c):Optional.empty();
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static boolean shape(Ticket t){return shape(t,GuardianMultiArena.ROOM_ONLY);}
    static boolean shape(Ticket t,GuardianMultiArena.Scope scope){
        if(t==null||t.run()==null||!t.run().matches("[a-f0-9]{32}")||t.expires()==null||t.first()==null||t.second()==null
            ||t.first().equals(t.second())||t.nonce()<1||t.issuedTick()<0||t.expiresTick()<=t.issuedTick()
            ||t.expiresTick()-t.issuedTick()>12000)return false;
        var s=site(t.site(),scope);
        return s!=null&&t.firstLevel()>=s.minimum()&&t.firstLevel()<=10&&t.secondLevel()>=s.minimum()&&t.secondLevel()<=10;
    }
    private static boolean matches(Ticket t,GuardianMultiEvidence.Reservation r,GuardianMultiArena.Scope scope){
        return shape(t,scope)&&r!=null&&t.run().equals(r.run())&&t.site().equals(r.site())&&t.expires().equals(r.expires())
            &&r.first()!=null&&r.second()!=null&&r.first().player()!=null&&r.second().player()!=null
            &&r.first().session()!=null&&r.second().session()!=null&&r.first().session()!=r.second().session()
            &&t.first().equals(r.first().player().method_5667())&&t.second().equals(r.second().player().method_5667());
    }
    private int score(class_3218 w,class_9015 holder,String key){
        var board=w.method_8503().method_3845();var obj=board.method_1170(key);
        if(obj==null)return MISSING;var v=board.method_55430(holder,obj);return v==null?MISSING:v.method_55397();
    }
    private int flag(class_3218 w,String holder,String objective){return score(w,class_9015.method_55422(holder),objective);}
    private Object connection(class_3222 p,class_3218 world){
        try{
            if(p==null||p.method_37908()!=world||!p.method_5805()||p.method_7325()||p.method_7337()
                ||p.field_13974.method_14257().method_8379()!=2||p.field_13987==null||p.field_13987.method_32311()!=p)return null;
            var c=(class_2535)channel.get(p.field_13987);
            return c!=null&&c.method_10758()&&!c.method_10756()?c:null;
        }catch(IllegalAccessException|RuntimeException|LinkageError denied){return null;}
    }
    static Map<String,Integer> exactScores(Ticket ticket,int role){return exactScores(ticket,role,GuardianMultiArena.ROOM_ONLY);}
    static Map<String,Integer> exactScores(Ticket ticket,int role,GuardianMultiArena.Scope scope){
        if(!shape(ticket,scope)||(role!=1&&role!=2))return Map.of();
        var s=site(ticket.site(),scope);int n=ticket.nonce();int level=role==1?ticket.firstLevel():ticket.secondLevel();
        return Map.ofEntries(Map.entry("owz_realm",s.realm()),Map.entry("owpa_home",s.realm()),
            Map.entry("owpa_slot1",1),Map.entry("owz_entry_safe",0),Map.entry("owca_death",0),Map.entry("owzp_lv",level),
            Map.entry("ocs_nonce",n),Map.entry("ocs_seen",n),Map.entry("ocs_group",n),Map.entry("ocs_bg",n),
            Map.entry("ocs_size",2),Map.entry("ocs_bz",2),Map.entry("ocs_role",role),Map.entry("ocs_br",role),
            Map.entry("ocs_site",s.code()),Map.entry("ocs_bs",s.code()),Map.entry("ocs_bw",s.realm()),
            Map.entry("ocs_min",s.minimum()),Map.entry("ocs_level",level),Map.entry("ocs_exp",ticket.expiresTick()),
            // Native stage 4 is completed survey controls, not victory; durable stage 3 is separate.
            Map.entry("ocs_stage",4));
    }
    static boolean scoreMatch(Ticket ticket,int role,ToIntFunction<String> read){
        return scoreMatch(ticket,role,read,GuardianMultiArena.ROOM_ONLY);}
    static boolean scoreMatch(Ticket ticket,int role,ToIntFunction<String> read,GuardianMultiArena.Scope scope){
        var exact=exactScores(ticket,role,scope);
        return !exact.isEmpty()&&read!=null&&exact.entrySet().stream().allMatch(e->read.applyAsInt(e.getKey())==e.getValue())
            &&read.applyAsInt("owzp_class")>=1&&read.applyAsInt("owzp_class")<=6
            &&read.applyAsInt("ocs_exit")!=ticket.nonce()&&read.applyAsInt("ocs_deaths")>=0
            &&read.applyAsInt("ocs_dm")==read.applyAsInt("ocs_deaths");
    }
    private boolean seat(class_3218 w,GuardianMultiEvidence.Seat seat,int role){
        var p=seat.player();
        return connection(p,w)==seat.session()&&w.method_8503().method_3760().method_14602(p.method_5667())==p
            &&scoreMatch(ticket,role,key->score(w,p,key),scope);
    }
    @Override public boolean current(GuardianMultiEvidence.Reservation r){
        try{
            if(r!=pinned||!matches(ticket,r,scope)||!scope.equals(upstream.geometryScope(r).orElse(GuardianMultiArena.ROOM_ONLY))||!ticket.expires().isAfter(Instant.now())||r.world()==null)return false;
            var w=r.world();var server=w.method_8503();
            if(!server.method_18854()||!server.method_3860()||!server.method_3828()||server.method_30002()!=w
                ||!class_1937.field_25179.equals(w.method_27983()))return false;
            long t=w.method_8510();
            return t>=ticket.issuedTick()&&t<ticket.expiresTick()&&t==flag(w,"#now","ocs_clock")
                &&flag(w,"#armed","owca_gate")==1&&flag(w,"#armed","owpa_gate")==1
                &&flag(w,"#armed","ocs_ctl")==1&&flag(w,"#geometry","ocs_ctl")==1
                &&flag(w,"#room_"+ticket.site(),"ocs_ctl")==1&&flag(w,"#r"+ticket.nonce(),"ocs_live")==1
                &&ticket.equals(upstream.current(r).orElse(null))
                &&seat(w,r.first(),1)&&seat(w,r.second(),2)
                &&upstream.arena(r,ticket)&&ticket.equals(upstream.current(r).orElse(null));
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean approvedLeadWithinCurrent(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead lead){
        // The evidence observer already checked this same pinned seat/world/
        // controller at this native callback. Avoid four repeated full arena
        // scans per direct HP sample; independently recheck exact linked root.
        return r==pinned&&lead!=null&&(lead.seat()==r.first()||lead.seat()==r.second())&&upstream.linkedRoot(r,lead);
    }
    @Override public boolean approvedLead(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead lead){
        return current(r)&&lead!=null&&(lead.seat()==r.first()||lead.seat()==r.second())
            &&upstream.linkedRoot(r,lead)&&current(r);
    }
}
