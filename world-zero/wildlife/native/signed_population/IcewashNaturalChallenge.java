package origins.population.signed;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleTypes;
import com.cobblemon.mod.common.battles.SuccessfulBattleStart;
import com.cobblemon.mod.common.battles.actor.PlayerBattleActor;
import com.cobblemon.mod.common.battles.actor.PokemonBattleActor;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.util.PlayerExtensionsKt;
import java.lang.reflect.Field;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7822;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;
import origins.hunt.control.HuntControlSlots;

/** Opaque observation of the native accepted battle; not an active/terminal battle or reward authority. */
public final class IcewashNaturalChallenge implements AutoCloseable {
    private static final AtomicReference<IcewashNaturalChallenge> ACTIVE=new AtomicReference<>();
    private static final SignedPopulationSite SITE=SignedPopulationSite.ICEWASH_F008;
    private static long lastGeneration;
    private static boolean preparing;
    private enum Hooks { NEW, INSTALLED, POISONED }
    private static Hooks hooks=Hooks.NEW;
    record Seat(UUID deployment,UUID retainedWorld,UUID encounter,Object optIn,class_7822 signed,Pokemon original,
                IcewashBoundSpecimen binding,int realm,int level,long generation,int expires) {
        boolean same(Seat x){
            return x!=null&&deployment.equals(x.deployment)&&retainedWorld.equals(x.retainedWorld)
                &&encounter.equals(x.encounter)&&optIn==x.optIn&&signed==x.signed&&original==x.original&&binding==x.binding
                &&realm==x.realm&&level==x.level&&generation==x.generation&&expires==x.expires;
        }
    }
    @FunctionalInterface interface PrivateHost {
        /** Independently approved Calving deployment/world, exact durable original and current issued,
         * explicitly opted-in authenticated Articuno profile. No automatic opt-in or I/O in callback. */
        Seat current(MinecraftServer server,class_3218 world,class_3222 actor,PokemonEntity specimen,int tick);
        default boolean approvedComposedMap(MinecraftServer server,class_3218 world,class_3222 actor,
                PokemonEntity specimen,Seat exact,String archive,String localPin,int tick){return false;}
        default boolean approvedCommercialMap(MinecraftServer server,class_3218 world,class_3222 actor,
                PokemonEntity specimen,Seat exact,String archive,String localPin,int tick){return false;}
        default boolean approvedCurrentMap(MinecraftServer server,class_3218 world,class_3222 actor,
                PokemonEntity specimen,Seat exact,String archive,String localPin,int tick){return false;}
    }
    static final class Started {
        private final PokemonBattle battle;
        private final UUID deployment,retainedWorld,encounter,account,entity,specimen,selected,battleIdentity;
        private final int tick;
        private final boolean laterMap,currentMap,commercialMap;
        private final long boundSavedTick;
        private volatile boolean delivered;
        private Started(PokemonBattle b,IcewashNaturalChallenge a,UUID party,int t){
            battle=b;battleIdentity=b.getBattleId();deployment=a.lease.deployment();retainedWorld=a.lease.retainedWorld();
            encounter=a.lease.encounter();account=a.actor.method_5667();entity=a.target.method_5667();
            specimen=a.lease.original().getUuid();selected=party;tick=t;laterMap=a.lease.binding().laterMap();
            currentMap=a.lease.binding().currentMap();commercialMap=a.lease.binding().commercialMap();boundSavedTick=a.lease.binding().boundSavedTick();
        }
        UUID battleId(){return battleIdentity;}
        UUID deployment(){return deployment;}
        UUID retainedWorld(){return retainedWorld;}
        UUID encounter(){return encounter;}
        UUID account(){return account;}
        UUID entity(){return entity;}
        UUID specimen(){return specimen;}
        UUID selected(){return selected;}
        int tick(){return tick;}
        boolean laterMap(){return laterMap;}
        boolean commercialMap(){return commercialMap;}
        boolean currentMap(){return currentMap;}
        /** Exact real accepted native start identity only; never terminal victory or reward. */
        SignedPopulationBoundDefeat.Claim currentDefeatClaim(){
            if(!currentMap||commercialMap||!delivered)return null;
            var claim=new SignedPopulationBoundDefeat.Claim(deployment,retainedWorld,entity,specimen,encounter,account,battleId(),boundSavedTick);
            return claim.valid()?claim:null;
        }
        SignedPopulationBoundDefeat.Claim commercialDefeatClaim(){
            if(!commercialMap||currentMap||laterMap||!delivered)return null;
            var claim=new SignedPopulationBoundDefeat.Claim(deployment,retainedWorld,entity,specimen,encounter,account,battleId(),boundSavedTick);
            return claim.valid()?claim:null;
        }
        boolean sameCommercialNativeBattle(Object b){return commercialMap&&delivered&&battle==b&&b!=null;}
        boolean sameNativeBattle(PokemonBattle b){return battle==b;}
    }
    private record NativeStart(PokemonBattle battle,PlayerBattleActor player,PokemonBattleActor wild,
                BattlePokemon lead,BattlePokemon wildMember,Pokemon selected){
        boolean same(NativeStart x){
            return x!=null&&battle==x.battle&&player==x.player&&wild==x.wild
                &&lead==x.lead&&wildMember==x.wildMember&&selected==x.selected;
        }
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 actor;
    private final PokemonEntity target;
    private final Field channelField;
    private final class_2535 channel;
    private final class_3244 handler;
    private final PrivateHost host;
    private final Seat lease;
    private final HuntControlSlots.Ticket control;
    private boolean reading,observing,spent;
    private volatile boolean closed;
    private Started observed;
    private BattleChallengePacket observedPacket;
    private NativeStart observedRoster;
    private IcewashNaturalChallenge(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity b,Field field,
            class_2535 c,PrivateHost h,Seat p,HuntControlSlots.Ticket slot){
        server=s;world=w;actor=a;target=b;channelField=field;channel=c;handler=a.field_13987;host=h;lease=p;control=slot;
    }
    static synchronized IcewashNaturalChallenge arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity target,PrivateHost h){
        return arm(requested,s,w,a,target,h,false,false,false);
    }
    static synchronized IcewashNaturalChallenge armReviewedLaterMap(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity target,PrivateHost h){
        return arm(requested,s,w,a,target,h,true,false,false);
    }
    static synchronized IcewashNaturalChallenge armReviewedCurrentMap(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity target,PrivateHost h){
        return arm(requested,s,w,a,target,h,false,true,false);
    }
    static synchronized IcewashNaturalChallenge armReviewedCommercialMap(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity target,PrivateHost h){
        return arm(requested,s,w,a,target,h,false,false,true);
    }
    private static IcewashNaturalChallenge arm(boolean requested,MinecraftServer s,class_3218 w,
            class_3222 a,PokemonEntity target,PrivateHost h,boolean laterMap,boolean currentMap,boolean commercialMap){
        if(!requested||s==null||w==null||a==null||target==null||h==null||!s.method_18854()
            ||ACTIVE.get()!=null||preparing||hooks==Hooks.POISONED)return null;
        preparing=true;
        try{
            if(!IcewashNativeBrace.privateWorld(s,w)||!IcewashNativeBrace.pins()||!IcewashNativeBrace.exactLoadedBed(w)
                ||!IcewashNativeBrace.original(w,target)||a.field_13987==null||PlayerExtensionsKt.isInBattle(a))return null;
            var f=class_8609.class.getDeclaredField("field_45013");
            if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;
            var c=(class_2535)f.get(a.field_13987);
            if(!IcewashNativeBrace.validTransport(s,w,a,a.field_13987,c,a.method_45163()))return null;
            int now=s.method_3780();
            var p=h.current(s,w,a,target,now);
            if(!valid(p,w,a,target,now)||p.binding().laterMap()!=laterMap||p.binding().currentMap()!=currentMap||p.binding().commercialMap()!=commercialMap
                ||!mapApproved(h,s,w,a,target,p,now)||p.generation()<=lastGeneration||!IcewashNativeBrace.original(w,target)
                ||s.method_3780()!=now||!IcewashNativeBrace.validTransport(s,w,a,a.field_13987,c,p.signed()))return null;
            var slot=HuntControlSlots.reserve(HuntControlSlots.Kind.ICEWASH_CHALLENGE,
                new HuntControlSlots.Scope(s,w,a,a.field_13987,p.signed(),target,p.original(),
                    p.deployment(),a.method_5667(),target.method_5667(),p.original().getUuid()));
            if(slot==null)return null;
            var self=new IcewashNaturalChallenge(s,w,a,target,f,c,h,p,slot);
            boolean committed=false;
            try{
                if(!self.current(now))return null;
                if(hooks==Hooks.NEW){
                    hooks=Hooks.POISONED;
                    register();
                    hooks=Hooks.INSTALLED;
                }
                if(!self.current(now)||!ACTIVE.compareAndSet(null,self))return null;
                committed=true;
                lastGeneration=p.generation();
                return self;
            }finally{if(!committed)self.close();}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{preparing=false;}
    }
    /** Registered only by an explicitly approved future arm; inert with no ACTIVE. */
    private static void register(){
        ServerTickEvents.END_WORLD_TICK.register(w->{
            var a=ACTIVE.get();if(a!=null&&a.world==w&&a.server.method_18854())a.expire();
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var a=ACTIVE.get();if(a!=null&&a.handler==h&&a.server==s)a.close();
        });
        ServerEntityEvents.ENTITY_UNLOAD.register((e,w)->{
            var a=ACTIVE.get();if(a!=null&&a.world==w&&(e==a.actor||e==a.target))a.close();
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((e,source)->{
            var a=ACTIVE.get();if(a!=null&&(e==a.actor||e==a.target))a.close();
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s->{
            var a=ACTIVE.get();if(a!=null&&a.server==s)a.close();
        });
    }
    private void expire(){
        if(closed||reading||observing)return;
        try{
            int now=server.method_3780();
            if(!current(now)){close();return;}
            if(!spent){
                if(!IcewashChallengeLifetime.mayWait(now,lease.expires(),false,-1,
                    !PlayerExtensionsKt.isInBattle(actor)&&!target.isBattling()&&target.getBattleId()==null))close();
                return;
            }
            var exact=observed;
            if(exact==null||observedPacket==null||observedRoster==null
                ||!IcewashChallengeLifetime.mayWait(now,lease.expires(),true,exact.tick(),
                    observedRoster.same(validate(observedPacket,exact.battle))))close();
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
    }
    private static boolean id(UUID x){return x!=null&&(x.getMostSignificantBits()!=0||x.getLeastSignificantBits()!=0);}
    private static boolean valid(Seat p,class_3218 w,class_3222 a,PokemonEntity b,int tick){
        return p!=null&&id(p.deployment())&&id(p.retainedWorld())&&id(p.encounter())&&p.optIn()!=null
            &&p.signed()!=null&&p.signed()==a.method_45163()&&p.original()!=null&&p.original()==b.getPokemon()
            &&p.binding()!=null&&p.binding().matches(p.deployment(),p.retainedWorld(),b.method_5667(),
                p.original().getUuid(),w.method_8510())&&p.realm()==1&&p.level()>=6&&p.level()<=10
            &&p.generation()>0&&tick>=0&&p.expires()>tick&&p.expires()-(long)tick<=240;
    }
    private static boolean mapApproved(PrivateHost h,MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity target,Seat p,int tick){
        return (!p.binding().laterMap()||h.approvedComposedMap(s,w,a,target,p,SignedPopulationLateMap.ARCHIVE,
                SignedPopulationLateMap.localPin(SITE),tick))
            &&(!p.binding().currentMap()||h.approvedCurrentMap(s,w,a,target,p,SignedPopulationCurrentMap.ARCHIVE,
                SignedPopulationCurrentMap.localPin(SITE),tick))
            &&(!p.binding().commercialMap()||h.approvedCommercialMap(s,w,a,target,p,SignedPopulationCommercialMap.ARCHIVE,SignedPopulationCommercialMap.localPin(SITE),tick));
    }
    private boolean bound(int tick)throws ReflectiveOperationException{
        var original=target.getPokemon();
        return !closed&&HuntControlSlots.current(control)&&server.method_3780()==tick
            &&IcewashNativeBrace.privateWorld(server,world)&&channelField.get(handler)==channel
            &&IcewashNativeBrace.validTransport(server,world,actor,handler,channel,lease.signed())
            &&valid(lease,world,actor,target,tick)&&mapApproved(host,server,world,actor,target,lease,tick)
            &&IcewashNativeBrace.exactLoadedBed(world)
            &&!SITE.legacyPresent(n->world.method_8428().method_1170(n)!=null)
            &&original!=null&&target.method_37908()==world&&world.method_14190(target.method_5667())==target
            &&!target.method_31481()&&target.method_5805()&&!target.isBattleClone()&&!original.isBattleClone()
            &&original.getCurrentHealth()>0&&original.getOwnerUUID()==null&&original.getOriginalTrainer()==null
            &&original.getOriginalTrainerType()==OriginalTrainerType.NONE&&original.getStoreCoordinates().get()==null
            &&original.isUncatchable()&&original.getLevel()==6&&original.getSpecies()!=null
            &&original.getForm()==original.getSpecies().getStandardForm()
            &&SITE.species.equals(original.getSpecies().getResourceIdentifier().toString())
            &&PokemonSpecies.getByIdentifier(original.getSpecies().getResourceIdentifier())==original.getSpecies();
    }
    private boolean current(int tick)throws ReflectiveOperationException{
        if(reading)return false;
        reading=true;
        try{return bound(tick)&&lease.same(host.current(server,world,actor,target,tick))&&bound(tick);}
        finally{reading=false;}
    }
    private boolean exactContact(){
        var box=target.method_5829();
        return actor.method_24828()&&target.method_24828()
            &&IcewashBraceGeometry.body(box.field_1323,box.field_1322,box.field_1321,box.field_1320,box.field_1325,box.field_1324)
            &&IcewashBraceGeometry.contact(actor.method_23317(),actor.method_23318(),actor.method_23321(),
                target.method_23317(),target.method_23318(),target.method_23321())
            &&actor.method_6057(target)&&target.method_6057(actor)
            &&IcewashNativeBrace.dryContactFloor(world,actor);
    }
    private NativeStart validate(BattleChallengePacket packet,PokemonBattle battle){
        if(packet==null||battle==null||packet.getTargetedEntityId()!=target.method_5628()
            ||!exactContact()||!id(battle.getBattleId())||battle.getEnded()||!battle.isPvW()
            ||battle.getFormat()==null||battle.getFormat().getBattleType()!=BattleTypes.INSTANCE.getSINGLES()
            ||BattleRegistry.getBattle(battle.getBattleId())!=battle
            ||BattleRegistry.getBattleByParticipatingPlayer(actor)!=battle||!battle.getBattleId().equals(target.getBattleId())
            ||!id(packet.getSelectedPokemonId()))return null;
        var chosen=PlayerExtensionsKt.party(actor).get(packet.getSelectedPokemonId());
        if(chosen==null||chosen.isBattleClone()||!actor.method_5667().equals(chosen.getOwnerUUID()))return null;
        PlayerBattleActor player=null;PokemonBattleActor wild=null;
        for(var candidate:battle.getActors()){
            if(candidate!=null&&candidate.getClass()==PlayerBattleActor.class&&player==null)player=(PlayerBattleActor)candidate;
            else if(candidate!=null&&candidate.getClass()==PokemonBattleActor.class&&wild==null)wild=(PokemonBattleActor)candidate;
            else return null;
        }
        if(player==null||wild==null||player.getEntity()!=actor||wild.getEntity()!=target
            ||!actor.method_5667().equals(player.getUuid())||wild.getPokemonList().size()!=1)return null;
        var member=wild.getPokemon();
        if(member==null||wild.getPokemonList().getFirst()!=member||member.getActor()!=wild
            ||member.getOriginalPokemon()!=lease.original()||!lease.original().getUuid().equals(member.getUuid()))return null;
        BattlePokemon lead=null;
        for(var battleMon:player.getPokemonList())if(battleMon.getOriginalPokemon()==chosen){
            if(lead!=null||battleMon.getActor()!=player||!chosen.getUuid().equals(battleMon.getUuid()))return null;
            lead=battleMon;
        }
        if(lead==null||player.getPokemonList().getFirst()!=lead)return null;
        return new NativeStart(battle,player,wild,lead,member,chosen);
    }
    public static void afterNativeSuccess(BattleChallengePacket packet,MinecraftServer s,class_3222 a,SuccessfulBattleStart start){
        var self=ACTIVE.get();
        if(self==null||start==null||s!=self.server||a!=self.actor||!s.method_18854()||!IcewashChallengeIngress.nativeStack())return;
        self.observe(packet,start.getBattle());
    }
    private void observe(BattleChallengePacket packet,PokemonBattle battle){
        if(closed||observing||reading||spent)return;
        observing=true;
        try{
            int now=server.method_3780();
            if(!current(now))return;
            var exact=validate(packet,battle);
            if(exact==null||!current(now)||!exact.same(validate(packet,battle))||!HuntControlSlots.beginEffect(control))return;
            try{
                if(closed||!HuntControlSlots.current(control)||!bound(now))return;
                spent=true;
                observed=new Started(battle,this,exact.selected().getUuid(),now);
                observedPacket=packet;
                observedRoster=exact;
            }finally{HuntControlSlots.endEffect(control);}
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){close();}
        finally{observing=false;}
    }
    /** One-time immediate read, only while the same independently admitted live battle remains registered. */
    Started take(){
        if(!server.method_18854()||closed||observing||reading||!spent)return null;
        var result=observed;
        var packet=observedPacket;
        var roster=observedRoster;
        observed=null;
        observedPacket=null;
        observedRoster=null;
        try{
            int now=server.method_3780();
            if(result==null||packet==null||roster==null
                ||!IcewashChallengeLifetime.mayWait(now,lease.expires(),true,result.tick(),true)
                ||!current(now)||!roster.same(validate(packet,result.battle)))return null;
            result.delivered=true; // only exact real one-time native handoff
            return result;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError unavailable){return null;}
        finally{close();} // one-time read retires its shared hunt control, even if validation failed.
    }
    @Override public void close(){
        closed=true;
        HuntControlSlots.markClosing(control);
        ACTIVE.compareAndSet(this,null);
        HuntControlSlots.finishRelease(control);
    }
}
