package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F082 native observed flank and independently witnessed direct ally Assurance. */
final class NativeSandileMoxie{
    enum Move{BITE,ASSURANCE,CROSSING}
    enum Change{NONE,CHARGE,CONSUME}
    record Target(UUID entity,UUID pokemon,PokemonEntity original){boolean same(Target b){return b!=null&&original==b.original&&entity.equals(b.entity)&&pokemon.equals(b.pokemon);}}
    private record Mark(Target target,int side,int until){}
    private record Ally(Target target,int tick){}
    private record Facing(Target target,SandileFlankWindow window){}
    static final class Plan{
        private final NativeSandileMoxie bank;private final NativeSouthernDirect.Scope scope;private final Target target;private final Mark mark;private final Change change;
        private final int side,pct,tick;
        private Plan(NativeSandileMoxie b,NativeSouthernDirect.Scope s,Target target,Mark mark,Change change,int side,int pct,int tick){bank=b;scope=s;this.target=target;this.mark=mark;this.change=change;this.side=side;this.pct=pct;this.tick=tick;}
        int pct(){return pct;}
    }
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 actor,int t);
        boolean complete(NativeSouthernDirect.Scope s,int t); // complete native visible orientation and direct teammate event stream
        boolean visibleHostile(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
        boolean alliedDirect(NativeSouthernDirect.Scope s,NativePackCueObservation.Receipt h,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final NativeRootBondEligibility eligibility;private final SouthernDirectCooldownLedger ledger;
    private NativeSouthernDirect.Scope bound;private Object connection;private int last=-1;private boolean busy,retired;private Mark mark;
    private final Map<UUID,Facing> faces=new HashMap<>();private final Map<UUID,Ally> allies=new HashMap<>();private final Set<Object> events=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<NativeWildDamageEvidence.FieldKey> fields=new HashSet<>();
    private NativeSandileMoxie(MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility e,SouthernDirectCooldownLedger l){server=s;world=w;actor=p;authority=a;eligibility=e;ledger=l;}
    static NativeSandileMoxie candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility.PrivateAdmission admitted,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeSandileMoxie(null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||admitted==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F082 native flank custody");
        return new NativeSandileMoxie(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),l);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(NativeSouthernDirect.Scope s,int t){if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.SANDILE||!s.same(authority.current(server,world,actor,t))||!authority.complete(s,t))return false;
        var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F082".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private void clear(){bound=null;connection=null;mark=null;faces.clear();allies.clear();}
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-160){clear();return false;}
        busy=true;try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}
            if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}
            last=t;allies.values().removeIf(a->t-a.tick>=50);faces.values().removeIf(f->!f.window.recent(t));
            if(mark!=null&&(t>=mark.until||!wild(mark.target.original)))mark=null;
            return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private Target target(NativeSouthernDirect.Scope s,PokemonEntity e,int t){
        if(!wild(e)||!authority.visibleHostile(s,e,t))return null;
        var b=e.method_5829();var body=new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));
        var eye=v(actor.method_33571());var q=NativeBeldumPolarity.nearest(eye,body);if(q==null||eye.distance2(q)>144||!s.room().contains(eye)||!s.room().contains(q))return null;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(q.x(),q.z()))return null;
        for(int x=(int)Math.floor(Math.min(eye.x(),q.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),q.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(eye.z(),q.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),q.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return null;
        if(world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(q.x(),q.y(),q.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()!=class_239.class_240.field_1333)return null;
        return new Target(e.method_5667(),e.getPokemon().getUuid(),e);}
    boolean observeTarget(PokemonEntity e,int t){
        if(!advance(t)||busy)return false;busy=true;
        try{var s=authority.current(server,world,actor,t);var k=target(s,e,t);if(k==null||!scope(s,t)){if(e!=null)faces.remove(e.method_5667());return false;}
            var f=faces.get(k.entity);if(f==null||!f.target.same(k)){if(faces.size()>=128){faces.clear();return false;}f=new Facing(k,new SandileFlankWindow());faces.put(k.entity,f);}return f.window.observe(t,e.method_36454());
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
    boolean ally(NativePackCueObservation.Receipt hit,int t){
        if(hit==null||!advance(t)||busy||hit.actor()==actor||hit.tick()!=t||!hit.current(server,world,t)||hit.field()==null||!hit.field().confirmedTarget(world,hit.target(),t))return false;busy=true;
        try{var s=authority.current(server,world,actor,t);var k=target(s,hit.target(),t);if(k==null||!scope(s,t)||!authority.alliedDirect(s,hit,t))return false;
            if(events.size()>=65536||ops.size()>=65536||fields.size()>=65536){retired=true;clear();return false;}
            if(events.contains(hit.event())||ops.contains(hit.action())||fields.contains(hit.field().fieldKey()))return false;
            events.add(hit.event());ops.add(hit.action());fields.add(hit.field().fieldKey());if(allies.size()>=128&&!allies.containsKey(k.entity))return false;allies.put(k.entity,new Ally(k,t));return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
    static int coefficient(Move move,boolean ally,boolean consumed){return move==null?0:(move==Move.BITE?120:move==Move.ASSURANCE&&ally?175:145)+(consumed?35:0);}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    Plan prepare(MinecraftServer server,class_3218 world,class_3222 actor,NativeSouthernDirect.Scope s,PokemonEntity e,Move move,int t){
        if(this.server!=server||this.world!=world||this.actor!=actor||s==null||move==null||!advance(t)||busy||bound==null||!bound.same(s))return null;
        busy=true;
        try{var k=target(s,e,t);if(k==null)return null;var f=faces.get(k.entity);if(f==null||!f.target.same(k))return null;
            var heading=f.window.direction(t);if(heading==null)return null;
            int side=SandileFlankWindow.side(heading,v(e.method_19538()),v(actor.method_19538()));var other=allies.get(k.entity);
            boolean allied=other!=null&&other.target.same(k)&&t-other.tick>=0&&t-other.tick<50;
            Change change=Change.NONE;
            if(side!=0&&mark!=null&&mark.target.same(k)&&side==-mark.side){change=Change.CONSUME;}
            else if(side!=0&&mark==null&&ledger.ready(actor.method_5667(),SouthernDirectCooldownLedger.Lane.DUNE_MARK,world.method_8510()))change=Change.CHARGE;
            return new Plan(this,s,k,mark,change,side,coefficient(move,allied,change==Change.CONSUME),t);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return null;}finally{busy=false;}}
    boolean still(Plan p,NativeSouthernDirect.Scope s,PokemonEntity target,Move move,int t){
        if(p==null||p.bank!=this||p.tick!=t)return false;var now=prepare(server,world,actor,s,target,move,t);
        return now!=null&&p.scope.same(now.scope)&&p.target.same(now.target)&&p.mark==now.mark&&p.change==now.change&&p.side==now.side&&p.pct==now.pct;}
    boolean settle(Plan p,NativeSouthernDirect.Scope s,NativeWildDamageEvidence.Evidence field,int t){
        if(p==null||p.bank!=this||p.tick!=t||field==null||!field.confirmedTarget(world,p.target.original,t)||!live(t)||busy||!scope(s,t)||!p.scope.same(s)||p.mark!=mark)return false;
        busy=true;
        try{
            if(p.change==Change.CONSUME){mark=null;return true;}
            if(p.change==Change.CHARGE&&wild(p.target.original)){
                long now=world.method_8510();var cd=ledger.reserve(actor.method_5667(),s.root(),SouthernDirectCooldownLedger.Lane.DUNE_MARK,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)){retired=true;clear();return false;}
                mark=new Mark(p.target,p.side,t+100);}
            if(mark!=null&&!wild(mark.target.original))mark=null;return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
}
