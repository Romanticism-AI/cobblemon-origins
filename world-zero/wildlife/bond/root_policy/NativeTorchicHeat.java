package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F084 actual eligible stationary direct field Heat, independent per-charge expiry. */
final class NativeTorchicHeat{
    record Whole(NativeSouthernDirect.Scope scope,Object classifier,Object pre,Object post,Object input,int tick,V from,V to,boolean complete,boolean grounded,boolean noExternal,boolean collisionResolved){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Whole exact(NativeSouthernDirect.Scope s,class_3222 p,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Whole proof,int t);
        boolean complete(NativeSouthernDirect.Scope s,int t);
    }
    static final class Snapshot{
        private final NativeTorchicHeat bank;private final NativeSouthernDirect.Scope scope;private final long revision;private final int count;
        private Snapshot(NativeTorchicHeat b,NativeSouthernDirect.Scope s,long r,int c){bank=b;scope=s;revision=r;count=c;}
        int count(){return count;}
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final NativeRootBondEligibility eligibility;private final SouthernDirectCooldownLedger ledger;private final NativeTeleportReceipt correction;
    private final NativeChargeWindow charges=new NativeChargeWindow(3,120);private final TorchicStillWindow still=new TorchicStillWindow();
    private NativeSouthernDirect.Scope bound;private Object connection;private V priorPosition;private NativeTeleportReceipt.State prior;private int last=-1;private boolean busy,retired,validTick;private NativeTorchicHearth.Stance hearth;private boolean hearthUsed;private PeckHold peck;
    record PeckHold(Object cue,UUID cast,NativeTorchicHearth.Stance stance,NativeChargeWindow.Hold charges,V origin,int due,boolean stationary){}
    private final Set<UUID> casts=new HashSet<>();private record Seen(Object token,int tick){}private final Set<Object> events=Collections.newSetFromMap(new IdentityHashMap<>());private final ArrayDeque<Seen> recent=new ArrayDeque<>();
    private NativeTorchicHeat(MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility e,SouthernDirectCooldownLedger l,NativeTeleportReceipt c){server=s;world=w;actor=p;authority=a;eligibility=e;ledger=l;correction=c;}
    static NativeTorchicHeat candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility.PrivateAdmission admitted,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeTorchicHeat(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||admitted==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F084 actual movement custody");
        return new NativeTorchicHeat(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),l,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean exact(NativeSouthernDirect.Scope s,int t){if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.TORCHIC||!s.same(authority.current(server,world,actor,t))||!authority.complete(s,t))return false;
        var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F084".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
    private V position(){var p=actor.method_19538();return new V(p.field_1352,p.field_1351,p.field_1350);}
    private void clear(){hearth=null;hearthUsed=false;peck=null;bound=null;connection=null;priorPosition=null;prior=null;validTick=false;still.clear();charges.clear();}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-120){clear();return false;}busy=true;
        try{var s=authority.current(server,world,actor,t);if(!exact(s,t)){clear();return false;}
            var here=position();var state=correction.read(actor.field_13987);
            if(t==last&&bound!=null&&bound.same(s)&&connection==actor.field_13987)return validTick&&here.equals(priorPosition)&&NativeTeleportReceipt.sameIdle(prior,state);
            if(bound==null||!bound.same(s)||connection!=actor.field_13987||t!=last+1){clear();bound=s;connection=actor.field_13987;last=t;priorPosition=here;prior=state;return false;}
            last=t;var p=authority.exact(s,actor,t);
            if(p==null||!s.same(p.scope)||p.classifier==null||p.pre==null||p.post==null||p.input==null||p.pre==p.post||p.pre==p.input||p.post==p.input||p.classifier==p.pre||p.classifier==p.post||p.classifier==p.input||p.tick!=t||!priorPosition.equals(p.from)||!here.equals(p.to)||!p.complete||!p.collisionResolved||!s.room().contains(p.from)||!s.room().contains(p.to)||!NativeTeleportReceipt.sameIdle(prior,state)||!authority.accepted(s,p,t)||!exact(s,t)||!NativeTeleportReceipt.sameIdle(state,correction.read(actor.field_13987))){clear();return false;}
            if(!p.grounded||!p.noExternal||!ground()||!still.advance(t,p.from,p.to))still.clear();
            while(!recent.isEmpty()&&t-recent.getFirst().tick>16)events.remove(recent.removeFirst().token);if(!events.add(p.post)){retired=true;clear();return false;}recent.addLast(new Seen(p.post,t));
            priorPosition=here;prior=state;validTick=true;
            if(peck!=null){if(t>peck.due)peck=null;else if(!p.grounded||!p.noExternal||!ground()||!p.from.equals(peck.origin)||!p.to.equals(peck.origin))peck=new PeckHold(peck.cue,peck.cast,peck.stance,peck.charges,peck.origin,peck.due,false);}
            if(hearth!=null&&t>=hearth.until()&&peck==null){hearth=null;hearthUsed=false;}charges.advance(t);return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    Snapshot snapshot(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){return this.server==s&&this.world==w&&this.actor==p&&expected!=null&&advance(t)&&bound!=null&&bound.same(expected)?new Snapshot(this,bound,charges.revision(),charges.count(t)):null;}
    boolean armHearth(NativeSouthernDirect.Scope s,NativeTorchicHearth.Stance stance,int t){
        if(stance==null||!stance.current(server,world,actor,s,t)||!advance(t)||bound==null||!bound.same(s)||hearth!=null&&t<hearth.until())return false;
        hearth=stance;hearthUsed=false;peck=null;return true;}
    boolean startPeck(NativeSouthernDirect.Scope s,Object cue,UUID cast,int t){
        if(cue==null||cast==null||!advance(t)||bound==null||!bound.same(s))return false;
        if(peck!=null&&t<=peck.due)return false;peck=null;
        if(hearth==null||hearthUsed||t>=hearth.until()||!hearth.current(server,world,actor,s,t)||charges.count(t)==0)return true;
        peck=new PeckHold(cue,cast,hearth,charges.hold(t),position(),t+5,ground());return true;}
    boolean completePeck(NativeSouthernDirect.Scope s,Object cue,UUID cast,PokemonEntity target,NativeWildDamageEvidence.Evidence field,boolean effective,int t){
        if(!advance(t)||bound==null||!bound.same(s))return false;var h=peck;if(h==null)return true;peck=null;
        if(h.cue!=cue||!h.cast.equals(cast)||h.due!=t||h.stance!=hearth)return false;
        if(!effective||!h.stationary||!ground()||!position().equals(h.origin))return true;
        if(target==null||field==null||!field.confirmedTarget(world,target,t)||!h.stance.sameLife(server,world,actor,s,t)||!charges.preserve(h.charges,t))return false;
        hearthUsed=true;return true;}
    boolean earn(NativeSouthernDirect.Scope s,UUID cast,PokemonEntity target,NativeWildDamageEvidence.Evidence field,double range2,int t){
        if(cast==null||!Double.isFinite(range2)||range2<0||target==null||field==null||!field.confirmedTarget(world,target,t)||!advance(t)||bound==null||!bound.same(s)||busy||casts.size()>=65536||!casts.add(cast))return false;
        if(range2>9||!still.stable(t)||charges.count(t)>=3)return true;
        busy=true;try{long now=world.method_8510();var u=actor.method_5667();if(!ledger.ready(u,SouthernDirectCooldownLedger.Lane.TORCHIC_HEAT,now))return true;
            var cd=ledger.reserve(u,s.root(),SouthernDirectCooldownLedger.Lane.TORCHIC_HEAT,now);if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!exact(s,t)||!charges.gain(t)){retired=true;clear();return false;}return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
    boolean still(Snapshot x,NativeSouthernDirect.Scope s,int t){return x!=null&&x.bank==this&&advance(t)&&bound!=null&&bound.same(s)&&x.scope.same(s)&&x.count==charges.count(t)&&x.revision==charges.revision();}
    boolean spend(Snapshot x,NativeSouthernDirect.Scope s,int t){return still(x,s,t)&&charges.consume(x.count,x.revision,t);}
}
