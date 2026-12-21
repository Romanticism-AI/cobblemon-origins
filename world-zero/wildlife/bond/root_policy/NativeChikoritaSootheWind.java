package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.TreeMap;
import java.util.UUID;
import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_9334;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.ChikoritaSootheWind.*;

/** OFF F038 base native two discrete capped healing pulses; exact per-recipient party custody, no Leaf Guard or unverified Fan. */
final class NativeChikoritaSootheWind {
    static final int DURABLE_FROM_AIM=CAST+COOLDOWN;
    record Scope(Object session,Object life,Object profile,Object bond,UUID chikorita,Object room,Object party,Object partyRevision,
                 boolean partyKnown,boolean grass,int slot,class_1799 hand,boolean independentlyKnownNoFan,boolean noExtraProc){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&chikorita!=null&&!chikorita.equals(new UUID(0,0))
            &&room!=null&&partyRevision!=null&&partyKnown&&grass&&slot>=0&&slot<9&&hand!=null&&independentlyKnownNoFan&&noExtraProc;}
        boolean sameCast(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&chikorita.equals(s.chikorita)&&room==s.room&&party==s.party&&slot==s.slot&&hand==s.hand;}
        boolean same(Scope s){return sameCast(s)&&partyRevision==s.partyRevision;}
    }
    record Member(UUID account,class_3222 actor,Object session,Object life,Object room,Object party,Object revision,Object consent,
                  boolean eligibilityKnown,boolean authenticated,boolean consenting){}
    record Roster(Object evaluator,Object partyRevision,boolean complete,List<Member> members){
        Roster{if(members!=null)members=List.copyOf(members);}
    }
    record Healing(Object evaluator,int milliH){}
    record Cooldown(Object independentLedger,Object cue,UUID owner,int aimTick,int until){
        boolean valid(Object op,UUID who,int t){return independentLedger!=null&&independentLedger!=op&&cue==op&&owner!=null&&owner.equals(who)
            &&aimTick==t&&until==t+DURABLE_FROM_AIM;}
    }
    record Permit(UUID id,Object independentOperation,Object cue,Member target,int ordinal,int tick,float grant,boolean noLeafGuard){
        boolean valid(Object exact,Member m,int slot,int t,float amount){return id!=null&&!id.equals(new UUID(0,0))&&independentOperation!=null
            &&independentOperation!=exact&&cue==exact&&target==m&&ordinal==slot&&tick==t&&grant==amount&&noLeafGuard;}
    }
    record Receipt(Object independentObserver,Permit permit,class_3222 recipient,int tick,float before,float after,float max,float grant,
                   boolean exactNativeHeal,boolean noLeafGuardOrOtherProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 priest,int tick);
        /** Independently complete same-party roster incl. explicit known ineligible/offline members, never merely an arbitrary shortlist. */
        Roster roster(Scope scope,int tick);
        Healing powerH(Scope scope,int tick);
        boolean accepted(Scope s,Object cue,Step step,int ordinal,int tick);
        boolean cooldownReady(Scope s,int tick);
        Cooldown reserveCooldown(Scope s,Object cue,int aimTick,int until);
        boolean retainedCooldown(Cooldown cooldown,int tick);
        Permit reserve(Scope scope,Object cue,Member target,int ordinal,int tick,float amount);
        boolean stillReserved(Permit permit,int tick);
        Receipt settled(Scope scope,Permit permit,float before,float after,float max,int tick);
    }
    private record Pending(Object cue,Scope scope,int due,int ordinal,Object connection,Cooldown cooldown){}
    private record Target(Member member,Recipient frame,Object connection,float rawHp,float rawMax){}
    private record Survey(Frame frame,Scope scope,Roster roster,List<Target> targets){}
    private record Prepared(Target target,float grant,Permit permit){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;
    private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final ChikoritaSootheWind policy;private final HashSet<UUID> pulseIds=new HashSet<>();private final IdentityHashMap<Object,Boolean> pulseOps=new IdentityHashMap<>();
    private Pending pending;private Object cue,connection;private Step phase;private Scope view;private Survey survey;private int ordinal=-1;private long serial;private boolean busy,retired;
    private NativeChikoritaSootheWind(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,NativeRootBondEligibility e,
        Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;priest=p;admission=admitted;eligibility=e;authority=a;
        policy=ChikoritaSootheWind.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeChikoritaSootheWind candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeChikoritaSootheWind(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing exact private F038 base native scope");
        return new NativeChikoritaSootheWind(s,w,p,admitted,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()
        &&p.field_13974.method_14257()==class_1934.field_9216&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Result no(State s){return new Result(s,-1,0,null);}
    private boolean baseWeapon(Scope s){
        var inv=priest.method_31548();if(inv.field_7545!=s.slot||inv.method_5438(s.slot)!=s.hand||priest.method_6047()!=s.hand)return false;
        var data=s.hand.method_57824(class_9334.field_49628);if(data==null)return true;
        var n=data.method_57461();return !n.method_10573("origins_equipment",10)||!FAN.equals(n.method_10562("origins_equipment").method_10558("item"));
    }
    private boolean current(Scope s,int t){
        if(!live(t)||!busy||priest.field_13987!=connection||s==null||!s.valid()||!s.same(authority.current(server,world,priest,t))
            ||admission.current(server,world,priest,t)!=s.session||!baseWeapon(s)||!authority.accepted(s,cue,phase,ordinal,t))return false;
        if(phase==Step.START)return authority.cooldownReady(s,t);
        return pending!=null&&pending.connection==connection&&pending.scope.sameCast(s)&&authority.retainedCooldown(pending.cooldown,t);
    }
    Result cast(Object input,int t,Step step,int pulse){
        if(!live(t)||busy||input==null||step==null||serial==Long.MAX_VALUE||t>Integer.MAX_VALUE-DURABLE_FROM_AIM)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null; // no late catch-up
        if(step==Step.START&&pending!=null)return no(State.NOT_READY);
        if(step==Step.PULSE&&(pending==null||pending.cue!=input||pending.ordinal!=pulse||pending.due!=t))return no(State.NOT_READY);
        busy=true;cue=input;phase=step;ordinal=step==Step.START?-1:pulse;connection=priest.field_13987;
        try{
            var r=policy.breathe(++serial,t,step);
            if(r.state()==State.WINDUP){
                var s=view;var cd=authority.reserveCooldown(s,cue,t,t+DURABLE_FROM_AIM);
                if(cd==null||!cd.valid(cue,priest.method_5667(),t)||!authority.retainedCooldown(cd,t)||!s.same(authority.current(server,world,priest,t))||!baseWeapon(s)||!live(t)){revoke();return no(State.UNKNOWN);}
                pending=new Pending(cue,s,t+CAST,0,connection,cd);
            }
            if(step==Step.PULSE){
                if((r.state()==State.PULSED||r.state()==State.EMPTY)&&r.ordinal()==0)pending=new Pending(cue,pending.scope,t+INTERVAL,1,connection,pending.cooldown);
                else pending=null;
            }
            if(r.state()==State.UNKNOWN||r.state()==State.OFF)revoke();return r;
        }catch(RuntimeException|LinkageError unknown){revoke();return no(State.UNKNOWN);}
        finally{busy=false;cue=null;phase=null;ordinal=-1;connection=null;view=null;survey=null;}
    }
    int due(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    private boolean sight(V a,V b){
        if(a.distance2(b)>49)return false;var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return false;
        for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return false;
        return world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333;
    }
    private static boolean memberSame(Member a,Member b){return a!=null&&b!=null&&a.equals(b)&&a.actor==b.actor&&a.session==b.session&&a.life==b.life
        &&a.room==b.room&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent;}
    private Survey survey(Scope s,Priest p,int t){
        if(!current(s,t)||!p.eye().equals(v(priest.method_33571())))return null;
        var roster=authority.roster(s,t);var H=authority.powerH(s,t);
        if(roster==null||roster.evaluator==null||roster.partyRevision!=s.partyRevision||!roster.complete||roster.members==null||roster.members.size()>128
            ||H==null||H.evaluator==null||H.evaluator==roster.evaluator||H.milliH<=0||H.milliH>1_000_000||!current(s,t))return null;
        var ids=new HashSet<UUID>();var actors=new IdentityHashMap<class_3222,Boolean>();var candidates=new TreeMap<UUID,Target>();
        var self=new Member(priest.method_5667(),priest,s.session,s.life,s.room,s.party,s.partyRevision,null,true,true,true);
        var members=new ArrayList<Member>(roster.members);boolean selfListed=false;
        for(var m:members){
            if(m==null||m.account==null||m.account.equals(new UUID(0,0))||!m.eligibilityKnown||m.party!=s.party||m.revision!=s.partyRevision||!ids.add(m.account))return null;
            if(m.account.equals(self.account)){
                if(m.actor!=priest||m.session!=s.session||m.life!=s.life||!m.authenticated||m.room!=s.room)return null;
                selfListed=true;
            }
        }
        if(!selfListed)members.add(self);
        for(var m:members){
            if(m.actor==null){if(m.authenticated)return null;continue;}
            if(!m.actor.method_5667().equals(m.account)||actors.put(m.actor,Boolean.TRUE)!=null)return null;
            if(m.actor!=priest&&(!m.authenticated||!m.consenting||m.consent==null||m.room!=s.room))continue;
            if(m.actor!=priest&&(!m.actor.method_5805()||m.actor.method_31481()||m.actor.method_37908()!=world))continue;
            if(!present(m.actor)||m.session==null||m.life==null||admission.current(server,world,m.actor,t)!=m.session)return null;
            float hp=m.actor.method_6032(),max=m.actor.method_6063();int mhp=NativeHoothootDreamEater.milliCeil(hp),mmax=NativeHoothootDreamEater.milliFloor(max);
            if(mhp<=0||mmax<mhp)return null;
            var at=v(m.actor.method_33571());boolean visible=m.actor==priest||sight(p.eye(),at);
            var r=new Recipient(m.account,m.actor,m.session,m.life,s.room,s.party,m.consent,at,true,true,m.actor==priest||m.consenting,visible,visible,mhp,mmax);
            candidates.put(m.account,new Target(m,r,m.actor.field_13987,hp,max));
        }
        if(!current(s,t)||!p.eye().equals(v(priest.method_33571())))return null;
        var targets=List.copyOf(candidates.values());
        return new Survey(new Frame(p,new Power(H.evaluator,priest,s.life,t,H.milliH),true,targets.stream().map(Target::frame).toList()),s,roster,targets);
    }
    private static boolean sameSurvey(Survey a,Survey b){
        if(a==null||b==null||!a.scope.same(b.scope)||a.roster.evaluator!=b.roster.evaluator||!a.frame.equals(b.frame)||a.targets.size()!=b.targets.size()
            ||a.roster.members.size()!=b.roster.members.size())return false;
        for(int i=0;i<a.roster.members.size();i++)if(!memberSame(a.roster.members.get(i),b.roster.members.get(i)))return false;
        for(int i=0;i<a.targets.size();i++){var x=a.targets.get(i);var y=b.targets.get(i);
            if(!memberSame(x.member,y.member)||x.connection!=y.connection||x.rawHp!=y.rawHp||x.rawMax!=y.rawMax)return false;}
        return true;
    }
    private boolean exactMember(Scope scope,Member member,int t){
        if(member.actor==priest)return member.room==scope.room&&member.session==scope.session&&member.life==scope.life
            &&member.party==scope.party&&member.revision==scope.partyRevision;
        var roster=authority.roster(scope,t);if(roster==null||!roster.complete||roster.evaluator==null||roster.partyRevision!=scope.partyRevision||roster.members==null)return false;
        int n=0;for(var m:roster.members)if(m!=null&&member.account.equals(m.account)){if(!memberSame(member,m))return false;n++;}
        return n==1;
    }
    private boolean casterGeometry(Priest p){
        double yaw=Math.toRadians(priest.method_36454());
        return p.eye().equals(v(priest.method_33571()))&&p.forwardX()==-Math.sin(yaw)&&p.forwardZ()==Math.cos(yaw);
    }
    static int amount(int H,boolean self,int missing){return H<=0||H>1_000_000||missing<=0?0:(int)Math.min((long)H*(self?20:35)/100,missing);}
    static boolean receipt(Receipt r,Permit p,float before,float after,float max){
        return r!=null&&p!=null&&r.independentObserver!=null&&r.independentObserver!=p.independentOperation&&r.independentObserver!=p.cue
            &&r.permit==p&&r.recipient==p.target.actor&&r.tick==p.tick&&r.before==before&&r.after==after&&r.max==max&&r.grant==p.grant
            &&r.exactNativeHeal&&r.noLeafGuardOrOtherProc;
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            if(phase!=step||!priest.method_5667().equals(owner))return null;
            var s=authority.current(server,world,priest,t);if(!NativeChikoritaSootheWind.this.current(s,t))return null;
            var o=eligibility.observe(world,priest,t,s.chikorita);
            if(o.role()!=PlayerClass.PRIEST||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F038".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session)return null;
            double yaw=Math.toRadians(priest.method_36454());var p=new Priest(o.ownership(),PlayerClass.PRIEST,true,s.chikorita,s.bond,s.life,s.profile,
                s.room,s.party,true,v(priest.method_33571()),-Math.sin(yaw),Math.cos(yaw),true,true,null);
            view=s;
            if(step==Step.START)return new Frame(p,null,true,List.of());
            survey=NativeChikoritaSootheWind.this.survey(s,p,t);return survey==null?null:survey.frame;
        }
        public Commit healPulseOnce(Frame exact,Pulse plan){
            var s=view;var initial=survey;int t=exact.priest().root().tick();
            if(plan==null||initial==null||phase!=Step.PULSE||plan.ordinal()!=ordinal||plan.shape()!=Shape.BASE||!exact.equals(initial.frame)
                ||!NativeChikoritaSootheWind.this.current(s,t)||!sameSurvey(initial,NativeChikoritaSootheWind.this.survey(s,exact.priest(),t)))return Commit.REFUSED;
            var pre=new ArrayList<Prepared>();
            for(var h:plan.amounts()){
                var target=initial.targets.stream().filter(x->x.frame.equals(h.exact())).findFirst().orElse(null);
                if(target==null||h.amount()!=amount(exact.healing().hPower(),target.member.actor==priest,target.frame.max()-target.frame.hp()))return Commit.REFUSED;
                float grant=NativeSeelDivingRescue.healFloat(h.amount(),target.rawHp,target.rawMax);if(grant<=0)return Commit.REFUSED;
                var permit=authority.reserve(s,cue,target.member,ordinal,t,grant);
                if(permit==null||!permit.valid(cue,target.member,ordinal,t,grant)||pulseIds.size()>=65536||pulseIds.contains(permit.id)
                    ||pulseOps.containsKey(permit.independentOperation)||!authority.stillReserved(permit,t))return Commit.REFUSED;
                pulseIds.add(permit.id);pulseOps.put(permit.independentOperation,Boolean.TRUE);pre.add(new Prepared(target,grant,permit));
            }
            if(!sameSurvey(initial,NativeChikoritaSootheWind.this.survey(s,exact.priest(),t)))return Commit.REFUSED;
            int issued=0;
            for(var item:pre){
                var m=item.target.member;var player=m.actor;
                if(!NativeChikoritaSootheWind.this.current(s,t)||!casterGeometry(exact.priest())||!exactMember(s,m,t)||!present(player)||player.field_13987!=item.target.connection
                    ||admission.current(server,world,player,t)!=m.session||!authority.stillReserved(item.permit,t)
                    ||player.method_6032()!=item.target.rawHp||player.method_6063()!=item.target.rawMax
                    ||!item.target.frame.contact().equals(v(player.method_33571()))||player!=priest&&!sight(v(priest.method_33571()),v(player.method_33571()))){
                    if(issued==0)return Commit.REFUSED;revoke();throw new IllegalStateException("F038 partial pulse target changed; no retry");
                }
                issued++;player.method_6025(item.grant);
                float after=player.method_6032();var r=authority.settled(s,item.permit,item.target.rawHp,after,item.target.rawMax,t);
                if(!NativeChikoritaSootheWind.this.current(s,t)||!exactMember(s,m,t)||player.method_6032()!=after||player.method_6063()!=item.target.rawMax
                    ||!NativeSeelDivingRescue.exactHeal(item.target.rawHp,after,item.target.rawMax,item.grant)||!receipt(r,item.permit,item.target.rawHp,after,item.target.rawMax)){
                    revoke();throw new IllegalStateException("F038 partial/foreign no-Leaf-Guard heal receipt");
                }
            }
            return Commit.APPLIED;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;cue=null;view=null;survey=null;}}
}
