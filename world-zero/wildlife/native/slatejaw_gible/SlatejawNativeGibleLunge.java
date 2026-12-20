package origins.slatejaw.gible;

import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.net.messages.client.animation.PlayPosableAnimationPacket;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_7;
import net.minecraft.class_9;
import net.minecraft.class_11;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_238;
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
import static origins.slatejaw.gible.SlatejawLungeWindow.*;

/** Optional aggressive territory pressure, not a combat target, direct damage, spawn, or alpha approval. */
final class SlatejawNativeGibleLunge {
    private static final String ARCHIVE="48c6cbc99f51719dfe7cdc925bd9f427a3eff35fae3c6729f620f0d8fa8ced25";
    private static final String REGION="31ed1ae9ca93db8018682e0950bf4673455b567f643afc91c5cbe759fe4b5a0f";
    private static final AtomicReference<SlatejawNativeGibleLunge> ACTIVE=new AtomicReference<>();
    private static long generation;
    private static boolean preparing;
    record Lease(UUID deployment,UUID retainedWorld,UUID encounter,Object independentlyApprovedOptIn,
                 class_7822 session,Pokemon original,String archive,String region,int realm,int level,long serial,int until){
        boolean same(Lease x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)&&encounter.equals(x.encounter)
                &&independentlyApprovedOptIn==x.independentlyApprovedOptIn&&session==x.session&&original==x.original
                &&archive.equals(x.archive)&&region.equals(x.region)&&realm==x.realm&&level==x.level&&serial==x.serial&&until==x.until;
        }
    }
    @FunctionalInterface interface PrivateCandidateHost {
        /** Must separately approve F072's exact retained fragment/deployment and issued Moltres account,
         * opt-in, real unowned native managed original, and exclusive ownership. There is no installed host. */
        Lease current(MinecraftServer s,class_3218 w,class_3222 actor,PokemonEntity gible,int tick);
    }
    private record Flight(class_11 path,Cell to,int tick,boolean outbound){}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 player;
    private final PokemonEntity gible;
    private final class_3244 handler;
    private final class_2535 transport;
    private final Field channel;
    private final PrivateCandidateHost host;
    private final Lease lease;
    private final UUID account,body,pokemon;
    private final HuntControlSlots.Ticket slot;
    private final SlatejawLungeWindow window=new SlatejawLungeWindow();
    private boolean checking,writing,cleaning;
    private volatile boolean closing;
    private Flight flight;
    private int lastMovementCheck=-1;
    private SlatejawNativeGibleLunge(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity g,Field f,
            class_2535 c,PrivateCandidateHost h,Lease l,HuntControlSlots.Ticket control){
        server=s;world=w;player=a;gible=g;channel=f;transport=c;host=h;lease=l;slot=control;handler=a.field_13987;
        account=a.method_5667();body=g.method_5667();pokemon=l.original().getUuid();
    }
    static synchronized SlatejawNativeGibleLunge arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity g,PrivateCandidateHost h){
        if(!requested||s==null||w==null||a==null||g==null||h==null||!s.method_18854()||ACTIVE.get()!=null||preparing)return null;
        preparing=true;
        try{
            if(!runtime(s,w)||!versions()||a.field_13987==null||!original(w,g)||!at(g,DEN)||!terrain(w))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            if(!securePlayer(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int now=s.method_3780();
            var l=h.current(s,w,a,g,now);
            if(!valid(l,now)||l.serial()<=generation||l.session()!=a.method_45163()||l.original()!=g.getPokemon())return null;
            var control=HuntControlSlots.reserve(HuntControlSlots.Kind.SLATEJAW_GIBLE,new HuntControlSlots.Scope(
                s,w,a,a.field_13987,l.session(),g,l.original(),l.deployment(),a.method_5667(),g.method_5667(),l.original().getUuid()));
            if(control==null)return null;
            var self=new SlatejawNativeGibleLunge(s,w,a,g,f,c,h,l,control);
            boolean committed=false;
            try{
                committed=self.current(now)&&ACTIVE.compareAndSet(null,self);
                if(committed)generation=l.serial();
                return committed?self:null;
            }finally{if(!committed)HuntControlSlots.finishRelease(control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean valid(Lease l,int t){
        return l!=null&&id(l.deployment())&&id(l.retainedWorld())&&id(l.encounter())&&l.independentlyApprovedOptIn()!=null
            &&l.session()!=null&&l.original()!=null&&ARCHIVE.equals(l.archive())&&REGION.equals(l.region())
            &&l.realm()==3&&l.level()>=8&&l.level()<=10&&l.serial()>0&&t>=0&&l.until()>t&&l.until()-(long)t<=240;
    }
    private boolean nativeBinding(int t)throws ReflectiveOperationException{
        return !closing&&server.method_3780()==t&&HuntControlSlots.current(slot)&&runtime(server,world)
            &&channel.get(handler)==transport&&securePlayer(server,world,player,handler,transport,lease.session())
            &&account.equals(player.method_5667())&&original(world,gible)&&lease.original()==gible.getPokemon()
            &&body.equals(gible.method_5667())&&pokemon.equals(gible.getPokemon().getUuid())&&valid(lease,t)&&terrain(world);
    }
    private boolean current(int t)throws ReflectiveOperationException{
        if(checking||closing)return false;
        checking=true;
        try{return nativeBinding(t)&&lease.same(host.current(server,world,player,gible,t))&&nativeBinding(t);}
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
    private static boolean original(class_3218 w,PokemonEntity g){
        var p=g.getPokemon();
        return g.method_37908()==w&&w.method_14190(g.method_5667())==g&&!g.method_31481()&&g.method_5805()
            &&g.getBattleId()==null&&!g.isBattling()&&!g.isBattleClone()&&p!=null&&!p.isBattleClone()
            &&p.getCurrentHealth()>0&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null
            &&p.getOriginalTrainerType()==OriginalTrainerType.NONE&&p.isUncatchable()&&p.getLevel()==8
            &&p.getSpecies()!=null&&p.getForm()==p.getSpecies().getStandardForm()&&p.getSpecies().getResourceIdentifier()!=null
            &&PokemonSpecies.getByIdentifier(p.getSpecies().getResourceIdentifier())==p.getSpecies()
            &&"cobblemon:gible".equals(p.getSpecies().getResourceIdentifier().toString());
    }
    private static boolean versions(){
        return release("minecraft","1.21.1")&&release("fabricloader","0.20.1")
            &&release("fabric-api","0.116.19+1.21.1")&&release("cobblemon","1.8.4+1.21.1");
    }
    private static boolean release(String id,String name){
        return FabricLoader.getInstance().getModContainer(id).map(m->name.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean tread(class_3218 w,int x,int y,int z,String floor){
        if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        var b=w.method_8320(new class_2338(x,y-1,z)).method_26204();
        if(!floor.equals(class_7923.field_41175.method_10221(b).toString()))return false;
        for(int i=0;i<3;i++)if(!w.method_8320(new class_2338(x,y+i,z)).method_26215())return false;
        return true;
    }
    private static boolean terrain(class_3218 w){
        return tread(w,DEN.x(),Y,DEN.z(),"minecraft:tuff")&&tread(w,SILL.x(),Y,SILL.z(),"minecraft:tuff")
            &&tread(w,-772,134,2291,"minecraft:tuff");
    }
    private static boolean at(PokemonEntity g,Cell c){
        return g.method_24828()&&centered(g.method_23317(),g.method_23318(),g.method_23321(),c);
    }
    private boolean contact(){
        return player.method_24828()&&gible.method_24828()&&gible.method_5968()==null
            &&approach(player.method_23317(),player.method_23318(),player.method_23321())
            &&player.method_6057(gible)&&gible.method_6057(player);
    }
    private boolean safe(){
        var box=gible.method_5829();
        if(!gible.method_24828()||gible.method_5968()!=null||!terrain(world)
            ||box.field_1323< -775||box.field_1320> -773||box.field_1321<2289||box.field_1324>2290
            ||box.field_1322<132.9||box.field_1322>133.1||box.field_1325>134.1
            ||box.field_1320-box.field_1323>.951||box.field_1324-box.field_1321>.951)return false;
        var volume=new class_238(-775.35,132.8,2288.65,-772.65,135.1,2290.35);
        if(!world.method_8333(gible,volume,e->e instanceof class_1309&&e.method_5805()).isEmpty())return false;
        for(var p:world.method_18456()){
            if(!p.method_5805())continue;
            double x=p.method_23317(),z=p.method_23321();
            double dx=x-Math.clamp(x,-775.,-773.),dz=z-Math.clamp(z,2289.,2290.);
            if(Math.abs(p.method_23318()-Y)<3&&Math.hypot(dx,dz)<1.65)return false;
        }
        return true;
    }
    private static class_9 node(Cell p){
        var n=new class_9(p.x(),Y,p.z());
        n.field_41=class_7.field_12;
        return n;
    }
    private boolean stop(){
        var old=flight;
        if(old==null)return true;
        if(cleaning)return false;
        cleaning=true;
        try{
            if(!original(world,gible)||gible.getPokemon()!=lease.original()){flight=null;return true;}
            var nav=gible.getNavigation();
            if(nav.method_6345()==old.path())nav.method_6340();
            if(nav.method_6345()==old.path()&&!nav.method_6357())return false;
            flight=null;return true;
        }catch(RuntimeException|LinkageError unavailable){return false;}
        finally{cleaning=false;}
    }
    void close(){
        closing=true;
        HuntControlSlots.markClosing(slot);
        if(server.method_18854()&&!writing&&!cleaning&&stop()&&ACTIVE.compareAndSet(this,null))HuntControlSlots.finishRelease(slot);
    }
    /** Explicit private supervisor end/start world tick entries, no automatic event bank. */
    void beforeWorldMovement(class_3218 actualWorld){
        if(actualWorld!=world||!server.method_18854()||flight==null)return;
        if(closing){close();return;}
        try{
            int t=server.method_3780();
            var f=flight;
            if(t==lastMovementCheck)return;
            boolean contiguous=t-(long)lastMovementCheck==1;
            lastMovementCheck=t;
            if(!current(t)){close();return;}
            var nav=gible.getNavigation();
            if(nav.method_6345()!=f.path()){
                var settled=nav.method_6345()==null&&nav.method_6357()&&nav.method_6355()==null&&at(gible,f.to());
                flight=null;window.completed(f.outbound(),settled);return;
            }
            if(!contiguous||t-(long)f.tick()>12||!safe()||(f.outbound()&&!contact())||(!f.outbound()&&contact())||nav.method_6357()){
                var arrived=at(gible,f.to());
                if(!stop()){close();return;}
                window.completed(f.outbound(),arrived);
            }
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
    void endWorldTick(class_3218 actualWorld){
        if(actualWorld!=world||!server.method_18854()||ACTIVE.get()!=this||checking||writing)return;
        if(closing){close();return;}
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            if(flight!=null)return;
            var nav=gible.getNavigation();
            if(!nav.method_6357()||nav.method_6345()!=null||nav.method_6355()!=null||gible.method_5968()!=null){window.abort();return;}
            boolean near=contact();
            var move=window.tick(now,near,at(gible,DEN),at(gible,SILL));
            if(move==Decision.NONE)return;
            if(!current(now)||!safe()||!HuntControlSlots.beginEffect(slot)){window.abort();return;}
            writing=true;
            try{
                if(!nativeBinding(now)||!safe()||nav.method_6345()!=null||!nav.method_6357()){window.abort();return;}
                if(move==Decision.WARNING){
                    if(!contact()||!PlayerLookup.tracking(gible).stream().anyMatch(p->p==player)){window.abort();return;}
                    new PlayPosableAnimationPacket(gible.method_5628(),Set.of("cry"),List.of()).sendToPlayer(player);
                    return;
                }
                boolean outbound=move==Decision.LUNGE;
                if(outbound!=contact()||(outbound&&!PlayerLookup.tracking(gible).stream().anyMatch(p->p==player))||!at(gible,outbound?DEN:SILL)){window.abort();return;}
                Cell from=outbound?DEN:SILL,to=outbound?SILL:DEN;
                var path=new class_11(new ArrayList<>(List.of(node(from),node(to))),new class_2338(to.x(),Y,to.z()),true);
                flight=new Flight(path,to,now,outbound);
                lastMovementCheck=now;
                boolean launched=nav.method_6334(path,outbound?.85:.57);
                if(nav.method_6345()!=path){flight=null;window.completed(outbound,false);}
                else if(!launched){if(!stop())close();window.completed(outbound,false);}
            }finally{
                writing=false;
                HuntControlSlots.endEffect(slot);
                if(closing)close();
            }
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
}
