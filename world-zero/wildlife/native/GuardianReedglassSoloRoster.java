package origins.nativeproof;

import com.google.gson.*;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.storage.party.PlayerPartyStore;
import com.cobblemon.mod.common.battles.*;
import com.cobblemon.mod.common.battles.actor.*;
import com.cobblemon.mod.common.battles.ai.RandomBattleAI;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.time.Instant;
import java.util.*;
import java.util.function.Function;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;

/** Dormant canonical Reedglass solo roster. Separate signed operator permit
 * and existing exact-world trust; no battle start and no progression. */
final class GuardianReedglassSoloRoster {
    static final String MAP=GuardianReedglassOptionalPairObservation.MAP;
    static final String PIN="9f0776ea64c6d14f9237a7126ff4c5a960b17e99d61cd0837b9c279d758542c8";
    static final String FORMAT="ORIGINS-REEDGLASS-CANONICAL-SOLO-APPROVAL-1";
    static final String LATE_FORMAT="ORIGINS-REEDGLASS-CANONICAL-SOLO-LATE-STAGE-APPROVAL-1";
    static final String LATE_MAP=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.mapGeometry();
    static final String LATE_PIN="7f328a93d56c186a7149e34cbd1acaa2f75dd57520d50f464c2bd23d2bd098f4";
    private static final GuardianMultiArena.Scope WORLD_SCOPE=GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope;
    record Cell(int x,int y,int z){}
    record Geometry(Cell player,Cell guardian,Map<Cell,String> cells){}
    record Permit(UUID deployment,String run,UUID player,UUID lead,UUID guardianEntity,UUID guardian,Instant expires,
                  GuardianMultiLateInstalledWorldTrust.Stage stage,String map,String manifest,String reviewKeyPin){
        Permit(UUID deployment,String run,UUID player,UUID lead,UUID guardianEntity,UUID guardian,Instant expires){
            this(deployment,run,player,lead,guardianEntity,guardian,expires,null,MAP,PIN,null);
        }
    }
    interface Room {
        /** Existing exact canonical solo admission, frozen original linked
         * lead, same session and run. Not supplied by this class. */
        boolean current(Permit permit,class_3222 player,Object session,Pokemon lead,GuardianMultiEvidence.Specimen guardian);
    }
    record Prepared(Permit permit,GuardianEvidence.Binding binding,BattleFormat format,BattleSide human,BattleSide wild,
                    class_3222 player,Object session,PlayerPartyStore party,Pokemon lead,GuardianMultiEvidence.Specimen guardian){}
    record LimitedScenarioPlan(Permit permit,GuardianEvidence.Binding binding,BattleFormat format,BattleSide human,BattleSide wild,
        class_3222 player,Object session,PlayerPartyStore party,Pokemon lead,GuardianMultiEvidence.Specimen guardian,
        GuardianLimitedRootScenarioAffordance affordance,GuardianLimitedRootScenarioAffordance.Prepared scenario){}
    private final class_3218 world;
    private final GuardianMultiApprovalProvider.WorldTrust trust;
    private final Room room;
    private final Geometry geo;
    private final Permit permit;
    private final String approvalKeyPin;
    private boolean spent;
    private Prepared prepared;
    private LimitedScenarioPlan scenarioPlan;
    private GuardianReedglassSoloRoster(class_3218 world,GuardianMultiApprovalProvider.WorldTrust trust,Room room,Geometry geo,Permit permit,String pin){
        this.world=world;this.trust=trust;this.room=room;this.geo=geo;this.permit=permit;approvalKeyPin=pin;
    }
    static Permit verifyPermit(byte[] key,byte[] raw,String mac,Instant now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>2048||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||
              !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=11||!v[0].equals(FORMAT)||!v[2].matches("[a-f0-9]{32}")||!v[3].equals(MAP)||!v[4].equals(PIN)||
               !v[9].matches("[1-9][0-9]{0,10}")||!v[10].equals("explicit-original-solo-no-egg"))return null;
            var ids=List.of(id(v[1]),id(v[5]),id(v[6]),id(v[7]),id(v[8]));
            if(new HashSet<>(ids).size()!=5)return null;
            var expiry=Instant.ofEpochSecond(Long.parseLong(v[9]));
            if(!expiry.isAfter(now)||expiry.isAfter(now.plusSeconds(900)))return null;
            return new Permit(ids.get(0),v[2],ids.get(1),ids.get(2),ids.get(3),ids.get(4),expiry);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static Permit verifyLatePermit(byte[] key,byte[] raw,String mac,GuardianMultiLateInstalledWorldTrust.Stage stage,Instant now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>2048||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||stage==null||
               !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=15||!v[0].equals(LATE_FORMAT)||!v[2].matches("[a-f0-9]{32}")||!v[3].equals(LATE_MAP)||!v[4].equals(LATE_PIN)||
                !v[5].equals(stage.code)||!v[6].equals(stage.archive)||!v[7].equals(stage.packset)||
                !v[12].matches("[1-9][0-9]{0,10}")||!v[13].matches("[a-f0-9]{64}")||
                !v[14].equals("explicit-original-solo-exact-stage-no-egg"))return null;
            var ids=List.of(id(v[1]),id(v[8]),id(v[9]),id(v[10]),id(v[11]));
            var expiry=Instant.ofEpochSecond(Long.parseLong(v[12]));
            if(new HashSet<>(ids).size()!=5||!expiry.isAfter(now)||expiry.isAfter(now.plusSeconds(900)))return null;
            return new Permit(ids.get(0),v[2],ids.get(1),ids.get(2),ids.get(3),ids.get(4),expiry,stage,LATE_MAP,LATE_PIN,v[13]);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private static UUID id(String s){
        var u=UUID.fromString(s);if(!u.toString().equals(s)||u.equals(new UUID(0,0)))throw new IllegalArgumentException();
        return u;
    }
    private static Cell cell(JsonObject o,String k){
        var a=o.getAsJsonArray(k);return new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());
    }
    static Geometry review(byte[] raw)throws IOException,NoSuchAlgorithmException{return reviewScope(raw,PIN,MAP);}
    static Geometry reviewLate(byte[] raw)throws IOException,NoSuchAlgorithmException{return reviewScope(raw,LATE_PIN,LATE_MAP);}
    private static Geometry reviewScope(byte[] raw,String pin,String map)throws IOException,NoSuchAlgorithmException{
        if(raw==null||raw.length>65_536||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(pin))
            throw new IOException("exact canonical Reedglass solo scope");
        var o=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
        if(!o.get("schema").getAsString().equals("origins/reedglass-canonical-solo-native-draft/1")||
            !o.get("mapSha256").getAsString().equals(map)||o.get("canonicalPartyMinimum").getAsInt()!=1||
            o.get("canonicalEgg").getAsBoolean()||o.get("activation").getAsBoolean()||o.get("approval").getAsBoolean())
            throw new IOException("wrong separate solo scope");
        var seen=new HashMap<Cell,String>();
        for(var entry:o.getAsJsonArray("witnesses")){
            var a=entry.getAsJsonArray();var c=new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());
            if(seen.put(c,a.get(3).getAsString())!=null)throw new IOException("duplicate witness");
        }
        if(seen.size()!=176)throw new IOException("missing exact solo witnesses");
        return new Geometry(cell(o,"player"),cell(o,"guardian"),Map.copyOf(seen));
    }
    static boolean matches(Geometry g,Function<Cell,String> r){
        return g!=null&&r!=null&&g.cells().size()==176&&g.cells().entrySet().stream().allMatch(x->x.getValue().equals(r.apply(x.getKey())));
    }
    static Optional<GuardianReedglassSoloRoster> openReviewed(boolean explicit,class_3218 world,GuardianMultiInstalledWorldTrust trust,Room room,
        Path manifest,byte[] key,String independentPin,byte[] raw,String mac){
        try{
            if(!explicit||world==null||trust==null||room==null||key==null||independentPin==null||trust.installationKeyPin().equals(independentPin)||
                (room instanceof GuardianReedglassSoloSeatAuthority seat&&seat.keyPin().equals(independentPin))||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(independentPin)||
                !Files.isRegularFile(manifest,LinkOption.NOFOLLOW_LINKS)||Files.size(manifest)>65_536)return Optional.empty();
            var permit=verifyPermit(key,raw,mac,Instant.now());
            if(permit==null||!trust.installed(world,permit.deployment(),WORLD_SCOPE))return Optional.empty();
            return Optional.of(new GuardianReedglassSoloRoster(world,trust,room,review(Files.readAllBytes(manifest)),permit,independentPin));
        }catch(IOException|NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static Optional<GuardianReedglassSoloRoster> openLateReviewed(boolean explicit,class_3218 world,GuardianMultiLateInstalledWorldTrust trust,Room room,
        Path manifest,byte[] key,String independentPin,byte[] raw,String mac){
        try{
            if(!explicit||world==null||trust==null||room==null||key==null||independentPin==null||trust.installationKeyPin().equals(independentPin)||
                (room instanceof GuardianReedglassSoloSeatAuthority seat&&seat.keyPin().equals(independentPin))||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(independentPin)||
                !Files.isRegularFile(manifest,LinkOption.NOFOLLOW_LINKS)||Files.size(manifest)>65_536)return Optional.empty();
            var permit=verifyLatePermit(key,raw,mac,trust.stage(),Instant.now());
            if(permit==null||permit.reviewKeyPin().equals(independentPin)||permit.reviewKeyPin().equals(trust.installationKeyPin())||
                (room instanceof GuardianReedglassSoloSeatAuthority seat&&permit.reviewKeyPin().equals(seat.keyPin()))||
                !trust.installed(world,permit.deployment(),GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope))return Optional.empty();
            return Optional.of(new GuardianReedglassSoloRoster(world,trust,room,reviewLate(Files.readAllBytes(manifest)),permit,independentPin));
        }catch(IOException|NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private GuardianMultiArena.Scope worldScope(){
        return permit.stage()==null?WORLD_SCOPE:GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope;
    }
    boolean acceptsReviewKey(String exact){return exact!=null&&(!(room instanceof GuardianReedglassSoloSeatAuthority seat)||!exact.equals(seat.keyPin()))&&(permit.stage()==null||exact.equals(permit.reviewKeyPin()));}
    private String block(Cell c){
        var chunk=world.method_14178().method_21730(c.x()>>4,c.z()>>4);
        if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(c.x(),c.y(),c.z()));
        return state.method_26227().method_15769()?class_7923.field_41175.method_10221(state.method_26204()).toString():null;
    }
    private boolean ready(class_3222 p,Object session,PlayerPartyStore party,Pokemon mon,GuardianMultiEvidence.Specimen g){
        try{
            if(!permit.expires().isAfter(Instant.now())||!trust.installed(world,permit.deployment(),worldScope())||!trust.authenticated(p,session)||
                !permit.player().equals(p.method_5667())||!p.method_24828()||BattleRegistry.getBattleByParticipatingPlayer(p)!=null||
                !matches(geo,this::block)||!room.current(permit,p,session,mon,g)||party==null||mon==null||
                Cobblemon.INSTANCE.getStorage().getParty(p)!=party||!party.getPlayerUUID().equals(permit.player())||
                !permit.lead().equals(mon.getUuid())||!permit.player().equals(mon.getOwnerUUID())||mon.isBattleClone()||
                mon.getCurrentHealth()<=0||!GuardianMultiRoster.alphaLeadLevel(mon.getLevel())||mon.getForm()!=mon.getSpecies().getStandardForm()||mon.getMoveSet().getMoves().isEmpty()||
                !GuardianMultiEvidence.wild(g,world,"reedglass")||g.entity().isBattling()||!"waterabsorb".equals(g.pokemon().getAbility().getName())||
                !permit.guardianEntity().equals(g.entity().method_5667())||!permit.guardian().equals(g.pokemon().getUuid()))return false;
            var pc=geo.player();var wc=geo.guardian();var e=g.entity();
            if(Math.abs(p.method_23317()-pc.x()-.5)>.34||Math.abs(p.method_23318()-pc.y())>.075||Math.abs(p.method_23321()-pc.z()-.5)>.34||
                Math.abs(e.method_23317()-wc.x()-.5)>.4||Math.abs(e.method_23318()-wc.y())>.075||Math.abs(e.method_23321()-wc.z()-.5)>.4)return false;
            int count=0;
            for(var sample:party)if(sample!=null&&sample.getUuid().equals(mon.getUuid())){if(sample!=mon)return false;count++;}
            var leadEntity=mon.getEntity();
            return count==1&&(leadEntity==null||(!leadEntity.isBattling()&&leadEntity.getPokemon()==mon&&leadEntity.method_37908()==world));
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    Optional<Prepared> prepare(class_3222 p,Object session,PlayerPartyStore party,Pokemon mon,GuardianMultiEvidence.Specimen g){
        if(spent||!ready(p,session,party,mon,g))return Optional.empty();
        spent=true;
        try{
            var std=BattleFormat.Companion.getGEN_9_SINGLES();
            var format=std.copy(std.getMod(),std.getBattleType(),new HashSet<>(std.getRuleSet()),std.getGen(),std.getAdjustLevel());
            if(!GuardianEvidence.soloFormat(std,format,format.getBattleType().getActorsPerSide(),format.getBattleType().getSlotsPerActor()))
                return Optional.empty();
            var player=new PlayerBattleActor(p.method_5667(),List.of(BattlePokemon.Companion.playerOwned(mon)));
            float distance=Cobblemon.INSTANCE.getConfig().getDefaultFleeDistance();
            if(!Float.isFinite(distance)||distance<=0)return Optional.empty();
            var wild=new PokemonBattleActor(g.pokemon().getUuid(),new BattlePokemon(g.pokemon(),g.pokemon(),new ArrayList<>(),new ArrayList<>()),distance,new RandomBattleAI());
            if(player.getEntity()!=p||wild.getEntity()!=g.entity()||player.getPokemonList().size()!=1||
                player.getPokemonList().getFirst().getOriginalPokemon()!=mon||wild.getPokemon().getOriginalPokemon()!=g.pokemon()||
                !ready(p,session,party,mon,g))return Optional.empty();
            var binding=new GuardianEvidence.Binding(permit.run(),"minecraft:overworld",permit.guardianEntity(),permit.guardian(),Set.of(permit.player()),permit.expires());
            prepared=new Prepared(permit,binding,format,new BattleSide(player),new BattleSide(wild),p,session,party,mon,g);
            return Optional.of(prepared);
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    boolean stillReady(Prepared p){
        return spent&&p!=null&&p==prepared&&p.permit()==permit&&ready(p.player(),p.session(),p.party(),p.lead(),p.guardian());
    }
    boolean terminalCurrent(Prepared p){
        try{return p!=null&&p==prepared&&permit.expires().isAfter(Instant.now())&&
            trust.installed(world,permit.deployment(),worldScope())&&trust.authenticated(p.player(),p.session())&&
            room.current(permit,p.player(),p.session(),p.lead(),p.guardian());}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    Optional<LimitedScenarioPlan> prepareLimitedScenario(boolean explicit,class_3222 p,Object session,PlayerPartyStore party,Pokemon mon,
        GuardianMultiEvidence.Specimen g,GuardianLimitedRootScenarioAffordance scenarioHost,GuardianLimitedRootScenarioAffordance.Prepared scenario){
        if(!explicit||spent||scenarioHost==null||scenario==null||!ready(p,session,party,mon,g)||
            !scenarioHost.matchesSolo(scenario,permit,world,p,session,mon,true))return Optional.empty();
        spent=true;
        try{
            var std=BattleFormat.Companion.getGEN_9_SINGLES();
            var format=std.copy(std.getMod(),std.getBattleType(),new HashSet<>(std.getRuleSet()),std.getGen(),std.getAdjustLevel());
            if(!GuardianEvidence.soloFormat(std,format,format.getBattleType().getActorsPerSide(),format.getBattleType().getSlotsPerActor()))return Optional.empty();
            var bp=scenario.copy().record();var actor=new PlayerBattleActor(p.method_5667(),List.of(bp));
            if(bp.getOriginalPokemon()!=mon||bp.getEffectedPokemon()==mon||actor.getEntity()!=p||actor.getPokemonList().size()!=1||
                actor.getPokemonList().getFirst()!=bp)return Optional.empty();
            float distance=Cobblemon.INSTANCE.getConfig().getDefaultFleeDistance();
            if(!Float.isFinite(distance)||distance<=0)return Optional.empty();
            var wild=new PokemonBattleActor(g.pokemon().getUuid(),new BattlePokemon(g.pokemon(),g.pokemon(),new ArrayList<>(),new ArrayList<>()),distance,new RandomBattleAI());
            if(wild.getEntity()!=g.entity()||wild.getPokemon().getOriginalPokemon()!=g.pokemon()||
                !ready(p,session,party,mon,g)||!scenarioHost.matchesSolo(scenario,permit,world,p,session,mon,true))return Optional.empty();
            var binding=new GuardianEvidence.Binding(permit.run(),"minecraft:overworld",permit.guardianEntity(),permit.guardian(),Set.of(permit.player()),permit.expires());
            scenarioPlan=new LimitedScenarioPlan(permit,binding,format,new BattleSide(actor),new BattleSide(wild),p,session,party,mon,g,scenarioHost,scenario);
            return Optional.of(scenarioPlan);
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    boolean scenarioReady(LimitedScenarioPlan p){
        return spent&&p!=null&&p==scenarioPlan&&p.permit()==permit&&ready(p.player(),p.session(),p.party(),p.lead(),p.guardian())&&
            p.affordance().matchesSolo(p.scenario(),permit,world,p.player(),p.session(),p.lead(),true);
    }
    boolean scenarioCurrent(LimitedScenarioPlan p){
        try{return p!=null&&p==scenarioPlan&&permit.expires().isAfter(Instant.now())&&trust.installed(world,permit.deployment(),worldScope())&&
            trust.authenticated(p.player(),p.session())&&room.current(permit,p.player(),p.session(),p.lead(),p.guardian())&&
            p.affordance().matchesSolo(p.scenario(),permit,world,p.player(),p.session(),p.lead(),false);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean scenarioKeyDistinct(LimitedScenarioPlan p,String pin){
        return p!=null&&p==scenarioPlan&&pin!=null&&!pin.equals(approvalKeyPin)&&!pin.equals(trust.installationKeyPin())&&
            !pin.equals(p.affordance().approvalKeyPin())&&(!(room instanceof GuardianReedglassSoloSeatAuthority seat)||!pin.equals(seat.keyPin()))&&(permit.reviewKeyPin()==null||!pin.equals(permit.reviewKeyPin()));
    }
    class_3218 world(){return world;}
    String approvalKeyPin(){return approvalKeyPin;}
    String installationKeyPin(){return trust.installationKeyPin();}
}
