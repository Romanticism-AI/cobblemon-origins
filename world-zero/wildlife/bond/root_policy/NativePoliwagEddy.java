package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF F088 exact shared alternating native direct bands and one actual Water-defense event lane. */
final class NativePoliwagEddy{
    enum Band{POUND,WATER_GUN}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        boolean complete(NativeSouthernDirect.Scope s,int t);
    }
    static final class Snapshot{
        private final NativePoliwagEddy bank;private final NativeSouthernDirect.Scope scope;private final long revision;private final int count;
        private Snapshot(NativePoliwagEddy b,NativeSouthernDirect.Scope s,long r,int c){bank=b;scope=s;revision=r;count=c;}
        int count(){return count;}}
    record WaterPermit(UUID id,Object operation,NativeSouthernDirect.Scope scope,int tick,SouthernDirectCooldownLedger.Reservation cd){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final NativeRootBondEligibility eligibility;private final SouthernDirectCooldownLedger ledger;
    private final NativeChargeWindow charges=new NativeChargeWindow(2,200);private NativeSouthernDirect.Scope bound;private Object connection;private int last=-1;private Band prior;private boolean busy,retired;
    private WaterPermit pending;private final Set<UUID> casts=new HashSet<>(),incoming=new HashSet<>();private final Set<Object> incomingOps=Collections.newSetFromMap(new IdentityHashMap<>());
    private NativePoliwagEddy(MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility e,SouthernDirectCooldownLedger l){server=s;world=w;actor=p;authority=a;eligibility=e;ledger=l;}
    static NativePoliwagEddy candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility.PrivateAdmission admitted,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativePoliwagEddy(null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||admitted==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F088 native Eddy custody");
        return new NativePoliwagEddy(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean exact(NativeSouthernDirect.Scope s,int t){if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.POLIWAG||!s.same(authority.current(server,world,actor,t))||!authority.complete(s,t))return false;
        var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F088".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private void clear(){bound=null;connection=null;prior=null;pending=null;charges.clear();}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-200){clear();return false;}busy=true;
        try{var s=authority.current(server,world,actor,t);if(!exact(s,t)){clear();return false;}
            if(pending!=null&&t!=last){retired=true;clear();return false;}
            if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}
            last=t;charges.advance(t);return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    Snapshot snapshot(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){return this.server==s&&this.world==w&&this.actor==p&&expected!=null&&advance(t)&&bound!=null&&bound.same(expected)&&pending==null?new Snapshot(this,bound,charges.revision(),charges.count(t)):null;}
    static boolean validBand(Band b,double range2){return b!=null&&Double.isFinite(range2)&&range2>=0&&(b==Band.POUND?range2<=2.8*2.8:range2>=4.5*4.5&&range2<=64);}
    boolean hit(NativeSouthernDirect.Scope s,UUID cast,PokemonEntity target,NativeWildDamageEvidence.Evidence field,Band band,double range2,int t){
        if(cast==null||target==null||field==null||!field.confirmedTarget(world,target,t)||!advance(t)||bound==null||!bound.same(s)||busy||pending!=null||casts.size()>=65536||!casts.add(cast))return false;
        if(!validBand(band,range2))return true;
        busy=true;
        try{long now=world.method_8510();var owner=actor.method_5667();if(!ledger.ready(owner,SouthernDirectCooldownLedger.Lane.WATER_EDDY,now))return true;
            if(prior==null||prior==band){prior=band;return true;}
            var cd=ledger.reserve(owner,s.root(),SouthernDirectCooldownLedger.Lane.WATER_EDDY,now);if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!exact(s,t)){retired=true;clear();return false;}
            if(charges.count(t)<2&&!charges.gain(t)){retired=true;clear();return false;}prior=null;return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
    WaterPermit beginWater(NativeSouthernDirect.Scope s,UUID id,Object operation,int t){
        if(id==null||id.equals(new UUID(0,0))||operation==null||!advance(t)||bound==null||!bound.same(s)||busy||pending!=null||incoming.size()>=65536||incomingOps.size()>=65536||incoming.contains(id)||incomingOps.contains(operation))return null;
        busy=true;try{long now=world.method_8510();var owner=actor.method_5667();if(!ledger.ready(owner,SouthernDirectCooldownLedger.Lane.WATER_EDDY,now))return null;
            incoming.add(id);incomingOps.add(operation);var cd=ledger.reserve(owner,s.root(),SouthernDirectCooldownLedger.Lane.WATER_EDDY,now);if(cd==null||!ledger.retains(cd,now)||!exact(s,t)){retired=true;clear();return null;}
            pending=new WaterPermit(id,operation,s,t,cd);return pending;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return null;}finally{busy=false;}}
    boolean finishWater(WaterPermit p,NativeSouthernDirect.Scope s,int t){
        if(p==null||pending!=p||busy||p.tick!=t||!p.scope.same(s)||!exact(s,t))return false;
        busy=true;try{long now=world.method_8510();if(!ledger.retains(p.cd,now)||charges.count(t)<2&&!charges.gain(t)){retired=true;clear();return false;}
            prior=null;pending=null;return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
    void uncertain(WaterPermit p){if(server!=null&&server.method_18854()&&p!=null&&pending==p){retired=true;clear();}}
    boolean still(Snapshot x,NativeSouthernDirect.Scope s,int t){return x!=null&&x.bank==this&&advance(t)&&pending==null&&bound!=null&&bound.same(s)&&x.scope.same(s)&&x.count==charges.count(t)&&x.revision==charges.revision();}
    boolean spend(Snapshot x,NativeSouthernDirect.Scope s,int t){return still(x,s,t)&&charges.consume(x.count,x.revision,t);}
}
