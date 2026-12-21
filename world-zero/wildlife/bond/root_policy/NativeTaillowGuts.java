package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
/** OFF F060 exact native Guts lease. Actual +15% transient speed, 8% direct multiplier token usable only by independently complete direct damage composition. */
final class NativeTaillowGuts{
    static final int SPEED=15,DAMAGE=8,LIFE=80,CD=440;
    enum State{OFF,REFUSED,APPLIED,UNKNOWN}
    record Grant(UUID id,Object operation,PrivateTaillowIncomingHook.Proof proof,class_1324 attr,int tick,int until,boolean exclusive){}
    record Receipt(Object observer,Grant grant,NativeF060GutsAttribute.Lease speed,Bonus bonus,int tick,boolean directLaneComplete){}
    static final class Bonus{
        private final NativeTaillowGuts issuer;private final PrivateTaillowIncomingHook.Scope scope;private final UUID attack;private final int start,until;
        private Bonus(NativeTaillowGuts owner,PrivateTaillowIncomingHook.Scope scope,UUID attack,int start){issuer=owner;this.scope=scope;this.attack=attack;this.start=start;until=start+LIFE;}
        int percent(){return DAMAGE;}int start(){return start;}int until(){return until;}UUID attack(){return attack;}
    }
    interface Authority{
        PrivateTaillowIncomingHook.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        /** Explicit complete exclusive actual direct-damage lane for this owner; cannot merely assert an active flag. */
        boolean completeDamageLane(MinecraftServer s,class_3218 w,class_3222 p,int t);
        boolean exclusiveSpeed(PrivateTaillowIncomingHook.Scope scope,class_1324 attribute,int t);
        Grant reserve(PrivateTaillowIncomingHook.Scope scope,PrivateTaillowIncomingHook.Proof exact,class_1324 attr,int t,int until);
        Receipt settled(PrivateTaillowIncomingHook.Scope scope,Grant grant,NativeF060GutsAttribute.Lease physical,Bonus bonus,int t);
        boolean retainsDirectLane(PrivateTaillowIncomingHook.Scope scope,Bonus bonus,int t);
    }
    private record Active(PrivateTaillowIncomingHook.Scope scope,Object connection,NativeF060GutsAttribute.Lease speed,Bonus bonus,int last){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 player;private final NativeRootBondEligibility eligibility;private final Authority authority;private final TaillowGutsCooldownLedger ledger;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>();private final Set<UUID> grants=new HashSet<>();private Active active;private NativeF060GutsAttribute.Lease cleanup;private boolean busy,retired;
    private NativeTaillowGuts(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,TaillowGutsCooldownLedger l){server=s;world=w;player=p;eligibility=e;authority=a;ledger=l;}
    static NativeTaillowGuts candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,TaillowGutsCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeTaillowGuts(null,null,null,null,null,null);if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F060 native Guts custody");
        return new NativeTaillowGuts(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean thread(){return server!=null&&server.method_18854();}
    private boolean live(int t){return !retired&&thread()&&server.method_3780()==t&&player.method_37908()==world&&player.method_5805()&&!player.method_31481()&&player.field_13987!=null&&player.field_13987.method_32311()==player&&player.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(player.method_5667())==player;}
    private boolean scope(PrivateTaillowIncomingHook.Scope s,int t){if(!live(t)||s==null||!s.valid()||!s.same(authority.current(server,world,player,t))||!authority.completeDamageLane(server,world,player,t))return false;var e=eligibility.observe(world,player,t,s.root());return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F060".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private void cleanupOwned(){if(cleanup==null)return;try{if(!NativeF060GutsAttribute.owns(cleanup)){cleanup=null;return;}NativeF060GutsAttribute.remove(cleanup);if(!NativeF060GutsAttribute.owns(cleanup))cleanup=null;}catch(RuntimeException|LinkageError e){}}
    private boolean clearLease(){if(active!=null){cleanup=active.speed;active=null;}cleanupOwned();return cleanup==null;}
    boolean advance(int t){if(!thread()||busy)return false;busy=true;try{if(retired){cleanupOwned();return false;}if(active==null)return live(t)&&cleanup==null;
        if(t<active.last||t>active.last+1||t>=active.bonus.until||active.connection!=player.field_13987||!scope(active.scope,t)||player.method_5996(class_5134.field_23719)!=active.speed.nativeAttribute()||!NativeF060GutsAttribute.owns(active.speed)||!authority.exclusiveSpeed(active.scope,active.speed.nativeAttribute(),t)||!authority.retainsDirectLane(active.scope,active.bonus,t)){if(!clearLease()){revoke();return false;}return live(t);}
        active=new Active(active.scope,active.connection,active.speed,active.bonus,t);return true;
    }catch(RuntimeException|LinkageError e){revoke();return false;}finally{busy=false;}}
    State activate(PrivateTaillowIncomingHook hook,PrivateTaillowIncomingHook.Proof proof){
        if(!thread()||retired||busy||hook==null||proof==null||proof.server()!=server||proof.world()!=world||proof.player()!=player||!hook.take(proof))return State.OFF;
        int t=proof.tick();if(!advance(t)||active!=null||t>Integer.MAX_VALUE-CD)return State.REFUSED;busy=true;var conn=player.field_13987;
        try{var s=proof.scope();if(!scope(s,t)||proof.before().hp()*100.0<proof.before().max()*35.0||proof.after().hp()*100.0>=proof.after().max()*35.0||proof.after().hp()<=0)return State.REFUSED;
            var attr=player.method_5996(class_5134.field_23719);long now=world.method_8510();var owner=player.method_5667();
            if(attr==null||attr.method_6199(NativeF060GutsAttribute.id())!=null||attr.method_6199(NativeF042RallyAttribute.id())!=null||attr.method_6199(NativeF056StaticAttribute.id())!=null||!authority.exclusiveSpeed(s,attr,t)||!ledger.ready(owner,TaillowGutsCooldownLedger.Lane.GUTS,now))return State.REFUSED;
            var g=authority.reserve(s,proof,attr,t,t+LIFE);if(g==null||g.id==null||g.id.equals(new UUID(0,0))||g.operation==null||g.operation==proof||g.proof!=proof||g.attr!=attr||g.tick!=t||g.until!=t+LIFE||!g.exclusive||grants.size()>=65536||!grants.add(g.id)||ops.put(g.operation,Boolean.TRUE)!=null)return State.REFUSED;
            var cd=ledger.reserve(owner,s.root(),TaillowGutsCooldownLedger.Lane.GUTS,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||player.field_13987!=conn||!authority.exclusiveSpeed(s,attr,t)){revoke();return State.UNKNOWN;}
            var effect=NativeF060GutsAttribute.add(attr,SPEED);if(effect.result()!=NativeF060GutsAttribute.Result.APPLIED){cleanup=effect.lease();revoke();return State.UNKNOWN;}
            var bonus=new Bonus(this,s,proof.attack().id(),t);active=new Active(s,conn,effect.lease(),bonus,t);
            var r=authority.settled(s,g,effect.lease(),bonus,t);if(r==null||r.observer==null||r.observer==g.operation||r.observer==proof||r.grant!=g||r.speed!=effect.lease()||r.bonus!=bonus||r.tick!=t||!r.directLaneComplete||!scope(s,t)||!ledger.retains(cd,now)||!NativeF060GutsAttribute.owns(effect.lease())||!authority.retainsDirectLane(s,bonus,t)){revoke();return State.UNKNOWN;}return State.APPLIED;
        }catch(IOException|RuntimeException|LinkageError e){revoke();return State.UNKNOWN;}finally{busy=false;}}
    Bonus read(int t){if(!advance(t)||active==null)return null;return active.bonus;}
    boolean retains(Bonus b,int t){return b!=null&&b.issuer==this&&read(t)==b&&b.until>t;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&player==p;}
    void revoke(){if(thread()){retired=true;clearLease();}}
}
