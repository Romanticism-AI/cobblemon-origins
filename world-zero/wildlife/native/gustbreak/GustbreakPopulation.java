package origins.gustbreak;

import java.util.UUID;

/** Unregistered, single-threaded population intent policy. No native manipulation or rewards. */
final class GustbreakPopulation {
    static final String REGION = "7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9";
    enum Habitat {
        MOSS_LEE(2287,136,-831,"moss_block","F006","cobblemon:rattata",7,600),
        BASALT_SHOULDER(2349,167,-836,"basalt","F001","cobblemon:geodude",8,800);
        final int x,y,z,level,cooldown;
        final String support,family,species;
        Habitat(int x,int y,int z,String support,String family,String species,int level,int cooldown) {
            this.x=x; this.y=y; this.z=z; this.support=support; this.family=family; this.species=species;
            this.level=level; this.cooldown=cooldown;
        }
    }
    /** Exact host values, never created from commands, scores or raw packet fields alone. */
    record Demand(UUID player,Object session,int realm,int level,boolean currentIssued,boolean aliveAdventure,
                  boolean entrySafe,double bedDistance) {}
    record Bed(long worldTick, boolean allTerritoryLoaded, boolean exactSurveyedBed, boolean landingClear,
               boolean exactVacancy, Demand demand) {}
    record Original(UUID entity,UUID pokemon,String species,int level,boolean standard,
                    boolean alive,boolean ownerless,boolean nativeWild,boolean battleFree,boolean atLanding) {}
    enum Terminal { REMOVED_OR_DEAD, CAUGHT_NOW_OWNED }
    interface Host {
        boolean authorizedServerThread(Object world,String region);
        default boolean exactDurableWorldIdentity(Object world,UUID retainedWorld){return false;}
        Bed inspect(Object world,Habitat habitat);
        // Require the site's exact one-shot spawn correlation, not just a matching wild individual.
        Original verifyInsertion(Object world,Habitat habitat,Ticket exact,UUID nativeEntity);
        // No operator-confirmed identity => no recovery/expiry. UNKNOWN, unloaded, away and wrong UUID are not ends.
        Terminal verifyTerminal(Object world,Habitat habitat,UUID exactEntity,UUID exactPokemon);
    }
    static final class Ticket {
        final Habitat habitat;
        private final long issued;
        private Ticket(Habitat habitat,long issued){this.habitat=habitat;this.issued=issued;}
    }
    private record Bound(UUID entity,UUID pokemon) {}
    private static final class Slot {
        long notBefore=-1,last=-1;
        Ticket pending;
        boolean blockedPending;
        Bound live;
        UUID lastRetiredEntity,lastRetiredPokemon;
    }
    private final Host host;
    private final GustbreakPopulationJournal journal;
    private final Object world;
    private final Thread thread=Thread.currentThread();
    private final Slot[] slots={new Slot(),new Slot()};
    private boolean querying;
    static GustbreakPopulation transientUnitTest(boolean enabled,Object world,Host host){
        return new GustbreakPopulation(enabled,world,host,null);
    }
    static GustbreakPopulation durable(boolean enabled,Object world,Host host,GustbreakPopulationJournal journal){
        if(enabled&&journal==null)throw new IllegalArgumentException("No durable population journal");
        return new GustbreakPopulation(enabled,world,host,journal);
    }
    private GustbreakPopulation(boolean enabled,Object world,Host host,GustbreakPopulationJournal journal){
        if(enabled&&journal!=null&&!journal.claim())
            throw new IllegalArgumentException("Population journal unavailable or already attached");
        this.world=world;this.host=enabled?host:null;this.journal=journal;
        if(journal!=null) for(var h:Habitat.values()){
            var disk=journal.rows[h.ordinal()];
            var slot=slots[h.ordinal()];
            slot.last=disk.tick;
            slot.notBefore=disk.notBefore;
            if(disk.phase=='P')slot.blockedPending=true;
            if(disk.phase=='B')slot.live=new Bound(disk.entity,disk.pokemon);
        }
    }
    private boolean local(Habitat h){
        return Thread.currentThread()==thread && !querying && world!=null && host!=null && h!=null && (journal==null || journal.available());
    }
    private static boolean id(UUID id){return id!=null && (id.getLeastSignificantBits()!=0 || id.getMostSignificantBits()!=0);}
    private static boolean valid(Demand d) {
        return d!=null && id(d.player()) && d.session()!=null && d.realm()==2 && d.level()>=6 && d.level()<=10
            && d.currentIssued() && d.aliveAdventure() && !d.entrySafe()
            && Double.isFinite(d.bedDistance()) && d.bedDistance()>=4 && d.bedDistance()<=14;
    }
    private Bed read(Habitat h,Slot s) {
        if(!host.authorizedServerThread(world,REGION)||
                (journal!=null&&!host.exactDurableWorldIdentity(world,journal.world)))return null;
        var r=host.inspect(world,h);
        if(r==null||r.worldTick()<0||r.worldTick()<s.last||r.worldTick()>Long.MAX_VALUE-h.cooldown)
            return null;
        s.last=r.worldTick();
        return r;
    }
    Ticket seek(Habitat h) {
        if(!local(h))return null;
        var s=slots[h.ordinal()];
        if(s.blockedPending||s.pending!=null||s.live!=null)return null;
        querying=true;
        try {
            var r=read(h,s);
            if(r==null||r.worldTick()<s.notBefore||!r.allTerritoryLoaded()||!r.exactSurveyedBed()
                    ||!r.landingClear()||!r.exactVacancy()||!valid(r.demand()))return null;
            if(journal!=null&&!journal.pending(h,r.worldTick()))return null;
            s.pending=new Ticket(h,r.worldTick());
            return s.pending;
        } catch(RuntimeException|LinkageError refused){return null;}
        finally{querying=false;}
    }
    /** Called immediately after a trusted native insert, on the same saved world tick. Never retries an ambiguous insert. */
    boolean bind(Ticket t,UUID entity) {
        if(t==null||!local(t.habitat)||!id(entity))return false;
        var s=slots[t.habitat.ordinal()];
        if(s.pending!=t||s.live!=null)return false;
        querying=true;
        try {
            var r=read(t.habitat,s);
            if(r==null||r.worldTick()!=t.issued||!r.allTerritoryLoaded()||!r.exactSurveyedBed())return false;
            var p=host.verifyInsertion(world,t.habitat,t,entity);
            if(p==null||!entity.equals(p.entity())||!id(p.pokemon())||!t.habitat.species.equals(p.species())
                    ||p.level()!=t.habitat.level||!p.standard()||!p.alive()||!p.ownerless()
                    ||!p.nativeWild()||!p.battleFree()||!p.atLanding())return false;
            for(var other:slots)
                if(p.entity().equals(other.lastRetiredEntity)||p.pokemon().equals(other.lastRetiredPokemon)
                        ||(other.live!=null&&(p.entity().equals(other.live.entity())
                        ||p.pokemon().equals(other.live.pokemon()))))return false;
            if(journal!=null && (journal.entities.contains(p.entity())||journal.pokemon.contains(p.pokemon())
                    ||!journal.bound(t.habitat,r.worldTick(),p.entity(),p.pokemon())))return false;
            s.live=new Bound(p.entity(),p.pokemon());s.pending=null;
            return true;
        } catch(RuntimeException|LinkageError refused){return false;}
        finally{querying=false;}
    }
    /** Uses exact authoritative terminal evidence; bed vacancy is not evidence of death or capture. */
    boolean retire(Habitat h) {
        if(!local(h))return false;
        var s=slots[h.ordinal()];
        if(s.live==null)return false;
        querying=true;
        try {
            var r=read(h,s);
            if(r==null||!r.allTerritoryLoaded()||!r.exactSurveyedBed()
                    ||host.verifyTerminal(world,h,s.live.entity(),s.live.pokemon())==null)return false;
            if(journal!=null&&!journal.ended(h,r.worldTick(),s.live.entity(),s.live.pokemon()))return false;
            s.notBefore=r.worldTick()+h.cooldown;
            s.lastRetiredEntity=s.live.entity();s.lastRetiredPokemon=s.live.pokemon();s.live=null;
            return true;
        } catch(RuntimeException|LinkageError refused){return false;}
        finally{querying=false;}
    }
}
