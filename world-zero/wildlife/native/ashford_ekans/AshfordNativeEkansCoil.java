package origins.ashford.ekans;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1282;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2535;
import net.minecraft.class_2767;
import net.minecraft.class_2960;
import net.minecraft.class_3414;
import net.minecraft.class_3419;
import net.minecraft.class_6880;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_7923;
import net.minecraft.class_8111;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;

/** Optional F070 coil reaction, not an attack, damage, spawn, loot or installed host. */
final class AshfordNativeEkansCoil {
    private static final String ARCHIVE="7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95";
    private static final String REGION="37dcc78dbad22e8ee34700a9a878968706077bc3e2885a3f5f97fcfa481aab9b";
    private static final int VENOM_TICKS=26;
    private static final AtomicReference<AshfordNativeEkansCoil> ACTIVE=new AtomicReference<>();
    enum Hooks { NEW,BANK,POISONED }
    private static Hooks hooks=Hooks.NEW;
    private static long serial;
    private static boolean preparing;
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object reviewedOptIn,
                class_7822 session,Pokemon original,String archive,String region,int realm,int level,long generation,int until){
        boolean same(Lease x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)&&encounter.equals(x.encounter)
                &&reviewedOptIn==x.reviewedOptIn&&session==x.session&&original==x.original&&archive.equals(x.archive)
                &&region.equals(x.region)&&realm==x.realm&&level==x.level&&generation==x.generation&&until==x.until;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Separately reviewed exact Moltres deployment, managed original, issued current profile and explicit coil opt-in. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,int tick);
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final PokemonEntity ekans;
    private final class_3244 handler;
    private final class_2535 transport;
    private final Field channel;
    private final PrivateHost host;
    private final Lease lease;
    private final HuntControlSlots.Ticket slot;
    private final UUID account,body,pokemon;
    private final EkansCoilWindow state=new EkansCoilWindow();
    private boolean checking,writing;
    private volatile boolean closed;
    private AshfordNativeEkansCoil(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity l,Field field,
            class_2535 c,PrivateHost h,Lease scope,HuntControlSlots.Ticket exclusive){
        server=s;world=w;actor=a;ekans=l;handler=a.field_13987;transport=c;channel=field;host=h;lease=scope;slot=exclusive;
        account=a.method_5667();body=l.method_5667();pokemon=scope.original().getUuid();
    }
    static synchronized AshfordNativeEkansCoil arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity l,PrivateHost h){
        if(!requested||s==null||w==null||a==null||l==null||h==null||!s.method_18854()||ACTIVE.get()!=null
            ||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||a.field_13987==null||!original(w,l)||!terrain(w)||!bed(l))return null;
            var field=class_8609.class.getDeclaredField("field_45013");
            if(field.getType()!=class_2535.class||!field.trySetAccessible())return null;
            var c=(class_2535)field.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int tick=s.method_3780();
            var lease=h.current(s,w,a,l,tick);
            if(!valid(lease,tick)||lease.generation()<=serial||lease.session()!=a.method_45163()||lease.original()!=l.getPokemon())return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.ASHFORD_EKANS,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,lease.session(),l,lease.original(),lease.deployment(),a.method_5667(),l.method_5667(),lease.original().getUuid()));
            if(control==null)return null;
            var self=new AshfordNativeEkansCoil(s,w,a,l,field,c,h,lease,control);
            boolean committed=false;
            try{
                if(!self.current(tick))return null;
                serial=lease.generation();
                if(hooks==Hooks.NEW){hooks=Hooks.POISONED;register();hooks=Hooks.BANK;}
                committed=self.current(tick)&&ACTIVE.compareAndSet(null,self);
                return committed?self:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static void register(){
        ServerLivingEntityEvents.ALLOW_DAMAGE.register(AshfordNativeEkansCoil::before);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(AshfordNativeEkansCoil::after);
        ServerLivingEntityEvents.AFTER_DEATH.register((e,s)->endOnEntity(e));
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var self=ACTIVE.get();if(self!=null&&w==self.world&&(e==self.ekans||e==self.actor))self.close();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var self=ACTIVE.get();if(self!=null&&s==self.server&&h==self.handler)self.close();
        });
        ServerTickEvents.END_WORLD_TICK.register(w->{
            var self=ACTIVE.get();if(self!=null&&w==self.world&&self.server.method_18854())self.tick();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var self=ACTIVE.get();if(self!=null&&s==self.server)self.close();
        });
    }
    private static void endOnEntity(class_1309 e){
        var a=ACTIVE.get();if(a!=null&&(e==a.actor||e==a.ekans))a.close();
    }
    void close(){
        closed=true;
        HuntControlSlots.markClosing(slot);
        ACTIVE.compareAndSet(this,null);
        HuntControlSlots.finishRelease(slot); // no lingering path to stop and no status removal
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean valid(Lease l,int t){
        return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.reviewedOptIn()!=null&&l.session()!=null
            &&l.original()!=null&&ARCHIVE.equals(l.archive())&&REGION.equals(l.region())&&l.realm()==3&&l.level()>=2&&l.level()<=3
            &&l.generation()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;
    }
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closed&&HuntControlSlots.current(slot)&&server.method_3780()==t&&runtime(server,world)&&channel.get(handler)==transport
            &&securePlayer(server,world,actor,handler,transport,lease.session())&&account.equals(actor.method_5667())
            &&original(world,ekans)&&lease.original()==ekans.getPokemon()&&body.equals(ekans.method_5667())
            &&pokemon.equals(ekans.getPokemon().getUuid())&&valid(lease,t)&&terrain(world);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(closed||checking)return false;
        checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,actor,ekans,t))&&nativeBinding(t);}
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
    private static boolean original(class_3218 w,PokemonEntity l){
        var p=l.getPokemon();
        return l.method_37908()==w&&w.method_14190(l.method_5667())==l&&!l.method_31481()&&l.method_5805()
            &&l.getBattleId()==null&&!l.isBattling()&&!l.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==3
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:ekans".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    private static boolean versions(){
        return release("minecraft","1.21.1")&&release("fabricloader","0.20.1")
            &&release("fabric-api","0.116.19+1.21.1")&&release("cobblemon","1.8.4+1.21.1");
    }
    private static boolean release(String id,String v){
        return FabricLoader.getInstance().getModContainer(id).map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean tread(class_3218 w,int x,int y,int z,String requiredFloor){
        if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        var b=w.method_8320(new class_2338(x,y-1,z)).method_26204();
        var floor=class_7923.field_41175.method_10221(b).toString();
        if(!requiredFloor.equals(floor))return false;
        for(int i=0;i<3;i++)if(!w.method_8320(new class_2338(x,y+i,z)).method_26215())return false;
        return true;
    }
    // Exact restored old wash contact-to-stand path. Retreat starts with
    // the first uphill, outside-footprint tread at (-1550,91,746).
    private static final int[][] COURSE={{-1552,89,745},{-1551,89,745},{-1550,90,745},{-1550,91,746},
        {-1549,92,746},{-1549,92,745},{-1549,92,744},{-1549,92,743}};
    private static final int[][] NORTH={{-1549,92,743},{-1549,92,742},{-1549,93,741},{-1548,94,741},{-1548,95,740},{-1548,96,739},{-1548,96,738},{-1548,96,737},{-1548,96,736},{-1548,96,735},{-1548,97,734},{-1547,98,734},{-1547,98,733},{-1547,98,732},{-1547,98,731},{-1547,99,730},{-1546,100,730},{-1546,100,729},{-1546,100,728},{-1546,100,727},{-1546,100,726},{-1546,101,725},{-1546,101,724},{-1546,101,723},{-1546,102,722},{-1545,103,722},{-1544,104,722},{-1543,104,722},{-1542,104,722},{-1541,104,722}};
    private static final int[][] SOUTH={{-1549,92,743},{-1549,92,744},{-1549,92,745},{-1549,92,746},{-1549,92,747},{-1549,93,748},{-1548,94,748},{-1548,94,749},{-1548,94,750},{-1548,94,751},{-1548,94,752},{-1548,94,753},{-1548,94,754},{-1548,95,755},{-1547,96,755},{-1547,96,754},{-1547,96,753},{-1547,96,752},{-1547,96,751},{-1546,97,751},{-1546,98,752},{-1545,99,752},{-1544,100,752},{-1543,101,752},{-1542,101,752},{-1541,101,752},{-1540,101,752}};
    private static boolean terrain(class_3218 w){
        for(var q:COURSE)if(!tread(w,q[0],q[1],q[2],"minecraft:terracotta"))return false;
        for(int x=-1553;x<=-1551;x++)for(int z=744;z<=746;z++)if(!tread(w,x,89,z,"minecraft:terracotta"))return false;
        for(int i=0;i<NORTH.length;i++){var q=NORTH[i];
            if(!tread(w,q[0],q[1],q[2],i<NORTH.length-2?"minecraft:terracotta":"minecraft:andesite"))return false;}
        for(int i=0;i<SOUTH.length;i++){var q=SOUTH[i];
            if(!tread(w,q[0],q[1],q[2],i<SOUTH.length-2?"minecraft:terracotta":"minecraft:polished_tuff"))return false;}
        return true;
    }
    private static boolean bed(PokemonEntity l){
        return l.method_24828()&&EkansCoilWindow.bed(l.method_23317(),l.method_23318(),l.method_23321());
    }
    private boolean exposed(){
        return bed(ekans)&&actor.method_24828()&&ekans.method_5968()==null
            &&EkansCoilWindow.contact(actor.method_23317(),actor.method_23318(),actor.method_23321())
            &&actor.method_6057(ekans)&&ekans.method_6057(actor)
            &&PlayerLookup.tracking(ekans).stream().anyMatch(x->x==actor)
            &&world.method_18456().stream().noneMatch(x->x!=actor&&EkansCoilWindow.near(x.method_23317(),x.method_23318(),x.method_23321()));
    }
    private boolean direct(class_1282 source){
        return source!=null&&source.method_49708(class_8111.field_42320)&&source.method_5526()==actor&&source.method_5529()==actor;
    }
    private static boolean before(class_1309 victim,class_1282 source,float incoming){
        var a=ACTIVE.get();
        if(a!=null&&a.ekans==victim&&a.server.method_18854()){
            if(a.checking||a.writing){a.state.abort();return true;}
            try{
                int t=a.server.method_3780();
                float initial=victim.method_6032();
                a.state.before(t,source,initial,incoming,a.current(t)&&a.direct(source)&&a.exposed()
                    &&Float.floatToIntBits(initial)==Float.floatToIntBits(victim.method_6032()));
            }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){a.close();}
        }
        return true; // this candidate never cancels or changes the original attack
    }
    private static void after(class_1309 victim,class_1282 source,float base,float dealt,boolean blocked){
        var a=ACTIVE.get();
        if(a==null||a.ekans!=victim||!a.server.method_18854())return;
        if(a.checking||a.writing){a.state.abort();return;}
        try{
            int t=a.server.method_3780();
            float remaining=victim.method_6032();
            a.state.after(t,source,remaining,base,dealt,blocked,a.current(t)&&a.direct(source)&&a.exposed()
                &&Float.floatToIntBits(remaining)==Float.floatToIntBits(victim.method_6032()));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){a.close();}
    }
    private void tick(){
        if(checking||writing||closed)return;
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            var step=state.worldTick(now,exposed());
            if(step==EkansCoilWindow.Intent.NONE){if(state.finished())close();return;}
            if(!exposed()||!HuntControlSlots.beginEffect(slot)){state.abort();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!exposed()){state.abort();return;}
                if(step==EkansCoilWindow.Intent.WARN){
                    handler.method_14364(new class_2767(class_6880.method_40223(class_3414.method_47908(
                        class_2960.method_60655("cobblemon","pokemon.ekans.cry"))),class_3419.field_15254,
                        ekans.method_23317(),ekans.method_23318()+.55,ekans.method_23321(),.65f,1f,0L));
                    return;
                }
                if(!actor.method_6059(class_1294.field_5899)){
                    boolean accepted=actor.method_37222(new class_1293(class_1294.field_5899,VENOM_TICKS,0,false,true,true),ekans);
                    var live=actor.method_6112(class_1294.field_5899);
                    if(!accepted||live==null||live.method_5584()!=0||live.method_5578()!=VENOM_TICKS)close();
                }
                close();
            }finally{
                writing=false;
                HuntControlSlots.endEffect(slot);
            }
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
