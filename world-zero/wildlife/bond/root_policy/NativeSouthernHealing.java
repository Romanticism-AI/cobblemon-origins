package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F077 Nacli Rinse Stone and F079 Petilil Sunlit Remedy; native capped heal and shared effective-combat grain. */
final class NativeSouthernHealing{
    enum Skill{RINSE(NativeSouthernDirect.Family.NACLI,6,120,11,SouthernDirectCooldownLedger.Lane.RINSE_STONE),SUNLIT(NativeSouthernDirect.Family.PETILIL,10,160,10,SouthernDirectCooldownLedger.Lane.SUNLIT_REMEDY),POLLEN(NativeSouthernDirect.Family.PARAS,7,140,12,SouthernDirectCooldownLedger.Lane.POLLEN_PUFF),STERILE(NativeSouthernDirect.Family.PARAS,11,300,10,SouthernDirectCooldownLedger.Lane.STERILE_MYCELIUM),SPROUT(NativeSouthernDirect.Family.PETILIL,6,240,8,SouthernDirectCooldownLedger.Lane.SPROUT_STEP),WHITE(NativeSouthernDirect.Family.NACLI,11,400,9,SouthernDirectCooldownLedger.Lane.WHITE_SEAL);
        final NativeSouthernDirect.Family family;final int cast,cd,range;final SouthernDirectCooldownLedger.Lane lane;
        Skill(NativeSouthernDirect.Family f,int c,int d,int r,SouthernDirectCooldownLedger.Lane l){family=f;cast=c;cd=d;range=r;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HEALED,PACED,SEALED,UNKNOWN}
    record Result(State state,int pct,float grant){}
    record Party(Object party,Object revision,boolean known){boolean valid(){return revision!=null&&known;}boolean same(Party p){return p!=null&&valid()&&p.valid()&&party==p.party&&revision==p.revision;}}
    record Target(class_3222 actor,Object session,Object life,Object room,Object party,Object revision,Object consent,boolean consenting){}
    record Power(Object evaluator,int milliH){boolean valid(){return evaluator!=null&&milliH>0&&milliH<=1_000_000;}boolean same(Power p){return p!=null&&valid()&&p.valid()&&evaluator==p.evaluator&&milliH==p.milliH;}}
    record Receipt(Object observer,Object operation,Object cue,NativeSouthernDirect.Scope owner,Target target,int tick,float before,float after,float max,float grant,boolean noExtraProc,class_1293 removed){}
    static final class GrainHeal{
        private final class_3222 owner,target;private final Object op;private final int tick;private final float before,after;
        private GrainHeal(class_3222 owner,class_3222 target,Object op,int t,float before,float after){this.owner=owner;this.target=target;this.op=op;tick=t;this.before=before;this.after=after;}
        class_3222 owner(){return owner;}class_3222 target(){return target;}Object operation(){return op;}int tick(){return tick;}boolean effective(){return before>0&&after>before&&Float.isFinite(before)&&Float.isFinite(after);}
    }
    static final class ParasPrimary{
        private final class_3222 owner,target;private final Object op;private final int tick,milliH;private final float before,after,max;
        private ParasPrimary(class_3222 owner,class_3222 target,Object op,int t,int h,float before,float after,float max){this.owner=owner;this.target=target;this.op=op;tick=t;milliH=h;this.before=before;this.after=after;this.max=max;}
        class_3222 owner(){return owner;}class_3222 target(){return target;}Object operation(){return op;}int tick(){return tick;}int milliH(){return milliH;}float before(){return before;}float after(){return after;}float max(){return max;}
        boolean effective(){return before>0&&after>before&&after<=max&&Float.isFinite(before)&&Float.isFinite(after)&&Float.isFinite(max);}
    }
    record Pending(NativeSouthernDirect.Scope scope,Target target,Party party,Object cue,Skill skill,Object ownerConnection,Object targetConnection,int due,boolean criticalAtAim,NativeParasPatch.Share patch){}
    record Origin(UUID id,Object evaluator,boolean ordinary,boolean removable,boolean scripted){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&evaluator!=null;}boolean same(Origin o){return o!=null&&valid()&&o.valid()&&id.equals(o.id)&&evaluator==o.evaluator&&ordinary==o.ordinary&&removable==o.removable&&scripted==o.scripted;}}
    record Effect(class_6880<class_1291> type,class_1293 instance,class_2487 serialized,String key,Origin origin,boolean eligible){}
    record Statuses(List<Effect> all,Effect remove){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Party party(NativeSouthernDirect.Scope s,int t);
        boolean complete(NativeSouthernDirect.Scope s,Skill skill,int t); // full actual consent and no omitted eligible combat/gear procs
        Target target(NativeSouthernDirect.Scope s,Object cue,Skill skill,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Target target,Object cue,Skill skill,Step step,int t);
        Power power(NativeSouthernDirect.Scope s,int t);
        Object reserveHeal(NativeSouthernDirect.Scope s,Target target,Object cue,int t,float grant);
        boolean stillReserved(Object operation,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Target target,Object cue,Object operation,int tick,float before,float after,float max,float grant,class_1293 removed);
        NativeParasPatch patch(NativeSouthernDirect.Scope s,int t);
        boolean exactPatch(NativeSouthernDirect.Scope s,NativeParasPatch patch,int t);
        Origin slowOrigin(NativeSouthernDirect.Scope s,Target target,class_1293 instance,int t);
        Object reserveSterile(NativeSouthernDirect.Scope s,Target target,Object cue,int tick,float grant,class_1293 remove);
        PetililNativeGrainBank grains(NativeSouthernDirect.Scope s,int t);
        default NativeStage33ClassPaceBank pace(NativeSouthernDirect.Scope s,int t){return null;}
        default boolean exactPace(NativeSouthernDirect.Scope s,Target target,NativeStage33ClassPaceBank bank,int t){return false;}
        default Object reserveSprout(NativeSouthernDirect.Scope s,Target target,Object cue,int t,float grant,NativeStage33ClassPaceBank bank,NativeStage33ClassPaceBank.Seat seat,int pct){return null;}
        default NativeWhiteSealBank whiteSeal(NativeSouthernDirect.Scope s,int t){return null;}
        default boolean exactWhiteSeal(NativeSouthernDirect.Scope s,Target a,NativeWhiteSealBank b,int t){return false;}
        default Object reserveWhiteSeal(NativeSouthernDirect.Scope s,Target a,Object cue,int t,float grant,NativeWhiteSealBank b,NativeWhiteSealBank.Seat seat){return null;}
        default boolean soloSprout(NativeSouthernDirect.Scope s,Party p,int t){return false;}
        NativeParasMycelium mycelium(NativeSouthernDirect.Scope s,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeSouthernDirect direct;
    private Pending pending;private NativeSouthernDirect.Scope bound;private Object boundConnection;private int last=-1;private boolean busy,retired;
    private PetililNativeGrainBank grainBank;private NativeStage33ClassPaceBank paceBank;private NativeWhiteSealBank whiteBank;private NativeParasMycelium mycelium;private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),operations=Collections.newSetFromMap(new IdentityHashMap<>());
    private NativeSouthernHealing(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,Authority h,SouthernDirectCooldownLedger l,NativeSouthernDirect d){server=s;world=w;priest=p;admission=a;eligibility=e;authority=h;ledger=l;direct=d;}
    static NativeSouthernHealing candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,UUID worldId,NativeSouthernDirect d,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeSouthernHealing(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F077/F079 closed healing custody");
        return new NativeSouthernHealing(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),h,l,d);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private boolean owner(NativeSouthernDirect.Scope s,Skill k,int t){
        if(!live(t)||s==null||!s.valid()||s.family()!=k.family||!s.same(authority.current(server,world,priest,t))||admission.current(server,world,priest,t)!=s.session()||!authority.complete(s,k,t))return false;
        var e=eligibility.observe(world,priest,t,s.root());return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&s.family().id.equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private void clear(){if(whiteBank!=null&&bound!=null)whiteBank.retireDonor(priest,bound.session());whiteBank=null;if(paceBank!=null&&bound!=null)paceBank.retireDonor(NativeStage33ClassPaceBank.Source.F079_SPROUT,priest,bound.session());paceBank=null;pending=null;bound=null;boundConnection=null;grainBank=null;mycelium=null;}
    boolean advance(int t,Skill k){
        if(server==null||!server.method_18854()||busy||k==null)return false;if(!live(t)){clear();return false;}
        busy=true;
        try{var s=authority.current(server,world,priest,t);if(!owner(s,k,t)){clear();return false;}
            if(bound==null||!bound.same(s)||boundConnection!=priest.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;boundConnection=priest.field_13987;}last=t;
            if(k==Skill.WHITE||whiteBank!=null){var w=authority.whiteSeal(s,t);if(w==null||whiteBank!=null&&whiteBank!=w||!w.bound(server,world)||!w.advance(t)){clear();return false;}whiteBank=w;}
            if(k==Skill.SPROUT||paceBank!=null){var b=authority.pace(s,t);if(b==null||paceBank!=null&&paceBank!=b||!b.advance(t)){clear();return false;}paceBank=b;}
            if(k==Skill.SUNLIT||k==Skill.SPROUT){var g=direct==null?null:direct.sharedGrains(server,world,priest,s,t);if(g==null||authority.grains(s,t)!=g||grainBank!=null&&grainBank!=g||!g.bind(s,priest,world,ledger,t)){clear();return false;}grainBank=g;}
            if(k==Skill.POLLEN||k==Skill.STERILE){var m=authority.mycelium(s,t);if(direct==null||!direct.boundLedger(server,world,priest,ledger)||m==null||!m.boundLedger(ledger)||mycelium!=null&&mycelium!=m||!m.advance(t)){clear();return false;}mycelium=m;}
            return owner(s,k,t);
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
    private static boolean same(Target a,Target b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.room==b.room&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.consenting==b.consenting;}
    private boolean target(NativeSouthernDirect.Scope s,Party party,Target a,Object cue,Skill k,Step step,int t){
        if(!owner(s,k,t)||party==null||!party.valid()||!party.same(authority.party(s,t))||a==null||!present(a.actor)||a.session==null||a.life==null||a.room!=s.room().generation()||a.revision!=party.revision||a.party!=party.party||admission.current(server,world,a.actor,t)!=a.session||!same(a,authority.target(s,cue,k,step,t))||!authority.accepted(s,a,cue,k,step,t))return false;
        if(k==Skill.WHITE&&a.actor==priest)return false;
        if(k==Skill.SPROUT&&a.actor==priest&&!authority.soloSprout(s,party,t))return false;
        if(a.actor==priest?(k==Skill.POLLEN||a.session!=s.session()||a.life!=s.life()):party.party==null||a.consent==null||!a.consenting)return false;
        var e=v(priest.method_33571());var q=v(a.actor.method_33571());if(!s.room().contains(e)||!s.room().contains(q)||e.distance2(q)>k.range*k.range)return false;
        var border=world.method_8621();if(!border.method_35317(e.x(),e.z())||!border.method_35317(q.x(),q.z()))return false;
        for(int x=(int)Math.floor(Math.min(e.x(),q.x()))>>4;x<=((int)Math.floor(Math.max(e.x(),q.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(e.z(),q.z()))>>4;z<=((int)Math.floor(Math.max(e.z(),q.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
        if(k==Skill.POLLEN){
            var b=a.actor.method_5829();var direction=v(priest.method_5828(1));var hit=NativeVanilliteIceBeam.contact(e,direction,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),12);
            if(hit==null||e.distance2(hit)<=1e-12||!s.room().contains(hit)||!border.method_35317(hit.x(),hit.z()))return false;
            for(int x=(int)Math.floor(Math.min(e.x(),hit.x()))>>4;x<=((int)Math.floor(Math.max(e.x(),hit.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(e.z(),hit.z()))>>4;z<=((int)Math.floor(Math.max(e.z(),hit.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
            if(world.method_17742(new class_3959(priest.method_33571(),new class_243(hit.x(),hit.y(),hit.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()!=class_239.class_240.field_1333)return false;
            var corridor=new class_238(Math.min(e.x(),hit.x())-.001,Math.min(e.y(),hit.y())-.001,Math.min(e.z(),hit.z())-.001,Math.max(e.x(),hit.x())+.001,Math.max(e.y(),hit.y())+.001,Math.max(e.z(),hit.z())+.001);
            double n=Math.sqrt(e.distance2(hit));
            for(var other:world.method_8333(priest,corridor,x->x instanceof class_1309&&x!=a.actor&&x.method_5805())){var q2=other.method_5829();if(NativeHoothootDreamEater.intersects(e,direction,new V(q2.field_1323,q2.field_1322,q2.field_1321),new V(q2.field_1320,q2.field_1325,q2.field_1324),n))return false;}
            return e.equals(v(priest.method_33571()))&&direction.equals(v(priest.method_5828(1)));
        }
        return (a.actor==priest||world.method_17742(new class_3959(priest.method_33571(),a.actor.method_33571(),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333)&&e.equals(v(priest.method_33571()))&&q.equals(v(a.actor.method_33571()));}
    static boolean critical(float hp,float max){return Float.isFinite(hp)&&Float.isFinite(max)&&hp>0&&max>0&&(double)hp<.4d*max;}
    static int sproutPace(boolean self){return self?8:12;}
    static int pct(Skill k,boolean low){return k==Skill.RINSE?85:k==Skill.SUNLIT?low?115:95:k==Skill.POLLEN?100:k==Skill.STERILE?55:k==Skill.SPROUT?45:k==Skill.WHITE?105:0;}
    static int amount(int milliH,int missing,Skill k,boolean low){return milliH<=0||milliH>1_000_000||missing<=0?0:(int)Math.min(missing,(long)milliH*pct(k,low)/100);}
    private Statuses statuses(NativeSouthernDirect.Scope s,Target a,int t){
        var map=a.actor.method_6088();if(map==null||map.size()>64)return null;var out=new ArrayList<Effect>();Effect pick=null;
        for(var entry:map.entrySet()){var key=entry.getKey();var e=entry.getValue();if(key==null||e==null||e.method_5579()!=key||key.method_40230().isEmpty())return null;
            var raw=e.method_5582();if(!(raw instanceof class_2487 c))return null;
            var name=key.method_40230().orElseThrow().method_29177().toString();boolean slow=key==class_1294.field_5909;var o=slow?authority.slowOrigin(s,a,e,t):null;
            if(slow&&(o==null||!o.valid()))return null;
            boolean eligible=slow&&o.ordinary&&o.removable&&!o.scripted&&e.method_5584()>0&&!e.method_48559()&&!NativeNacliBrineDraw.hidden(c);
            var item=new Effect(key,e,c.method_10553(),name,o,eligible);out.add(item);if(eligible)pick=item;}
        out.sort(Comparator.comparing(Effect::key));return new Statuses(List.copyOf(out),pick);}
    private static boolean sameEffect(Effect a,Effect b){return a!=null&&b!=null&&a.type==b.type&&a.instance==b.instance&&a.serialized.equals(b.serialized)&&a.key.equals(b.key)&&(a.origin==null?b.origin==null:a.origin.same(b.origin))&&a.eligible==b.eligible;}
    private static boolean sameStatuses(Statuses a,Statuses b,boolean removed){if(a==null||b==null)return false;var old=removed?a.all.stream().filter(e->e!=a.remove).toList():a.all;if(old.size()!=b.all.size())return false;
        for(int i=0;i<old.size();i++)if(!sameEffect(old.get(i),b.all.get(i)))return false;return true;}
    private static Result no(State s){return new Result(s,0,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-360||!advance(t,k))return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.skill!=k||pending.due!=t))return no(State.REFUSED);
        busy=true;
        try{var s=authority.current(server,world,priest,t);var party=authority.party(s,t);var a=authority.target(s,cue,k,step,t);
            if(!target(s,party,a,cue,k,step,t)||!bound.same(s)||priest.field_13987!=boundConnection)return no(State.REFUSED);
            var patch=k==Skill.STERILE?authority.patch(s,t):null;var share=patch==null?null:patch.share(server,world,priest,s,a.actor,t);
            if(k==Skill.STERILE&&(patch==null||!patch.boundLedger(ledger)||!authority.exactPatch(s,patch,t)||share==null))return no(State.REFUSED);
            long now=world.method_8510();var u=priest.method_5667();if(!ledger.ready(u,k.lane,now))return no(State.REFUSED);
            if(step==Step.AIM){if(cues.contains(cue)||cues.size()>=65536)return no(State.REFUSED);
                pending=new Pending(s,a,party,cue,k,priest.field_13987,a.actor.field_13987,t+k.cast,critical(a.actor.method_6032(),a.actor.method_6063()),share);return no(State.WINDUP);}
            var p=pending;pending=null;if(!p.scope.same(s)||!p.party.same(party)||!same(p.target,a)||p.ownerConnection!=priest.field_13987||p.targetConnection!=a.actor.field_13987||k==Skill.STERILE&&!patch.still(p.patch,s,t)||!cues.add(cue))return no(State.REFUSED);
            var power=authority.power(s,t);if(power==null||!power.valid()||power.evaluator==cue)return no(State.REFUSED);float before=a.actor.method_6032(),max=a.actor.method_6063();
            var pace=k==Skill.SPROUT?authority.pace(s,t):null;NativeStage33ClassPaceBank.Seat paceSeat=null;int speedPct=0;
            if(k==Skill.SPROUT){speedPct=sproutPace(a.actor==priest);var attr=a.actor.method_5996(class_5134.field_23719);if(pace==null||paceBank!=pace||attr==null||!authority.exactPace(s,a,pace,t))return no(State.REFUSED);paceSeat=new NativeStage33ClassPaceBank.Seat(world,priest,a.actor,s.session(),s.life(),s.profile(),a.session,a.life,a.party,a.revision,a.consent,a.room,attr);if(!pace.canOffer(NativeStage33ClassPaceBank.Source.F079_SPROUT,paceSeat,speedPct,t))return no(State.REFUSED);}
            var white=k==Skill.WHITE?authority.whiteSeal(s,t):null;var whiteSeat=k==Skill.WHITE?new NativeWhiteSealBank.Seat(s,priest,a):null;
            if(k==Skill.WHITE&&(white==null||white!=whiteBank||!authority.exactWhiteSeal(s,a,white,t)||!white.canInstall(whiteSeat,t)))return no(State.REFUSED);
            int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);float grant=NativeSeelDivingRescue.healFloat(amount(power.milliH,cap-hp,k,p.criticalAtAim),before,max);if(k==Skill.SPROUT&&a.actor==priest)grant=0;var status=k==Skill.STERILE?statuses(s,a,t):null;var remove=status==null||status.remove==null?null:status.remove.instance;
            if(k==Skill.STERILE&&(status==null||!sameStatuses(status,statuses(s,a,t),false)))return no(State.REFUSED);
            if(hp<=0||grant<=0&&remove==null&&k!=Skill.SPROUT&&k!=Skill.WHITE)return no(State.REFUSED);
            var operation=k==Skill.STERILE?authority.reserveSterile(s,a,cue,t,grant,remove):k==Skill.SPROUT?authority.reserveSprout(s,a,cue,t,grant,pace,paceSeat,speedPct):k==Skill.WHITE?authority.reserveWhiteSeal(s,a,cue,t,grant,white,whiteSeat):authority.reserveHeal(s,a,cue,t,grant);if(operation==null||operation==cue||operation==power.evaluator||operations.size()>=65536||!operations.add(operation)||!authority.stillReserved(operation,t))return no(State.REFUSED);
            if((k==Skill.SUNLIT||k==Skill.SPROUT)&&(grainBank==null||direct.sharedGrains(server,world,priest,s,t)!=grainBank||authority.grains(s,t)!=grainBank))return no(State.REFUSED);
            var cd=ledger.reserve(u,s.root(),k.lane,now);if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!target(s,party,a,cue,k,step,t)||!power.same(authority.power(s,t))||before!=a.actor.method_6032()||max!=a.actor.method_6063()||!authority.stillReserved(operation,t)||p.ownerConnection!=priest.field_13987||p.targetConnection!=a.actor.field_13987||k==Skill.STERILE&&(!patch.still(share,s,t)||!sameStatuses(status,statuses(s,a,t),false))||k==Skill.WHITE&&(authority.whiteSeal(s,t)!=white||!authority.exactWhiteSeal(s,a,white,t)||!white.canInstall(whiteSeat,t))||k==Skill.SPROUT&&(authority.pace(s,t)!=pace||!authority.exactPace(s,a,pace,t)||!pace.canOffer(NativeStage33ClassPaceBank.Source.F079_SPROUT,paceSeat,speedPct,t))){retired=true;clear();return no(State.UNKNOWN);}
            if(grant>0)a.actor.method_6025(grant);float after=a.actor.method_6032();
            if(k==Skill.STERILE){
                if(!sameStatuses(status,statuses(s,a,t),false)||!patch.still(share,s,t)||!authority.stillReserved(operation,t)){retired=true;clear();return no(State.UNKNOWN);}
                if(remove!=null&&(!a.actor.method_6016(class_1294.field_5909)||!sameStatuses(status,statuses(s,a,t),true))){retired=true;clear();return no(State.UNKNOWN);}}
            var r=authority.settled(s,a,cue,operation,t,before,after,max,grant,remove);
            if(r==null||r.observer==null||r.observer==operation||r.observer==cue||r.observer==power.evaluator||r.operation!=operation||r.cue!=cue||!s.same(r.owner)||!same(a,r.target)||r.tick!=t||r.before!=before||r.after!=after||r.max!=max||r.grant!=grant||!r.noExtraProc||r.removed!=remove||(grant>0?!NativeSeelDivingRescue.exactHeal(before,after,max,grant):after!=before)||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!target(s,party,a,cue,k,step,t)||!ledger.retains(cd,now)||k==Skill.STERILE&&(!patch.still(share,s,t)||!sameStatuses(status,statuses(s,a,t),remove!=null))){retired=true;clear();return no(State.UNKNOWN);}
            if((k==Skill.POLLEN||k==Skill.STERILE&&grant>0&&a.actor!=priest)&&(mycelium==null||authority.mycelium(s,t)!=mycelium||!mycelium.primary(s,new ParasPrimary(priest,a.actor,operation,t,power.milliH,before,after,max),t))){retired=true;clear();return no(State.UNKNOWN);}
            if((k==Skill.SUNLIT||k==Skill.SPROUT&&grant>0)&&!grainBank.earnHeal(s,priest,world,ledger,new GrainHeal(priest,a.actor,operation,t,before,after),t)){retired=true;clear();return no(State.UNKNOWN);}
            if(k==Skill.SPROUT){if(authority.pace(s,t)!=pace||!authority.exactPace(s,a,pace,t)||!target(s,party,a,cue,k,step,t)){retired=true;clear();return no(State.UNKNOWN);}var speed=pace.apply(NativeStage33ClassPaceBank.Source.F079_SPROUT,paceSeat,speedPct,t);if(speed!=NativeStage33ClassPaceBank.Result.APPLIED&&speed!=NativeStage33ClassPaceBank.Result.KEPT){retired=true;clear();return no(State.UNKNOWN);}if(!target(s,party,a,cue,k,step,t)||!ledger.retains(cd,now)){if(speed==NativeStage33ClassPaceBank.Result.APPLIED)pace.discardFresh(NativeStage33ClassPaceBank.Source.F079_SPROUT,paceSeat,speedPct,t);retired=true;clear();return no(State.UNKNOWN);}}
            if(k==Skill.WHITE){if(authority.whiteSeal(s,t)!=white||!authority.exactWhiteSeal(s,a,white,t)||!target(s,party,a,cue,k,step,t)){retired=true;clear();return no(State.UNKNOWN);}var sealed=white.install(whiteSeat,cue,t);if(sealed!=NativeWhiteSealBank.Result.APPLIED&&sealed!=NativeWhiteSealBank.Result.KEPT||!target(s,party,a,cue,k,step,t)||!ledger.retains(cd,now)){retired=true;clear();return no(State.UNKNOWN);}}
            return new Result(k==Skill.WHITE?State.SEALED:k==Skill.SPROUT?State.PACED:State.HEALED,k==Skill.SPROUT&&a.actor==priest?0:pct(k,p.criticalAtAim),grant);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN);}finally{busy=false;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
