package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.*;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.storage.party.PlayerPartyStore;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.time.Instant;
import java.util.*;
import java.util.function.Consumer;
import net.minecraft.*;

/** Selected solo/pair native dispatch, exact stock original roster and post-close
 * terminal lineage. Separate new schema, never accepted by historical scheduler. */
final class GuardianSelectedBattleSession implements AutoCloseable {
    static final String DOMAIN="ORIGINS-STAGE33-SELECTED-GUARDIAN-TERMINAL-V1";
    enum Phase{PREPARED,STARTING,ACTIVE,ENDED,CLOSED}
    enum Dispatch{REFUSED,STARTED,HELD}
    interface Host{
        default boolean current(GuardianSelectedSpawnHost.Bound b,long now){return false;}
        default boolean exactLead(GuardianSelectedSpawnHost.Bound b,int seat,class_3222 actor,Pokemon p,long now){return false;}
        default boolean beginBattle(GuardianSelectedSpawnHost.Bound b,long now){return false;}
        default boolean publishTerminal(byte[] raw,String mac){return false;}
        default void uncertain(GuardianSelectedSpawnHost.Bound b){}
    }
    record Lead(class_3222 player,PlayerPartyStore store,Pokemon pokemon){}
    private final GuardianSelectedSpawnHost spawn;private final GuardianSelectedSpawnHost.Bound bound;private final Host host;private final class_3218 world;private final byte[] key;private final List<Lead> leads;private final Thread nativeThread;private final GuardianSelectedInterruption interruption;
    private final List<ObservableSubscription<?>> subs=new ArrayList<>();private final List<GuardianSelectedChoiceAI> choices=new ArrayList<>();
    private Phase phase=Phase.PREPARED;private PokemonBattle battle;
    private BattleFormat format;private BattleSide human,wild;private GuardianMultiEvidence pair;private GuardianSoloDamageEvidence solo;private GuardianMultiEvidence.Reservation reservation;private GuardianMultiRoster.Prepared pairRoster;
    private long started=-1,ended=-1,terminalTick=-1;private String interruptionReason;private int soloFaint=-1;private byte[] frozen;private boolean published,attempted;
    private GuardianSelectedBattleSession(GuardianSelectedSpawnHost spawn,GuardianSelectedSpawnHost.Bound b,Host h,class_3218 w,List<Lead> l,byte[] k){this.spawn=spawn;bound=b;host=h;world=w;leads=List.copyOf(l);key=k.clone();nativeThread=Thread.currentThread();interruption=GuardianSelectedInterruption.create(w,leads.stream().map(Lead::player).toList());}
    static GuardianSelectedBattleSession candidate(boolean explicit,GuardianSelectedSpawnHost spawn,GuardianSelectedSpawnHost.Bound b,Host h,class_3218 w,List<Lead> l,byte[] key,String terminalPin,String permitPin){
        if(!explicit||!GuardianMultiHpBoundary.transformed()||spawn==null||b==null||h==null||w==null||l==null||key==null||key.length!=32||Arrays.equals(key,new byte[32])||terminalPin==null||terminalPin.equals(permitPin)||!terminalPin.equals(Stage33SoloGuardianEventExporter.sha(key))||!w.method_8503().method_18854()||!spawn.ready(b))return null;
        try{
            var session=new GuardianSelectedBattleSession(spawn,b,h,w,l,key);
            return session.current()&&session.assemble()?session:null;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private boolean current(){
        if(Thread.currentThread()!=nativeThread||!world.method_8503().method_18854()||!Stage33ReturnEventExporter.context(world)||interruption==null||!interruption.originalsCurrent())return false;
        long now=world.method_8510();var p=bound.prepared().permit();if(now<p.issued()||now>=p.expires()||leads.size()!=p.seats().size()||!bound.entities().stream().allMatch(GuardianSelectedNativeGuard::marked)||!host.current(bound,now))return false;
        try{var field=class_8609.class.getDeclaredField("field_45013");if(!field.trySetAccessible())return false;
            for(int i=0;i<leads.size();i++){
                var lead=leads.get(i);var seat=p.seats().get(i);var a=lead.player();var m=lead.pokemon();if(a==null||a!=bound.actors().get(i)||m==null||lead.store()==null||a.field_13987==null||a.method_45163()==null||!a.method_5667().equals(seat.actor())||!a.method_45163().comp_1085().equals(seat.session())||!m.getUuid().equals(seat.lead())||!a.method_5667().equals(m.getOwnerUUID())||m.isBattleClone()||m.getSpecies()==null||m.getForm()!=m.getSpecies().getStandardForm()||!GuardianMultiRoster.alphaLeadLevel(m.getLevel())||Cobblemon.INSTANCE.getStorage().getParty(a)!=lead.store()||!lead.store().getPlayerUUID().equals(a.method_5667())||!bound.sessions().get(i).same(Stage33ReturnEventExporter.session(world,a,field))||!FiftyRegionalAdmission.actor(world.method_8503(),world,a,a.method_45163(),(class_2535)field.get(a.field_13987))||!host.exactLead(bound,i,a,m,now))return false;
                int count=0;for(var q:lead.store())if(q!=null&&q.getUuid().equals(m.getUuid())){if(q!=m)return false;count++;}if(count!=1)return false;
            }
            return world.method_8510()==now;
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
    }
    private boolean assemble(){
        if(!spawn.ready(bound))return false;var p=bound.prepared().permit();var specs=bound.prepared().selected().profiles();var people=new ArrayList<PlayerBattleActor>();var opponents=new ArrayList<PokemonBattleActor>();
        for(var lead:leads){if(lead.pokemon().getCurrentHealth()<=0||BattleRegistry.getBattleByParticipatingPlayer(lead.player())!=null)return false;people.add(new PlayerBattleActor(lead.player().method_5667(),List.of(BattlePokemon.Companion.playerOwned(lead.pokemon()))));}
        float distance=Cobblemon.INSTANCE.getConfig().getDefaultFleeDistance();if(!Float.isFinite(distance)||distance<=0)return false;
        for(int i=0;i<specs.size();i++){var e=bound.entities().get(i);var m=e.getPokemon();var ai=new GuardianSelectedChoiceAI(specs.get(i),this::active,this::cue);choices.add(ai);opponents.add(new PokemonBattleActor(m.getUuid(),new BattlePokemon(m,m,new ArrayList<>(),new ArrayList<>()),distance,ai));}
        var std=p.mode()==GuardianSelectedNativeScope.Mode.pair?BattleFormat.Companion.getGEN_9_MULTI():BattleFormat.Companion.getGEN_9_SINGLES();
        format=std.copy(std.getMod(),std.getBattleType(),new HashSet<>(std.getRuleSet()),std.getGen(),std.getAdjustLevel());
        // Selected fixed-seed studies were base Cobblemon formats. Native Alpha mark is
        // retained, but untested stock random Alpha stat boosts are forbidden here.
        if(format.getRuleSet().stream().anyMatch(x->x.toLowerCase(Locale.ROOT).replaceAll("[^a-z]","").contains("wildalpha"))||format.getBattleType().getActorsPerSide()!=people.size()||format.getBattleType().getSlotsPerActor()!=1)return false;
        human=new BattleSide(people.toArray(PlayerBattleActor[]::new));wild=new BattleSide(opponents.toArray(PokemonBattleActor[]::new));
        if(people.size()==2){
            var first=new GuardianMultiEvidence.Seat(leads.get(0).player(),leads.get(0).player().method_45163());var second=new GuardianMultiEvidence.Seat(leads.get(1).player(),leads.get(1).player().method_45163());
            long seconds=Math.max(1,Math.min(600,(p.expires()-world.method_8510())/20));
            reservation=new GuardianMultiEvidence.Reservation(p.site(),p.run(),Instant.now().plusSeconds(seconds),world,first,second,new GuardianMultiEvidence.Specimen(bound.entities().get(0),bound.entities().get(0).getPokemon()),new GuardianMultiEvidence.Specimen(bound.entities().get(1),bound.entities().get(1).getPokemon()));
            pairRoster=new GuardianMultiRoster.Prepared(reservation,format,human,wild,new GuardianMultiRoster.Lead(first,leads.get(0).store(),leads.get(0).pokemon()),new GuardianMultiRoster.Lead(second,leads.get(1).store(),leads.get(1).pokemon()));
        }
        return current()&&spawn.ready(bound);
    }
    private boolean sides(PokemonBattle b){
        if(b==null||b.getFormat()!=format||b.getSide1()!=human||b.getSide2()!=wild||!b.isPvW()||human.getActors().length!=leads.size()||wild.getActors().length!=bound.entities().size())return false;
        for(int i=0;i<leads.size();i++){
            if(!(human.getActors()[i] instanceof PlayerBattleActor a)||!(wild.getActors()[i] instanceof PokemonBattleActor w)||a.getEntity()!=leads.get(i).player()||a.getPokemonList().size()!=1||a.getPokemonList().getFirst().getOriginalPokemon()!=leads.get(i).pokemon())return false;
            var original=bound.entities().get(i);var member=w.getPokemon();var association=w.getEntity();
            if(member==null||member.getOriginalPokemon()!=original.getPokemon()||!GuardianSelectedNativeScope.stockBattleAssociation(association==original,association==null,member.getHealth()==0&&member.getFaintedAt()!=null))return false;
        }return true;
    }
    private boolean active(PokemonBattle b,PokemonBattleActor a){return phase==Phase.ACTIVE&&battle==b&&current()&&sides(b)&&BattleRegistry.getBattle(b.getBattleId())==b&&Arrays.stream(wild.getActors()).anyMatch(x->x==a);}
    /** Read-only native opponent preparation cue to the two exact original
     * authenticated seats only; never spectators, hidden coordinates, damage,
     * or a different action. The choice was already accepted exactly once. */
    private void cue(PokemonBattle b,PokemonBattleActor actor,GuardianSelectedChoiceAI.Cue c){
        if(c==null||c.turn()<1||!Set.of("opening","signature","pressure").contains(c.phase())||!active(b,actor)||b.getTurn()+1!=c.turn())return;
        int i=Arrays.asList(wild.getActors()).indexOf(actor);var specs=bound.prepared().selected().profiles();
        if(i<0||i>=specs.size())return;var p=specs.get(i);
        if(!p.alpha()||p.moves().stream().noneMatch(m->m.id().equals(c.move()))||actor.getPokemon().getOriginalPokemon()!=bound.entities().get(i).getPokemon())return;
        var m=com.cobblemon.mod.common.api.moves.Moves.getByName(c.move());if(m==null)return;
        String species=p.species().substring(p.species().indexOf(':')+1).replace('_',' ');
        if(species.isEmpty())return;species=Character.toUpperCase(species.charAt(0))+species.substring(1);
        String text=switch(c.phase()){
            case "opening"->"Alpha "+species+" prepares its opening move: ";
            case "signature"->"Alpha "+species+" prepares its signature move: ";
            case "pressure"->"Alpha "+species+" is wounded. Its attack rhythm quickens. Next move: ";
            default->null;
        };
        if(text==null)return;
        var message=class_2561.method_43470(text).method_10852(m.getDisplayName());
        for(var lead:leads){if(!active(b,actor))return;lead.player().method_7353(message,false);}
    }
    Dispatch dispatch(){
        if(attempted||phase!=Phase.PREPARED||!current()||!spawn.ready(bound))return Dispatch.REFUSED;
        attempted=true;long now=world.method_8510();if(!host.beginBattle(bound,now))return Dispatch.REFUSED;
        boolean called=false;
        try{
            subs.add(CobblemonEvents.BATTLE_STARTED_POST.subscribe((Consumer<BattleStartedEvent.Post>)this::started));
            subs.add(CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>)this::ended));
            subs.add(CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>)this::victory));
            if(!current()||!spawn.ready(bound))throw new IllegalStateException();
            phase=Phase.STARTING;called=true;var result=BattleRegistry.startBattle(format,human,wild,true);
            if(result instanceof SuccessfulBattleStart ok&&phase==Phase.ACTIVE&&ok.getBattle()==battle&&BattleRegistry.getBattle(battle.getBattleId())==battle)return Dispatch.STARTED;
            host.uncertain(bound);close();return Dispatch.HELD;
        }catch(RuntimeException|LinkageError denied){host.uncertain(bound);close();return called?Dispatch.HELD:Dispatch.REFUSED;}
    }
    private void started(BattleStartedEvent.Post event){
        if(phase!=Phase.STARTING||event==null||!sides(event.getBattle()))return;
        try{
            var b=event.getBattle();if(!current()||BattleRegistry.getBattle(b.getBattleId())!=b||b.getEnded()){close();return;}
            battle=b;if(!interruption.bind(b,human,wild)){close();return;}started=world.method_8510();phase=Phase.ACTIVE;
            if(pairRoster!=null){
                var auth=new GuardianMultiRoster.Authority(){
                    public boolean current(GuardianMultiEvidence.Reservation r){return r==reservation&&GuardianSelectedBattleSession.this.current();}
                    public boolean approvedLead(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead l){return current(r)&&(l==pairRoster.first()||l==pairRoster.second());}
                };
                var selected=new GuardianMultiEvidence.SelectedProfile(){
                    public boolean exactOriginal(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Prepared roster){return r==reservation&&roster==pairRoster&&current()&&sides(b);}
                    public boolean matches(GuardianMultiEvidence.Specimen s,boolean helper){int i=helper?1:0;return s.entity()==bound.entities().get(i)&&s.pokemon()==s.entity().getPokemon()&&GuardianSelectedSpawnHost.shape(bound.prepared().selected().profiles().get(i),s.pokemon())&&s.pokemon().getOwnerUUID()==null&&s.entity().isUncatchable();}
                };
                pair=new GuardianMultiEvidence(auth,GuardianMultiArena.stage33PairScope(reservation.site()),selected);
                if(!pair.bind(event,pairRoster)||!GuardianMultiHpBoundary.attach(b,pair)){close();return;}
            }else{
                solo=GuardianSoloDamageEvidence.attach(b,human,wild);if(solo==null){close();return;}
            }
            for(int i=0;i<choices.size();i++)if(!choices.get(i).bind(b,(PokemonBattleActor)wild.getActors()[i])){close();return;}
        }catch(RuntimeException|LinkageError denied){close();}
    }
    private boolean exactOutcome(List<?> winners,List<?> losers){return winners!=null&&losers!=null&&winners.size()==human.getActors().length&&losers.size()==wild.getActors().length&&Arrays.stream(human.getActors()).allMatch(a->winners.stream().filter(x->x==a).count()==1)&&Arrays.stream(wild.getActors()).allMatch(a->losers.stream().filter(x->x==a).count()==1);}
    private void ended(BattleEndedEvent e){
        if(e==null||phase!=Phase.ACTIVE||e.getBattle()!=battle)return;
        try{
            if(!current()||!sides(battle)||BattleRegistry.getBattle(battle.getBattleId())!=battle||!battle.getEnded()||!e.isPvW()||!e.getWasVictory()||e.getWasCapture()||e.getWasFled()||e.getWasForfeit()||e.getWasStopped()||e.getForfeitedBy()!=null||!exactOutcome(battle.getWinners(),battle.getLosers())){close();return;}
            if(pair!=null){if(!pair.ended(e)){close();return;}}
            else{
                var mon=((PokemonBattleActor)wild.getActors()[0]).getPokemon();var f=mon.getFaintedAt();if(mon.getHealth()!=0||f==null||f<0||solo.endedContribution(battle.getBattleId(),leads.get(0).player().method_5667(),leads.get(0).pokemon().getUuid(),bound.entities().get(0).getPokemon().getUuid()).isEmpty()){close();return;}soloFaint=f;
            }
            ended=world.method_8510();phase=Phase.ENDED;
        }catch(RuntimeException|LinkageError denied){close();}
    }
    private void victory(BattleVictoryEvent e){
        if(e==null||phase!=Phase.ENDED||e.getBattle()!=battle)return;
        try{
            if(BattleRegistry.getBattle(battle.getBattleId())!=null)return;
            long now=world.method_8510();if(!current()||!sides(battle)||now<ended||now-ended>40||!battle.getEnded()||e.getWasWildCapture()||!exactOutcome(e.getWinners(),e.getLosers())||!exactOutcome(battle.getWinners(),battle.getLosers()))return;
            List<?> changes;List<Integer> faint;List<String> modes;
            if(pair!=null){
                var r=pair.victory(e).orElse(null);if(r==null)return;
                var c=pair.terminalChanges();if(c.isEmpty())return;
                changes=c.stream().map(x->List.of(x.kind(),x.actor(),x.target(),x.move(),x.turn(),x.before(),x.after())).toList();faint=List.of(r.guardianFaint(),r.supportFaint());modes=List.of(r.firstMode(),r.secondMode());
            }else{
                var mon=((PokemonBattleActor)wild.getActors()[0]).getPokemon();if(mon.getHealth()!=0||!Objects.equals(mon.getFaintedAt(),soloFaint))return;
                var c=solo.contribution(battle.getBattleId(),leads.get(0).player().method_5667(),leads.get(0).pokemon().getUuid(),bound.entities().get(0).getPokemon().getUuid()).orElse(null);if(c==null)return;
                changes=c.hits().stream().map(x->List.of("attack","first","guardian",x.move(),x.turn(),x.before(),x.after())).toList();faint=List.of(soloFaint);modes=List.of("attack");
            }
            var p=bound.prepared().permit();var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(p.scope()));v.put("run",p.run());v.put("site",p.site());v.put("mode",p.mode().name());v.put("nonce",Stage33SoloGuardianEventExporter.hex(p.nonce()));v.put("permitSha",p.permitSha());v.put("selection",bound.prepared().selected().selectionManifest());v.put("geometry",bound.prepared().selected().geometryManifest());v.put("battle",Stage33SoloGuardianEventExporter.hex(battle.getBattleId()));v.put("seats",p.seats().stream().map(x->List.of(Stage33SoloGuardianEventExporter.hex(x.actor()),Stage33SoloGuardianEventExporter.hex(x.session()),Stage33SoloGuardianEventExporter.hex(x.lead()))).toList());v.put("specimens",bound.prepared().identities().stream().map(x->List.of(Stage33SoloGuardianEventExporter.hex(x.entity()),Stage33SoloGuardianEventExporter.hex(x.pokemon()))).toList());v.put("spawned",bound.tick());v.put("started",started);v.put("ended",ended);v.put("observed",now);v.put("faints",faint);v.put("modes",modes);v.put("changes",changes);
            var raw=Stage33PairGuardianEventExporter.canonical(List.of(DOMAIN,v));if(raw.length<=262144&&current()&&world.method_8510()==now){frozen=raw;terminalTick=now;}
        }catch(RuntimeException|LinkageError denied){/* hold */}finally{close();}
    }
    synchronized boolean publishPending(){if(frozen==null||published||Thread.currentThread()==nativeThread)return false;try{if(host.publishTerminal(frozen.clone(),GuardianMultiReviewReceipt.mac(key,frozen))){published=true;return true;}}catch(RuntimeException|LinkageError uncertain){}return false;}
    static final class Terminal {
        private final GuardianSelectedSpawnHost.Bound bound;private final long tick;private final String digest;
        private Terminal(GuardianSelectedSpawnHost.Bound b,long t,String d){bound=b;tick=t;digest=d;}
        GuardianSelectedSpawnHost.Bound bound(){return bound;}long tick(){return tick;}String digest(){return digest;}
    }
    boolean roomCurrent(class_3222 actor,int tick){
        try{return actor!=null&&phase==Phase.ACTIVE&&world.method_8503().method_3780()==tick&&battle!=null&&!battle.getEnded()&&BattleRegistry.getBattle(battle.getBattleId())==battle&&current()&&sides(battle)&&spawn.roomGeometryCurrent(bound,world.method_8510())&&leads.stream().anyMatch(x->x.player()==actor)&&actor.method_37908()==world;}catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean belongs(GuardianSelectedSpawnHost.Bound b){return bound==b;}
    boolean failedOrExpired(){
        if(frozen!=null)return false;
        if(interruption!=null&&interruption.observe()){if(interruptionReason==null)interruptionReason="uncertain-cleanup";abortUnsuccessful();return true;}
        return phase==Phase.CLOSED||world.method_8510()>=bound.prepared().permit().expires();
    }
    /** Departure/death is irreversible for this original seat. Detach terminal
     * observers before using stock stop; no synthetic victory, return or release. */
    String interruptionReason(){return interruptionReason==null?"uncertain-cleanup":interruptionReason;}
    void interruptOriginal(class_3222 actor,String reason){if(frozen==null&&Set.of("disconnect","loss").contains(reason)&&interruption!=null&&interruption.signal(actor)){interruptionReason=reason;abortUnsuccessful();}}
    void abortUnsuccessful(){if(frozen!=null){close();return;}if(interruption!=null)interruption.interrupt();close();if(interruption!=null)interruption.stop();}

    synchronized boolean hasPendingTerminal(){return frozen!=null&&!published;}
    synchronized Terminal publishedTerminal(){return published&&frozen!=null&&terminalTick>=0?new Terminal(bound,terminalTick,Stage33SoloGuardianEventExporter.sha(frozen)):null;}
    @Override public void close(){if(phase==Phase.CLOSED)return;phase=Phase.CLOSED;for(var s:subs)try{s.unsubscribe();}catch(RuntimeException|LinkageError ignored){}subs.clear();for(var c:choices)c.close();if(pair!=null)pair.retire();if(battle!=null)GuardianMultiHpBoundary.detach(battle);if(solo!=null)solo.close();}
 GuardianSelectedSpawnHost.Bound bound(){return bound;}
}
