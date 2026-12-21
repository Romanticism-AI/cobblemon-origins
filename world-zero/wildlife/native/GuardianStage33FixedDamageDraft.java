package origins.nativeproof;

import com.cobblemon.mod.common.api.moves.MoveSet;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Two fixed-damage moves are only a provisional mandatory guardian availability
 * alternative. Never changes a saved move, a wild battle, another root or a
 * native battle format; no actual reviewed host or registration is supplied. */
final class GuardianStage33FixedDamageDraft {
    static final String FORMAT="ORIGINS-STAGE33-FIXED-DAMAGE-GUARDIAN-COPY-PROPOSAL-1";
    record Rule(String root,String species,String move){}
    static final Map<String,Rule> RULES=Map.of(
        "F009",new Rule("F009","cobblemon:buizel","sonicboom"),
        "F063",new Rule("F063","cobblemon:axew","dragonrage"),
        "F068",new Rule("F068","cobblemon:deino","dragonrage"),
        "F072",new Rule("F072","cobblemon:gible","dragonrage"));
    static final Set<String> SITES=Set.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass","whiteout","thunderhead","ashencrown");
    record Permit(Map<String,String> scope,String run,String site,String player,String session,String original,Rule rule,long issued,long expires){}
    interface Room {
        /** Independent exact Stage33 installed-world and authenticated native
         * session, mandatory original roster/linked root, explicit copy terms. */
        boolean current(Permit p,class_3218 w,class_3222 player,Object nativeSession,Pokemon original);
    }
    record Prepared(Permit permit,GuardianMagikarpScenarioAffordance.StockCopy base,List<GuardianMagikarpScenarioAffordance.Stamp> filtered,String packedSha256){}
    private final Permit permit;private final class_3218 world;private final Room room;
    private boolean spent;
    private GuardianStage33FixedDamageDraft(Permit p,class_3218 w,Room r){permit=p;world=w;room=r;}
    static Permit verify(byte[] key,byte[] raw,String mac,Map<String,String> scope,long now){
        try{
            if(!Stage33NativeEventSpool.exactScope(scope)||now<0||key==null||key.length<32||raw==null||raw.length>4096||
                mac==null||!mac.matches("[0-9a-f]{64}")||!MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=16||!v[0].equals(FORMAT)||!v[1].equals(scope.get("deployment"))||!v[2].equals(scope.get("world"))||
                !v[3].equals(scope.get("archive"))||!v[4].equals(scope.get("stage"))||!v[5].equals(scope.get("packset"))||!v[6].equals(scope.get("policy"))||
                !SITES.contains(v[8])||!v[13].matches("0|[1-9][0-9]{0,9}")||!v[14].matches("[1-9][0-9]{0,9}")||
                !v[15].equals("explicit-mandatory-guardian-copy-no-native-xp-no-reward"))return null;
            var ids=List.of(v[1],v[2],v[7],v[9],v[10],v[11]);
            if(ids.stream().anyMatch(x->!Stage33NativeEventSpool.id(x))||new HashSet<>(ids).size()!=ids.size())return null;
            var r=RULES.get(v[12]);if(r==null)return null;long issued=Long.parseLong(v[13]),expires=Long.parseLong(v[14]);
            if(expires>Integer.MAX_VALUE||issued>now||expires<=now||expires-issued>12000)return null;
            return new Permit(Map.copyOf(scope),v[7],v[8],v[9],v[10],v[11],r,issued,expires);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static Optional<GuardianStage33FixedDamageDraft> reviewedOnly(boolean explicit,class_3218 world,Room room,Map<String,String> scope,
        byte[] key,byte[] raw,String mac,String pin,String independentDeploymentPin){
        try{
            if(!explicit||world==null||room==null||key==null||pin==null||independentDeploymentPin==null||pin.equals(independentDeploymentPin)||
                !independentDeploymentPin.matches("[0-9a-f]{64}")||!world.method_8503().method_18854()||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(pin))return Optional.empty();
            var p=verify(key,raw,mac,scope,world.method_8510());
            return p==null?Optional.empty():Optional.of(new GuardianStage33FixedDamageDraft(p,world,room));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static List<GuardianMagikarpScenarioAffordance.Stamp> filtered(Rule rule,List<GuardianMagikarpScenarioAffordance.Stamp> original){
        if(rule==null||!RULES.containsValue(rule)||original==null||!GuardianMagikarpScenarioAffordance.stockShape(original,original,false))return List.of();
        var removed=original.stream().filter(x->rule.move().equals(x.name())).count();
        if(removed!=1)return List.of();
        var remaining=original.stream().filter(x->!rule.move().equals(x.name())).toList();
        return remaining.isEmpty()||remaining.stream().noneMatch(x->x.pp()>0)||remaining.stream().anyMatch(x->Set.of("dragonrage","sonicboom").contains(x.name()))?List.of():remaining;
    }
    private static List<GuardianMagikarpScenarioAffordance.Stamp> read(MoveSet set){
        var x=new ArrayList<GuardianMagikarpScenarioAffordance.Stamp>();var slots=set.getMovesWithNulls();if(slots.size()!=4)return List.of();
        for(int i=0;i<slots.size();i++){var m=slots.get(i);if(m!=null)x.add(new GuardianMagikarpScenarioAffordance.Stamp(i,m.getName(),m.getCurrentPp(),m.getMaxPp(),m.getRaisedPpStages()));}
        return List.copyOf(x);
    }
    private static String hex(UUID id){return id.toString().replace("-","");}
    Optional<Prepared> prepare(class_3222 player,Object session,Pokemon original){
        if(spent)return Optional.empty();
        try{
            if(player==null||session==null||original==null||!world.method_8503().method_18854()||world.method_8510()<permit.issued()||world.method_8510()>=permit.expires()||
                !permit.player().equals(hex(player.method_5667()))||!permit.original().equals(hex(original.getUuid()))||!player.method_5667().equals(original.getOwnerUUID())||
                !permit.rule().species().equals(original.getSpecies().getResourceIdentifier().toString())||original.getLevel()<1||original.getLevel()>10||
                original.getForm()!=original.getSpecies().getStandardForm()||!room.current(permit,world,player,session,original))return Optional.empty();
            var before=read(original.getMoveSet());var expected=filtered(permit.rule(),before);if(expected.isEmpty())return Optional.empty();
            // Genuine remaining native damaging stock move required; the rule
            // cannot turn a valid linked root into a status-only hard lock.
            if(original.getMoveSet().getMoves().stream().filter(m->!permit.rule().move().equals(m.getName()))
                .noneMatch(m->m.getCurrentPp()>0&&m.getTemplate().getPower()>0))return Optional.empty();
            spent=true;
            var stock=GuardianMagikarpScenarioAffordance.copyStock(original).orElse(null);
            if(stock==null||!before.equals(stock.snapshot()))return Optional.empty();
            var clone=stock.clonePokemon();
            for(var stamp:before)if(permit.rule().move().equals(stamp.name()))clone.getMoveSet().setMove(stamp.slot(),null);
            if(!originalSafe(stock,expected,false)||!room.current(permit,world,player,session,original))return Optional.empty();
            var packed=BattleRegistry.INSTANCE.packTeam(List.of(stock.record()));
            if(!GuardianMagikarpScenarioAffordance.packedStock(packed,original.getUuid(),clone.getUuid(),expected))return Optional.empty();
            return Optional.of(new Prepared(permit,stock,expected,HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(packed.getBytes(StandardCharsets.UTF_8)))));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static boolean stillIsolated(Prepared p,boolean spent){
        try{
            if(p==null||p.permit()==null||!p.filtered().equals(filtered(p.permit().rule(),p.base().snapshot()))||!originalSafe(p.base(),p.filtered(),spent))return false;
            var packed=BattleRegistry.INSTANCE.packTeam(List.of(p.base().record()));
            if(!GuardianMagikarpScenarioAffordance.packedStock(packed,p.base().original().getUuid(),p.base().clonePokemon().getUuid(),p.filtered()))return false;
            return spent||HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(packed.getBytes(StandardCharsets.UTF_8))).equals(p.packedSha256());
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
    private static boolean originalSafe(GuardianMagikarpScenarioAffordance.StockCopy v,List<GuardianMagikarpScenarioAffordance.Stamp> expected,boolean spent){
        if(v==null||v.original().getMoveSet()!=v.originalMoves()||!v.snapshot().equals(read(v.originalMoves()))||
            v.record().getOriginalPokemon()!=v.original()||v.record().getEffectedPokemon()!=v.clonePokemon()||
            !GuardianMagikarpScenarioAffordance.isolatedIds(v.original().getUuid(),v.clonePokemon().getUuid())||
            !v.clonePokemon().isBattleClone()||!UncatchableProperty.INSTANCE.uncatchable().matches(v.clonePokemon())||
            v.clonePokemon().getStoreCoordinates().get()!=null||v.originalMoves()==v.clonePokemon().getMoveSet())return false;
        for(var a:v.originalMoves().getMovesWithNulls())for(var b:v.clonePokemon().getMoveSet().getMovesWithNulls())if(a!=null&&a==b)return false;
        return GuardianMagikarpScenarioAffordance.stockShape(expected,read(v.clonePokemon().getMoveSet()),spent);
    }
}
