package origins.hushstone.abra;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_7;
import net.minecraft.class_9;
import net.minecraft.class_11;
import net.minecraft.class_238;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;
import static origins.hushstone.abra.AbraSpaceDecision.*;

/** Unregistered one-encounter native ground withdrawal at the exact Hushstone Fold. */
final class HushstoneNativeAbraWithdrawal {
    private static final AtomicReference<HushstoneNativeAbraWithdrawal> ACTIVE=new AtomicReference<>();
    private static boolean preparing;
    private static long generation;
    static final String ARCHIVE="b5ca11c65c5619e6453b5968c8acf8c470a1f77755c9d03e5c8c9b059563718f";
    static final String REGION="3c4232c6556f35e41096f9fed4dac397efaa8cff067be8719dc7c179a52e2bd0";
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object optIn,class_7822 session,Pokemon nativeSpecimen,
                 String archive,String region,int realm,int playerLevel,long generation,int expires) {
        boolean same(Lease x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)
                &&encounter.equals(x.encounter)&&optIn==x.optIn&&archive.equals(x.archive)&&region.equals(x.region)
                &&realm==x.realm&&playerLevel==x.playerLevel
                &&session==x.session&&nativeSpecimen==x.nativeSpecimen&&generation==x.generation&&expires==x.expires;
        }
    }
    @FunctionalInterface interface PrivateEncounter {
        /** Independent current private map/instance and issued Articuno Level 3–10 review, with
         * explicit opt-in and already approved native original encounter. No score/tag provides authority;
         * no I/O on this thread. This optional branch cannot instantiate the encounter. */
        Lease current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
    }
    private record Flight(class_11 path,Cell start,Cell end,int startTick){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final class_3244 handler;
    private final class_2535 transport;
    private final PokemonEntity abra;
    private final Field channel;
    private final PrivateEncounter authority;
    private final Lease lease;
    private final UUID actorId,entityId,pokemonId;
    private final AbraSpaceDecision state=new AbraSpaceDecision();
    private volatile boolean retireRequested;
    private HuntControlSlots.Ticket control;
    private boolean checking,writing,cleaning;
    private Flight flight;
    private int expectedIndex;

    private HushstoneNativeAbraWithdrawal(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,Field f,
                    class_2535 c,PrivateEncounter h,Lease l){
        server=s;world=w;actor=a;handler=a.field_13987;transport=c;abra=b;channel=f;authority=h;lease=l;
        actorId=a.method_5667();entityId=b.method_5667();pokemonId=b.getPokemon().getUuid();
    }
    static synchronized HushstoneNativeAbraWithdrawal arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,
                    PokemonEntity b,PrivateEncounter h){
        if(!requested||s==null||w==null||a==null||b==null||h==null||!s.method_18854()||ACTIVE.get()!=null
            ||preparing)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||!exactRefugeLoaded(w)||a.field_13987==null||!original(w,b))return null;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return null;
            var socket=(class_2535)field.get(a.field_13987);
            int tick=s.method_3780();
            if(!securePlayer(s,w,a,a.field_13987,socket,a.method_45163()))return null;
            var lease=h.current(s,w,a,b,tick);
            if(!valid(lease,tick)||lease.generation()<=generation)return null;
            var own=new HushstoneNativeAbraWithdrawal(s,w,a,b,field,socket,h,lease);
            if(!own.current(tick))return null;
            own.control=HuntControlSlots.reserve(HuntControlSlots.Kind.HUSHSTONE_WITHDRAWAL,
                new HuntControlSlots.Scope(s,w,a,own.handler,lease.session(),b,lease.nativeSpecimen(),lease.deployment(),
                    a.method_5667(),b.method_5667(),lease.nativeSpecimen().getUuid()));
            if(own.control==null)return null;
            boolean committed=false;
            try{
                generation=lease.generation();
                committed=own.current(tick)&&HuntControlSlots.current(own.control)&&ACTIVE.compareAndSet(null,own);
                return committed?own:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(own.control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    void close(){
        retireRequested=true;
        HuntControlSlots.markClosing(control);
        if(server.method_18854()&&!writing&&!cleaning)retire();
    }
    private void retire(){
        // Keep the collision fence until our own navigator is conclusively disowned.
        // The explicit private host may retry a failed stop; never drop ownership of a still-matching path.
        if(!releaseNavigation())return;
        if(ACTIVE.compareAndSet(this,null))HuntControlSlots.finishRelease(control);
    }
    private boolean releaseNavigation(){
        var old=flight;
        if(old==null)return true;
        if(cleaning)return false;
        cleaning=true;
        try{
            if(!original(world,abra)||abra.getPokemon()!=lease.nativeSpecimen()){
                flight=null; // scope now belongs to different native authority/handoff.
                return true;
            }
            var nav=abra.getNavigation();
            if(nav.method_6345()==old.path())nav.method_6340();
            if(nav.method_6345()==old.path()&&!nav.method_6357())return false;
            flight=null;
            return true;
        }catch(RuntimeException|LinkageError unavailable){return false;}
        finally{cleaning=false;}
    }
    private boolean beginNative(){
        if(retireRequested||ACTIVE.get()!=this||!HuntControlSlots.beginEffect(control))return false;
        writing=true;
        return true;
    }
    private void endNative(){
        writing=false;
        HuntControlSlots.endEffect(control);
        if(retireRequested)retire();
    }
    private static boolean valid(Lease l,int tick){
        return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.optIn()!=null&&l.session()!=null&&l.nativeSpecimen()!=null
            &&ARCHIVE.equals(l.archive())&&REGION.equals(l.region())&&l.realm()==1&&l.playerLevel()>=3&&l.playerLevel()<=10
            &&l.generation()>0&&tick>=0&&l.expires()>tick&&l.expires()-(long)tick<=240;
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private boolean current(int tick){
        if(checking||retireRequested||(control!=null&&!HuntControlSlots.current(control)))return false;
        checking=true;
        try{
            if(!runtime(server,world)||channel.get(handler)!=transport||!securePlayer(server,world,actor,handler,transport,lease.session())
                ||!original(world,abra)||abra.getPokemon()!=lease.nativeSpecimen()||!valid(lease,tick))return false;
            var audit=authority.current(server,world,actor,abra,tick);
            return lease.same(audit)&&server.method_3780()==tick&&!retireRequested
                &&actorId.equals(actor.method_5667())&&entityId.equals(abra.method_5667())&&pokemonId.equals(abra.getPokemon().getUuid())
                &&original(world,abra)&&channel.get(handler)==transport
                &&securePlayer(server,world,actor,handler,transport,lease.session())&&exactRefugeLoaded(world);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return false;}
        finally{checking=false;}
    }
    private static boolean runtime(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        return cfg.field_16813&&cfg.field_39018&&cfg.field_16805&&!cfg.field_16818&&!cfg.field_16819&&!cfg.field_16806
            &&!cfg.field_44985&&"127.0.0.1".equals(cfg.field_16829)&&"127.0.0.1".equals(s.method_3819())
            &&"ORIGINS-Private-Rehearsal".equals(cfg.field_16820)&&s.method_3760().method_14614();
    }
    private static boolean securePlayer(MinecraftServer s,class_3218 w,class_3222 a,class_3244 h,class_2535 c,class_7822 signed){
        if(h==null||c==null||signed==null||signed.method_51466()||!id(signed.comp_1085())||a.field_13987!=h
            ||h.method_32311()!=a||a.method_45163()!=signed||a.method_37908()!=w||a.method_31481()||!a.method_5805()
            ||a.field_13974.method_14257()!=class_1934.field_9216||PlayerExtensionsKt.isInBattle(a)
            ||!c.method_10758()||!c.method_10771()||c.method_10756())return false;
        var profile=a.method_7334();var mgr=s.method_3760();var peer=c.method_10755();
        return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a
            &&mgr.method_14587(profile)&&!mgr.method_14569(profile)
            &&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
    }
    private static boolean original(class_3218 w,PokemonEntity abra){
        var p=abra.getPokemon();
        return abra.method_37908()==w&&w.method_14190(abra.method_5667())==abra&&!abra.method_31481()&&abra.method_5805()
            &&abra.getBattleId()==null&&!abra.isBattling()&&!abra.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==3
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()
            &&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:abra".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    private static boolean versions(){
        return mod("minecraft","1.21.1")&&mod("fabricloader","0.20.1")
            &&mod("fabric-api","0.116.19+1.21.1")&&mod("cobblemon","1.8.4+1.21.1");
    }
    private static boolean mod(String id,String pinned){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->pinned.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static Point pt(net.minecraft.class_1297 e){return new Point(e.method_23317(),e.method_23318(),e.method_23321());}
    private boolean contact(){
        return AbraSpaceDecision.contact(pt(actor),pt(abra))&&actor.method_24828()&&abra.method_24828()
            &&abra.method_5968()==null&&actor.method_6057(abra)&&abra.method_6057(actor);
    }
    private static boolean exactRefugeLoaded(class_3218 w){
        for(var p:ROUTE)if(!tread(w,p))return false;
        return true;
    }
    private static boolean tread(class_3218 w,Cell p){
        int x=p.x(),z=p.z();
        if(!ROUTE.contains(p)||!w.method_8398().method_12123(x>>4,z>>4))return false;
        var floor=w.method_8320(new class_2338(x,Y-1,z)).method_26204();
        if(!p.material().equals(class_7923.field_41175.method_10221(floor).toString()))return false;
        for(int y=Y;y<Y+3;y++)if(!w.method_8320(new class_2338(x,y,z)).method_26215())return false;
        return true;
    }
    private boolean safe(Cell from,Cell to,Point player,Point actorPos,boolean starting){
        if(!tread(world,from)||!tread(world,to)||ROUTE.indexOf(to)!=ROUTE.indexOf(from)+1
            ||!away(player,actorPos,to,starting))return false;
        // Actual Abra collision envelope must fit entirely on these two freshly confirmed cells,
        // even while between nodes. Check space for other living entities along the moving body.
        double x0=Math.min(from.x(),to.x()),x1=Math.max(from.x(),to.x())+1;
        double z0=Math.min(from.z(),to.z()),z1=Math.max(from.z(),to.z())+1;
        var b=abra.method_5829();
        double halfX=(b.field_1320-b.field_1323)/2,halfZ=(b.field_1324-b.field_1321)/2,height=b.field_1325-b.field_1322;
        if(!Double.isFinite(halfX+halfZ+height)||halfX<=0||halfZ<=0||height<=0||halfX>.501||halfZ>.501||height>1.201
            ||b.field_1323<x0||b.field_1320>x1||b.field_1321<z0||b.field_1324>z1
            ||b.field_1322<Y-.15||b.field_1325>Y+3)return false;
        var volume=new class_238(x0-.4,Y-.15,z0-.4,x1+.4,Y+2.4,z1+.4);
        if(!world.method_8333(abra,volume,e->e instanceof class_1309&&e.method_5805()).isEmpty())return false;
        for(var p:world.method_18456()){
            if(!p.method_5805())continue;
            double xx=Math.max(x0,Math.min(x1,p.method_23317())),zz=Math.max(z0,Math.min(z1,p.method_23321()));
            if(Math.abs(p.method_23318()-Y)<3&&Math.hypot(p.method_23317()-xx,p.method_23321()-zz)<3)return false;
        }
        return true;
    }
    private static class_9 node(Cell p){
        var v=new class_9(p.x(),Y,p.z());
        v.field_41=class_7.field_12; // pinned WALKABLE, not potential flight or lava.
        return v;
    }
    void tick(){
        if(!server.method_18854()||checking)return;
        if(retireRequested){retire();return;}
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            boolean seen=contact();
            var action=state.sample(new Frame(now,pt(actor),pt(abra),actor.method_5624(),actor.method_5715(),seen));
            if(action==Action.RETIRE){close();return;}
            var nav=abra.getNavigation();
            if(flight!=null){
                var own=flight;var path=nav.method_6345();
                if(path!=own.path()||nav.method_6357()){
                    flight=null;
                    if((path!=null&&path!=own.path())||!nav.method_6357()||ROUTE.indexOf(own.start())!=expectedIndex
                        ||index(pt(abra))!=ROUTE.indexOf(own.end())||!abra.method_24828()){close();return;}
                    if(++expectedIndex==ROUTE.size()-1)close();
                    return;
                }
                if(!seen||now-(long)own.startTick()>13||!safe(own.start(),own.end(),pt(actor),pt(abra),false))close();
                return;
            }
            if(action!=Action.WITHDRAW||!seen)return;
            var old=pt(abra);var at=pt(actor);int i=index(old);
            if(i!=expectedIndex||i<0||i==ROUTE.size()-1||nav.method_6345()!=null||!nav.method_6357()||nav.method_6355()!=null){
                close();return;
            }
            var from=ROUTE.get(i);var to=ROUTE.get(i+1);
            if(!safe(from,to,at,old,true)||!current(now)||retireRequested||ACTIVE.get()!=this
                ||!old.equals(pt(abra))||!at.equals(pt(actor))||!contact()||!safe(from,to,at,old,true)
                ||nav.method_6345()!=null||!nav.method_6357()||nav.method_6355()!=null){close();return;}
            var path=new class_11(new ArrayList<>(List.of(node(from),node(to))),new class_2338(to.x(),Y,to.z()),true);
            if(!beginNative())return;
            try{
                if(!HuntControlSlots.current(control)||retireRequested)return;
                flight=new Flight(path,from,to,now);
                boolean requested=nav.method_6334(path,.6);
                if(nav.method_6345()!=path){flight=null;close();}
                else if(!requested)close();
            }finally{endNative();}
        }catch(RuntimeException|LinkageError unavailable){close();}
    }
}
