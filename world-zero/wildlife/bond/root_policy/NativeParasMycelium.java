package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F087 owner-only Mycelium and two actual capped ally healing pulses; proposed 20t/40t cadence. */
final class NativeParasMycelium{
    record Target(class_3222 actor,Object session,Object life,Object party,Object revision,Object consent,Object room,boolean willing){}
    record Mark(Target target,int expires){}
    private record Pulse(Target target,Object primary,int milliH,int due,int ordinal){}
    record PulseReceipt(Object observer,Object operation,Object primary,Target target,int tick,int ordinal,float before,float after,float max,float grant,boolean noProc){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        boolean complete(NativeSouthernDirect.Scope s,int t);
        Target recipient(NativeSouthernDirect.Scope s,class_3222 target,int t);
        Object reserve(NativeSouthernDirect.Scope s,Target target,Object primary,int ordinal,float grant,int t);
        boolean retained(Object operation,int t);
        PulseReceipt settled(NativeSouthernDirect.Scope s,Target target,Object primary,Object operation,int ordinal,int t,float before,float after,float max,float grant);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 caster;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;
    private NativeSouthernDirect.Scope bound;private Object connection;private Mark mark;private final Deque<Pulse> pulses=new ArrayDeque<>();private int last=-1;private boolean busy,retired;
    private final Set<Object> primaryOps=Collections.newSetFromMap(new IdentityHashMap<>()),pulseOps=Collections.newSetFromMap(new IdentityHashMap<>());
    private NativeParasMycelium(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,Authority h,SouthernDirectCooldownLedger l){server=s;world=w;caster=p;admission=a;eligibility=e;authority=h;ledger=l;}
    static NativeParasMycelium candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeParasMycelium(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F087 Mycelium native authority");
        return new NativeParasMycelium(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),h,l);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(caster);}
    private boolean owner(NativeSouthernDirect.Scope s,int t){
        if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.PARAS||!s.same(authority.current(server,world,caster,t))||admission.current(server,world,caster,t)!=s.session()||!authority.complete(s,t))return false;
        var e=eligibility.observe(world,caster,t,s.root());return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F087".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static boolean same(Target a,Target b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.room==b.room&&a.willing&&b.willing;}
    private boolean target(NativeSouthernDirect.Scope s,Target a,int t,boolean requireRay){
        if(!owner(s,t)||a==null||a.actor==caster||!present(a.actor)||a.session==null||a.life==null||a.party==null||a.revision==null||a.consent==null||a.room!=s.room().generation()||!a.willing||admission.current(server,world,a.actor,t)!=a.session||!same(a,authority.recipient(s,a.actor,t)))return false;
        var e=v(caster.method_33571());var q=v(a.actor.method_33571());if(!s.room().contains(e)||!s.room().contains(q)||e.distance2(q)>144)return false;
        var border=world.method_8621();if(!border.method_35317(e.x(),e.z())||!border.method_35317(q.x(),q.z()))return false;
        for(int x=(int)Math.floor(Math.min(e.x(),q.x()))>>4;x<=((int)Math.floor(Math.max(e.x(),q.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(e.z(),q.z()))>>4;z<=((int)Math.floor(Math.max(e.z(),q.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
        return !requireRay||world.method_17742(new class_3959(caster.method_33571(),a.actor.method_33571(),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,caster)).method_17783()==class_239.class_240.field_1333&&e.equals(v(caster.method_33571()))&&q.equals(v(a.actor.method_33571()));}
    private void clear(){bound=null;connection=null;mark=null;pulses.clear();}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-180){clear();return false;}busy=true;
        try{var s=authority.current(server,world,caster,t);if(!owner(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||connection!=caster.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=caster.field_13987;}last=t;
            if(mark!=null&&(t>=mark.expires||!target(s,mark.target,t,false)))mark=null;
            while(!pulses.isEmpty()&&pulses.getFirst().due<=t){var p=pulses.removeFirst();if(p.due!=t||!target(s,p.target,t,true)){pulses.clear();break;}if(!pulse(s,p,t)){retired=true;clear();return false;}}
            return true;
        }catch(RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
    static boolean low(float hp,float max){return Float.isFinite(hp)&&Float.isFinite(max)&&hp>0&&max>0&&(double)hp<.55d*max;}
    static int each(int milliH){return milliH>0&&milliH<=1_000_000?(int)((long)milliH*14/100):0;}
    /** Opaque positive manually settled Pollen Puff. Never called by a delayed pulse. */
    boolean primary(NativeSouthernDirect.Scope s,NativeSouthernHealing.ParasPrimary proof,int t){
        if(proof==null||proof.tick()!=t||proof.owner()!=caster||proof.target()==caster||!proof.effective()||!advance(t)||bound==null||!bound.same(s)||busy||primaryOps.size()>=65536||!primaryOps.add(proof.operation()))return false;
        busy=true;
        try{var a=authority.recipient(s,proof.target(),t);if(!target(s,a,t,true)||a.actor.method_6032()!=proof.after()||a.actor.method_6063()!=proof.max())return false;
            if(mark!=null&&same(mark.target,a)){if(!pulses.isEmpty())return false;mark=null;int milli=each(proof.milliH());if(milli<=0)return true;
                pulses.add(new Pulse(a,proof.operation(),milli,t+20,1));pulses.add(new Pulse(a,proof.operation(),milli,t+40,2));return true;}
            long now=world.method_8510();var u=caster.method_5667();
            if(mark==null&&low(proof.before(),proof.max())&&ledger.ready(u,SouthernDirectCooldownLedger.Lane.MYCELIUM,now)){
                var cd=ledger.reserve(u,s.root(),SouthernDirectCooldownLedger.Lane.MYCELIUM,now);if(cd==null||!ledger.retains(cd,now)||!target(s,a,t,true)){retired=true;clear();return false;}mark=new Mark(a,t+120);}
            return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
    private boolean pulse(NativeSouthernDirect.Scope s,Pulse p,int t){
        var a=p.target;float before=a.actor.method_6032(),max=a.actor.method_6063();if(!Float.isFinite(before)||!Float.isFinite(max)||before<=0||before>max)return false;
        float grant=NativeSeelDivingRescue.healFloat(p.milliH,before,max);if(grant<=0)return true;
        var op=authority.reserve(s,a,p.primary,p.ordinal,grant,t);if(op==null||op==p.primary||pulseOps.size()>=65536||!pulseOps.add(op)||!authority.retained(op,t)||!target(s,a,t,true)||before!=a.actor.method_6032()||max!=a.actor.method_6063())return false;
        a.actor.method_6025(grant);float after=a.actor.method_6032();var r=authority.settled(s,a,p.primary,op,p.ordinal,t,before,after,max,grant);
        return r!=null&&r.observer!=null&&r.observer!=op&&r.operation==op&&r.primary==p.primary&&r.ordinal==p.ordinal&&same(a,r.target)&&r.tick==t&&r.before==before&&r.after==after&&r.max==max&&r.grant==grant&&r.noProc&&NativeSeelDivingRescue.exactHeal(before,after,max,grant)&&after==a.actor.method_6032()&&max==a.actor.method_6063()&&target(s,a,t,true)&&authority.retained(op,t);}
}
