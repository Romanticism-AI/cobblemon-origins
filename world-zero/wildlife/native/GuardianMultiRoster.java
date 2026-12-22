package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.storage.party.PlayerPartyStore;
import com.cobblemon.mod.common.api.battles.model.ai.BattleAI;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.ai.RandomBattleAI;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.time.Instant;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_3222;

/** Unregistered native actor assembly proposal. Only the two exact original
 * linked roots and two independent reviewed wild specimens; no startBattle call. */
final class GuardianMultiRoster {
    record Lead(GuardianMultiEvidence.Seat seat,PlayerPartyStore store,Pokemon mon) {}
    interface Authority extends GuardianMultiEvidence.Authority {
        /** Independently verify exact original bonded root/party, faction,
         * live admission and consent at both checks; candidate grants nothing. */
        boolean approvedLead(GuardianMultiEvidence.Reservation reservation,Lead lead);
        /** Called only after current(reservation) has just been checked on the
         * original native thread. Generic authority keeps full verification. */
        default boolean approvedLeadWithinCurrent(GuardianMultiEvidence.Reservation r,Lead lead){return approvedLead(r,lead);}
    }
    record Prepared(GuardianMultiEvidence.Reservation reservation,BattleFormat format,
                    BattleSide humans,BattleSide wilds,Lead first,Lead second) {}
    private final Authority host;
    private final GuardianMultiArena.Scope scope;
    private boolean spent;
    GuardianMultiRoster(Authority host){this(host,GuardianMultiArena.ROOM_ONLY);}
    GuardianMultiRoster(Authority host,GuardianMultiArena.Scope scope){this.host=Objects.requireNonNull(host);this.scope=Objects.requireNonNull(scope);}
    static boolean unique(List<UUID> ids){return ids!=null&&ids.size()==4&&ids.stream().noneMatch(Objects::isNull)
        &&new HashSet<>(ids).size()==4;}
    static boolean alphaLeadLevel(int level){return level>=1&&level<=10;}
    private static boolean validSeat(class_3222 p,GuardianMultiEvidence.Reservation r){
        return p!=null&&p.method_5805()&&p.method_37908()==r.world()
            &&r.world().method_8503().method_3760().method_14602(p.method_5667())==p
            &&BattleRegistry.getBattleByParticipatingPlayer(p)==null;
    }
    private boolean validLead(GuardianMultiEvidence.Reservation r,Lead lead,GuardianMultiEvidence.Seat seat){
        if(lead==null||lead.seat()!=seat||lead.store()==null||lead.mon()==null||!validSeat(seat.player(),r))return false;
        var mon=lead.mon();var player=seat.player();
        if(Cobblemon.INSTANCE.getStorage().getParty(player)!=lead.store()
            ||!lead.store().getPlayerUUID().equals(player.method_5667())
            ||!player.method_5667().equals(mon.getOwnerUUID())||mon.isBattleClone()||mon.getCurrentHealth()<=0||!alphaLeadLevel(mon.getLevel())
            ||mon.getForm()!=mon.getSpecies().getStandardForm()||mon.getMoveSet().getMoves().isEmpty()
            ||!host.approvedLead(r,lead))return false;
        int count=0;
        for(var p:lead.store()){
            if(p!=null&&p.getUuid().equals(mon.getUuid())){if(p!=mon)return false;count++;}
        }
        var e=mon.getEntity();
        return count==1&&(e==null||(!e.isBattling()&&e.getPokemon()==mon&&e.method_37908()==r.world()));
    }
    private boolean ready(GuardianMultiEvidence.Reservation r,Lead first,Lead second){
        if(r==null||r.world()==null||r.first()==null||r.second()==null||r.guardian()==null||r.support()==null
            ||r.expires()==null||!r.expires().isAfter(Instant.now())||r.run()==null||!r.run().matches("[a-f0-9]{32}")
            ||r.first().session()==null||r.second().session()==null||r.first().session()==r.second().session()
            ||r.first().player()==r.second().player()||!r.world().method_8503().method_18854()
            ||!r.world().method_8503().method_3860()||!r.world().method_8503().method_3828()
            ||r.world().method_8503().method_30002()!=r.world()
            ||!class_1937.field_25179.equals(r.world().method_27983())||!host.current(r))return false;
        var support=GuardianMultiEvidence.supportProfile(r.site(),scope);
        return support!=null&&validLead(r,first,r.first())&&validLead(r,second,r.second())
            &&GuardianMultiEvidence.wild(r.guardian(),r.world(),r.site(),scope)&&GuardianMultiEvidence.wild(r.support(),r.world(),support,scope)
            &&!r.guardian().entity().isBattling()&&!r.support().entity().isBattling()
            &&r.guardian().entity()!=r.support().entity()
            &&unique(List.of(first.mon().getUuid(),second.mon().getUuid(),r.guardian().pokemon().getUuid(),r.support().pokemon().getUuid()))
            &&unique(List.of(r.first().player().method_5667(),r.second().player().method_5667(),
                r.guardian().entity().method_5667(),r.support().entity().method_5667()))
            &&unique(List.of(r.first().player().method_5667(),r.second().player().method_5667(),
                r.guardian().pokemon().getUuid(),r.support().pokemon().getUuid()));
    }
    private static PokemonBattleActor wild(GuardianMultiEvidence.Specimen s,float distance,BattleAI ai){
        // Same unowned original/effected object and default stock AI as pinned BattleBuilder.pve.
        return new PokemonBattleActor(s.pokemon().getUuid(),new BattlePokemon(s.pokemon(),s.pokemon(),
            new ArrayList<>(),new ArrayList<>()),distance,ai);
    }
    boolean stillReady(Prepared prepared){
        try{return spent&&prepared!=null&&ready(prepared.reservation(),prepared.first(),prepared.second());}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    Optional<Prepared> prepare(GuardianMultiEvidence.Reservation r,Lead first,Lead second){
        return prepare(r,first,second,null);
    }
    Optional<Prepared> prepare(GuardianMultiEvidence.Reservation r,Lead first,Lead second,GuardianMultiChoiceAI.CueSink optional){
        if(spent)return Optional.empty();
        try{
            if((GuardianMultiEvidence.reedglassPair(scope)&&optional==null)||!ready(r,first,second))return Optional.empty();
            spent=true; // no second assembly from this exact reservation adapter
            var std=BattleFormat.Companion.getGEN_9_MULTI();
            var format=std.copy(std.getMod(),std.getBattleType(),new HashSet<>(std.getRuleSet()),std.getGen(),std.getAdjustLevel());
            if(format.getBattleType().getActorsPerSide()!=2||format.getBattleType().getSlotsPerActor()!=1)return Optional.empty();
            var a=new PlayerBattleActor(first.seat().player().method_5667(),List.of(BattlePokemon.Companion.playerOwned(first.mon())));
            var b=new PlayerBattleActor(second.seat().player().method_5667(),List.of(BattlePokemon.Companion.playerOwned(second.mon())));
            float distance=Cobblemon.INSTANCE.getConfig().getDefaultFleeDistance();
            if(!Float.isFinite(distance)||distance<=0)return Optional.empty();
            BattleAI guardAI=new RandomBattleAI(),supportAI=new RandomBattleAI();
            if(optional!=null){
                guardAI=new GuardianMultiChoiceAI(r.site(),false,guardAI,optional,scope);
                supportAI=new GuardianMultiChoiceAI(r.site(),true,supportAI,optional,scope);
            }
            var g=wild(r.guardian(),distance,guardAI);var s=wild(r.support(),distance,supportAI);
            if(a.getEntity()!=r.first().player()||b.getEntity()!=r.second().player()
                ||g.getEntity()!=r.guardian().entity()||s.getEntity()!=r.support().entity()
                ||!unique(List.of(a.getUuid(),b.getUuid(),g.getUuid(),s.getUuid()))
                ||a.getPokemonList().size()!=1||b.getPokemonList().size()!=1
                ||a.getPokemonList().getFirst().getOriginalPokemon()!=first.mon()
                ||b.getPokemonList().getFirst().getOriginalPokemon()!=second.mon()
                ||g.getPokemon().getOriginalPokemon()!=r.guardian().pokemon()
                ||s.getPokemon().getOriginalPokemon()!=r.support().pokemon()||!ready(r,first,second))return Optional.empty();
            return Optional.of(new Prepared(r,format,new BattleSide(a,b),new BattleSide(g,s),first,second));
        }catch(RuntimeException|LinkageError denied){spent=true;return Optional.empty();}
    }
}
