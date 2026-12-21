package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.ai.RandomBattleAI;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import java.time.Instant;
import java.util.*;

/** Separate explicit rehearsal roster: both original player leads are safe
 * copies; only separately signed F003/F007 has a finite temporary move.
 * It never returns the normal GuardianMultiRoster.Prepared type. */
final class GuardianLimitedScenarioPairRoster {
    record Choice(GuardianLimitedRootScenarioAffordance host,GuardianLimitedRootScenarioAffordance.Prepared prepared){}
    record PlayerCopy(GuardianMultiRoster.Lead lead,Choice limited,GuardianMagikarpScenarioAffordance.StockCopy stock,PlayerBattleActor actor){}
    record ScenarioPlan(GuardianMultiEvidence.Reservation reservation,GuardianMultiArena.Scope scope,UUID deployment,
                        GuardianMultiLateInstalledWorldTrust.Stage stage,BattleFormat format,BattleSide humans,BattleSide wilds,PlayerCopy first,PlayerCopy second){}
    private final GuardianMultiSeatAuthority authority;
    private final GuardianMultiArena arena;
    private final GuardianMultiApprovalProvider.WorldTrust trust;
    private final GuardianMultiLateInstalledWorldTrust.Stage stage;
    private final UUID deployment;
    private boolean consumed;
    private ScenarioPlan plan;
    GuardianLimitedScenarioPairRoster(GuardianMultiSeatAuthority a,GuardianMultiArena arena,GuardianMultiInstalledWorldTrust trust,UUID deployment){
        this.authority=Objects.requireNonNull(a);this.arena=Objects.requireNonNull(arena);this.trust=Objects.requireNonNull(trust);this.deployment=Objects.requireNonNull(deployment);this.stage=null;
    }
    GuardianLimitedScenarioPairRoster(GuardianMultiSeatAuthority a,GuardianMultiArena arena,GuardianMultiLateInstalledWorldTrust trust,UUID deployment){
        this.authority=Objects.requireNonNull(a);this.arena=Objects.requireNonNull(arena);this.trust=Objects.requireNonNull(trust);this.deployment=Objects.requireNonNull(deployment);this.stage=trust.stage();
    }
    static boolean genuineSeparateScope(GuardianMultiArena.Scope s){return GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope.equals(s);}
    static boolean scopeForStage(GuardianMultiArena.Scope s,GuardianMultiLateInstalledWorldTrust.Stage t){
        return t==null?genuineSeparateScope(s):GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.equals(s);
    }
    private boolean lead(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead l,GuardianMultiEvidence.Seat exact){
        try{
            if(l==null||l.seat()!=exact||l.mon()==null||l.store()==null||l.mon().getEntity()!=null||
                !authority.approvedLead(r,l)||!trust.authenticated(exact.player(),exact.session())||
                BattleRegistry.getBattleByParticipatingPlayer(exact.player())!=null||
                Cobblemon.INSTANCE.getStorage().getParty(exact.player())!=l.store()||
                !l.store().getPlayerUUID().equals(exact.player().method_5667())||
                !exact.player().method_5667().equals(l.mon().getOwnerUUID())||
                l.mon().isBattleClone()||l.mon().getLevel()<1||l.mon().getLevel()>10||
                l.mon().getSpecies().getStandardForm()!=l.mon().getForm()||l.mon().getCurrentHealth()<=0||
                l.mon().getStatus()!=null||!l.mon().heldItem().method_7960())return false;
            int seen=0;for(var p:l.store())if(p!=null&&p.getUuid().equals(l.mon().getUuid())){if(p!=l.mon())return false;seen++;}
            return seen==1;
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    private boolean ready(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead first,GuardianMultiRoster.Lead second,Choice a,Choice b){
        try{
            if(r==null||r.world()==null||r.first()==null||r.second()==null||r.first().session()==null||r.second().session()==null||
                r.first().player()==r.second().player()||r.first().session()==r.second().session()||
                r.expires()==null||!r.expires().isAfter(Instant.now())||!r.run().matches("[a-f0-9]{32}")||
                !scopeForStage(arena.scope(),stage)||!trust.installed(r.world(),deployment,arena.scope())||
                !authority.current(r)||!arena.beforeBattle(r)||!lead(r,first,r.first())||!lead(r,second,r.second())||
                (a==null&&b==null)||a!=null&&a==b)return false;
            var profile=GuardianMultiEvidence.supportProfile(r.site());
            if(profile==null||r.guardian()==null||r.support()==null||r.guardian().entity()==r.support().entity()||
                r.guardian().pokemon()==r.support().pokemon()||!GuardianMultiEvidence.wild(r.guardian(),r.world(),r.site())||
                !GuardianMultiEvidence.wild(r.support(),r.world(),profile)||r.guardian().entity().isBattling()||r.support().entity().isBattling()||
                !GuardianMultiRoster.unique(List.of(first.mon().getUuid(),second.mon().getUuid(),r.guardian().pokemon().getUuid(),r.support().pokemon().getUuid()))||
                !GuardianMultiRoster.unique(List.of(r.first().player().method_5667(),r.second().player().method_5667(),r.guardian().entity().method_5667(),r.support().entity().method_5667())))return false;
            return (a==null||a.host()!=null&&a.host().matchesOriginal(a.prepared(),r,first,deployment,arena.scope(),stage,true))&&
                (b==null||b.host()!=null&&b.host().matchesOriginal(b.prepared(),r,second,deployment,arena.scope(),stage,true));
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    private static Optional<PlayerCopy> player(GuardianMultiRoster.Lead lead,Choice choice){
        GuardianMagikarpScenarioAffordance.StockCopy stock=null;BattlePokemon bp;
        if(choice==null){
            stock=GuardianMagikarpScenarioAffordance.copyStock(lead.mon()).orElse(null);
            if(stock==null)return Optional.empty();bp=stock.record();
        }else bp=choice.prepared().copy().record();
        if(bp.getOriginalPokemon()!=lead.mon()||bp.getEffectedPokemon()==lead.mon()||!bp.getEffectedPokemon().isBattleClone())return Optional.empty();
        var actor=new PlayerBattleActor(lead.seat().player().method_5667(),List.of(bp));
        if(actor.getEntity()!=lead.seat().player()||actor.getPokemonList().size()!=1||actor.getPokemonList().getFirst()!=bp)return Optional.empty();
        return Optional.of(new PlayerCopy(lead,choice,stock,actor));
    }
    static boolean cloneIdentityFence(List<UUID> originals,List<UUID> clones){
        if(originals==null||clones==null||originals.size()!=4||clones.size()!=2)return false;
        var all=new ArrayList<>(originals);all.addAll(clones);
        return all.stream().noneMatch(u->u==null||u.equals(new UUID(0,0)))&&new HashSet<>(all).size()==6;
    }
    Optional<ScenarioPlan> prepare(boolean explicit,GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead first,GuardianMultiRoster.Lead second,Choice a,Choice b){
        if(!explicit||consumed||!ready(r,first,second,a,b))return Optional.empty();
        consumed=true;
        try{
            var x=player(first,a).orElse(null);var y=player(second,b).orElse(null);
            if(x==null||y==null)return Optional.empty();
            var xc=x.actor().getPokemonList().getFirst().getUuid();var yc=y.actor().getPokemonList().getFirst().getUuid();
            if(!cloneIdentityFence(List.of(first.mon().getUuid(),second.mon().getUuid(),r.guardian().pokemon().getUuid(),r.support().pokemon().getUuid()),List.of(xc,yc)))return Optional.empty();
            var std=BattleFormat.Companion.getGEN_9_MULTI();var format=std.copy(std.getMod(),std.getBattleType(),new HashSet<>(std.getRuleSet()),std.getGen(),std.getAdjustLevel());
            if(format.getBattleType().getActorsPerSide()!=2||format.getBattleType().getSlotsPerActor()!=1)return Optional.empty();
            float distance=Cobblemon.INSTANCE.getConfig().getDefaultFleeDistance();
            if(!Float.isFinite(distance)||distance<=0)return Optional.empty();
            var g=new PokemonBattleActor(r.guardian().pokemon().getUuid(),new BattlePokemon(r.guardian().pokemon(),r.guardian().pokemon(),new ArrayList<>(),new ArrayList<>()),distance,new RandomBattleAI());
            var s=new PokemonBattleActor(r.support().pokemon().getUuid(),new BattlePokemon(r.support().pokemon(),r.support().pokemon(),new ArrayList<>(),new ArrayList<>()),distance,new RandomBattleAI());
            if(g.getEntity()!=r.guardian().entity()||s.getEntity()!=r.support().entity()||!ready(r,first,second,a,b))return Optional.empty();
            plan=new ScenarioPlan(r,arena.scope(),deployment,stage,format,new BattleSide(x.actor(),y.actor()),new BattleSide(g,s),x,y);
            return stillIsolated(plan,false)?Optional.of(plan):Optional.empty();
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private boolean copy(PlayerCopy p,ScenarioPlan v,boolean spent){
        return p.limited()!=null?p.limited().host().matchesOriginal(p.limited().prepared(),v.reservation(),p.lead(),deployment,v.scope(),stage,!spent):
            GuardianMagikarpScenarioAffordance.stockStillIsolated(p.stock(),spent);
    }
    boolean dispatchReady(ScenarioPlan v){
        return v!=null&&v==plan&&stillIsolated(v,false)&&ready(v.reservation(),v.first().lead(),v.second().lead(),v.first().limited(),v.second().limited());
    }
    boolean continuing(ScenarioPlan v){
        return v!=null&&v==plan&&stillIsolated(v,true)&&arena.duringBattle(v.reservation());
    }
    boolean keyDistinct(ScenarioPlan v,String pin){
        return v!=null&&v==plan&&pin!=null&&!pin.equals(trust.installationKeyPin())&&
            (v.first().limited()==null||!pin.equals(v.first().limited().host().approvalKeyPin()))&&
            (v.second().limited()==null||!pin.equals(v.second().limited().host().approvalKeyPin()));
    }
    GuardianMultiRoster.Authority isolatedAuthority(ScenarioPlan v){
        return new GuardianMultiRoster.Authority(){
            @Override public boolean current(GuardianMultiEvidence.Reservation r){return v!=null&&r==v.reservation()&&continuing(v);}
            @Override public boolean approvedLead(GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead l){
                return current(r)&&(l==v.first().lead()||l==v.second().lead())&&authority.approvedLead(r,l);
            }
        };
    }
    boolean stillIsolated(ScenarioPlan v,boolean spent){
        try{
            if(v==null||v!=plan||!scopeForStage(v.scope(),stage)||v.stage()!=stage||!authority.current(v.reservation())||
                !trust.installed(v.reservation().world(),deployment,v.scope())||
                !trust.authenticated(v.first().lead().seat().player(),v.first().lead().seat().session())||
                !trust.authenticated(v.second().lead().seat().player(),v.second().lead().seat().session()))return false;
            return copy(v.first(),v,spent)&&copy(v.second(),v,spent);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
