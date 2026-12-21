package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.moves.*;
import com.cobblemon.mod.common.api.moves.categories.DamageCategories;
import com.cobblemon.mod.common.battles.MoveTarget;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import com.cobblemon.mod.common.pokemon.properties.UncatchableProperty;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Unapproved F003 battle-only scenario affordance for an otherwise
 * Splash-only root. No canonical skill, saved move, actual battle or XP. */
final class GuardianMagikarpScenarioAffordance {
    static final String FORMAT="ORIGINS-REEDGLASS-F003-BATTLE-ONLY-AFFORDANCE-1";
    record Permit(UUID deployment,String run,UUID player,UUID original,Instant expires){}
    record Stamp(int slot,String name,int pp,int maxPp,int raised){}
    interface Room {
        /** Independently signed original linked character/root, solo run,
         * and explicit choice to enter a no-native-XP scenario. */
        boolean current(Permit permit,class_3218 world,class_3222 player,Object exactSession,Pokemon original);
    }
    record Prepared(Permit permit,Pokemon original,MoveSet originalMoves,List<Stamp> snapshot,
                    BattlePokemon battleRecord,Pokemon clonePokemon,int temporarySlot,String packedSha256){}
    private final class_3218 world;
    private final GuardianMultiInstalledWorldTrust trust;
    private final Room room;
    private final Permit permit;
    private boolean spent;
    private Prepared prepared;
    private GuardianMagikarpScenarioAffordance(class_3218 w,GuardianMultiInstalledWorldTrust t,Room r,Permit p){world=w;trust=t;room=r;permit=p;}
    private static UUID id(String s){
        var u=UUID.fromString(s);if(!u.toString().equals(s)||u.equals(new UUID(0,0)))throw new IllegalArgumentException();
        return u;
    }
    static Permit verify(byte[] key,byte[] raw,String mac,Instant now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>2048||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=11||!v[0].equals(FORMAT)||!v[2].matches("[a-f0-9]{32}")||!v[3].equals(GuardianReedglassSoloRoster.MAP)||
                !v[4].equals(GuardianReedglassSoloRoster.PIN)||!v[7].equals("F003")||!v[8].equals("tackle")||
                !v[9].matches("[1-9][0-9]{0,10}")||!v[10].equals("explicit-clone-only-no-native-xp-no-reward"))return null;
            var ids=List.of(id(v[1]),id(v[5]),id(v[6]));var expiry=Instant.ofEpochSecond(Long.parseLong(v[9]));
            if(new HashSet<>(ids).size()!=3||!expiry.isAfter(now)||expiry.isAfter(now.plusSeconds(900)))return null;
            return new Permit(ids.get(0),v[2],ids.get(1),ids.get(2),expiry);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static boolean splashOnly(List<Stamp> slots){
        if(slots==null||slots.size()!=1)return false;
        var s=slots.getFirst();
        return s!=null&&s.slot()>=0&&s.slot()<4&&"splash".equals(s.name())&&s.pp()>=0&&s.pp()<=s.maxPp()&&s.maxPp()>0&&s.raised()>=0&&s.raised()<=3;
    }
    static int emptySlot(List<Stamp> slots){
        if(!splashOnly(slots))return -1;
        for(int n=0;n<4;n++)if(n!=slots.getFirst().slot())return n;
        return -1;
    }
    static boolean isolatedIds(UUID original,UUID cloned){return original!=null&&cloned!=null&&!original.equals(cloned)&&!cloned.equals(new UUID(0,0));}
    static boolean exactTemporaryShape(List<Stamp> old,List<Stamp> changed,int slot,boolean allowSpent){
        if(!splashOnly(old)||slot!=emptySlot(old)||changed==null||changed.size()!=2)return false;
        var o=old.getFirst();
        var a=changed.stream().filter(s->s.slot()==o.slot()).findFirst().orElse(null);
        var b=changed.stream().filter(s->s.slot()==slot).findFirst().orElse(null);
        return a!=null&&b!=null&&a.name().equals("splash")&&a.maxPp()==o.maxPp()&&a.raised()==o.raised()&&
            (allowSpent?a.pp()>=0&&a.pp()<=o.pp():a.pp()==o.pp())&&
            b.name().equals("tackle")&&b.maxPp()==35&&b.raised()==0&&(allowSpent?b.pp()>=0&&b.pp()<=35:b.pp()==35);
    }
    static boolean packedScenario(String packed,UUID original,UUID clone){
        if(packed==null||!isolatedIds(original,clone)||packed.contains(original.toString())||!packed.contains(clone.toString()))return false;
        int matches=0;
        for(String field:packed.split("\\|",-1)){
            var parts=field.split(",",-1);
            if(parts.length==2&&new HashSet<>(Arrays.asList(parts)).equals(Set.of("splash","tackle")))matches++;
        }
        return matches==1;
    }
    private static List<Stamp> read(MoveSet ms){
        var cells=ms.getMovesWithNulls();if(cells.size()!=4)throw new IllegalStateException("incorrect native slots");
        var out=new ArrayList<Stamp>();
        for(int slot=0;slot<4;slot++){
            var move=cells.get(slot);
            if(move!=null)out.add(new Stamp(slot,move.getName(),move.getCurrentPp(),move.getMaxPp(),move.getRaisedPpStages()));
        }
        return List.copyOf(out);
    }
    static Optional<GuardianMagikarpScenarioAffordance> openReviewed(boolean explicit,class_3218 world,GuardianMultiInstalledWorldTrust trust,Room room,
            byte[] key,String independentPin,byte[] raw,String mac){
        try{
            if(!explicit||world==null||trust==null||room==null||key==null||independentPin==null||
                trust.installationKeyPin().equals(independentPin)||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(independentPin))
                return Optional.empty();
            var p=verify(key,raw,mac,Instant.now());
            if(p==null||!trust.installed(world,p.deployment(),GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope))return Optional.empty();
            return Optional.of(new GuardianMagikarpScenarioAffordance(world,trust,room,p));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private boolean current(class_3222 p,Object session,Pokemon original){
        try{
            if(p==null||original==null)return false;
            var party=Cobblemon.INSTANCE.getStorage().getParty(p);int found=0;
            for(var sample:party)if(sample!=null&&sample.getUuid().equals(original.getUuid())){if(sample!=original)return false;found++;}
            return found==1&&party.getPlayerUUID().equals(permit.player())&&permit.expires().isAfter(Instant.now())&&trust.installed(world,permit.deployment(),GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope)&&
            trust.authenticated(p,session)&&permit.player().equals(p.method_5667())&&original!=null&&permit.original().equals(original.getUuid())&&
            permit.player().equals(original.getOwnerUUID())&&original.getSpecies().getResourceIdentifier().toString().equals("cobblemon:magikarp")&&
            original.getForm()==original.getSpecies().getStandardForm()&&original.getLevel()>=1&&original.getLevel()<=10&&
            !original.isBattleClone()&&original.getCurrentHealth()>0&&original.getStatus()==null&&original.heldItem().method_7960()&&original.getEntity()==null&&room.current(permit,world,p,session,original);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    private static boolean stockTackle(MoveTemplate t){
        return t!=null&&"tackle".equals(t.getName())&&t.getPower()==40&&t.getAccuracy()==100&&t.getPp()==35&&t.getPriority()==0&&
            "normal".equalsIgnoreCase(t.getElementalType().getName())&&t.getDamageCategory()==DamageCategories.INSTANCE.getPHYSICAL()&&t.getTarget()==MoveTarget.normal;
    }
    private static boolean noAlias(MoveSet original,MoveSet clone){
        if(original==clone)return false;
        for(var a:original.getMovesWithNulls())for(var b:clone.getMovesWithNulls())if(a!=null&&a==b)return false;
        return true;
    }
    /** Shared isolated stock clone utility for the separately scoped and
     * finite two-root scenario review. No saved owner mutation. */
    record LimitedCopy(Pokemon original,MoveSet originalMoves,List<Stamp> snapshot,BattlePokemon record,
                       Pokemon clonePokemon,int slot,String originalName,String temporaryName,int maximumPp,int charges,String packedSha256){}
    static boolean statusOnly(List<Stamp> cells,String name){
        if(cells==null||cells.size()!=1||name==null)return false;
        var x=cells.getFirst();
        return x!=null&&x.slot()>=0&&x.slot()<4&&name.equals(x.name())&&x.maxPp()>0&&x.pp()>=0&&x.pp()<=x.maxPp()&&x.raised()>=0&&x.raised()<=3;
    }
    static int vacant(List<Stamp> cells,String name){
        if(!statusOnly(cells,name))return -1;
        for(int n=0;n<4;n++)if(n!=cells.getFirst().slot())return n;
        return -1;
    }
    static boolean limitedShape(List<Stamp> original,List<Stamp> clone,int slot,String status,String temporary,int max,int charges,boolean spent){
        if(!statusOnly(original,status)||slot!=vacant(original,status)||clone==null||clone.size()!=2||max<=0||charges<1||charges>max||status.equals(temporary))return false;
        var o=original.getFirst();var a=clone.stream().filter(x->x.slot()==o.slot()).findFirst().orElse(null);
        var b=clone.stream().filter(x->x.slot()==slot).findFirst().orElse(null);
        return a!=null&&b!=null&&status.equals(a.name())&&temporary.equals(b.name())&&a.maxPp()==o.maxPp()&&a.raised()==o.raised()&&
            (spent?a.pp()>=0&&a.pp()<=o.pp():a.pp()==o.pp())&&b.maxPp()==max&&b.raised()==0&&
            (spent?b.pp()>=0&&b.pp()<=charges:b.pp()==charges);
    }
    static boolean packedExpected(String packed,UUID original,UUID clone,String status,String temporary){
        if(packed==null||!isolatedIds(original,clone)||status==null||temporary==null||status.equals(temporary)||
            packed.contains(original.toString())||!packed.contains(clone.toString()))return false;
        int matched=0;
        for(String field:packed.split("\\|",-1)){
            var parts=field.split(",",-1);
            if(parts.length==2&&new HashSet<>(Arrays.asList(parts)).equals(Set.of(status,temporary)))matched++;
        }
        return matched==1;
    }
    static Optional<LimitedCopy> copyOnly(Pokemon original,String status,MoveTemplate move,int charges){
        try{
            if(original==null||move==null||original.isBattleClone()||original.getEntity()!=null||original.getCurrentHealth()<=0||
                !original.heldItem().method_7960()||charges<1||charges>move.getPp())return Optional.empty();
            var saved=original.getMoveSet();var before=read(saved);int slot=vacant(before,status);
            if(slot<0)return Optional.empty();
            var bp=BattlePokemon.Companion.safeCopyOf(original);var clone=bp.getEffectedPokemon();
            if(bp.getOriginalPokemon()!=original||clone==original||!isolatedIds(original.getUuid(),clone.getUuid())||!bp.getUuid().equals(clone.getUuid())||
                !clone.isBattleClone()||!UncatchableProperty.INSTANCE.uncatchable().matches(clone)||
                clone.getStoreCoordinates().get()!=null||clone.getEntity()!=null||bp.getMoveSet()!=clone.getMoveSet()||
                !noAlias(saved,clone.getMoveSet())||!before.equals(read(saved))||!before.equals(read(clone.getMoveSet()))||
                clone.getSpecies()!=original.getSpecies()||clone.getForm()!=original.getForm()||clone.getLevel()!=original.getLevel()||
                clone.getCurrentHealth()!=original.getCurrentHealth()||clone.getMaxHealth()!=original.getMaxHealth()||
                !clone.getAbility().getName().equals(original.getAbility().getName())||!clone.heldItem().method_7960())return Optional.empty();
            // Stock MoveTemplate's native create(currentPP) does not change max PP.
            clone.getMoveSet().setMove(slot,move.create(charges));
            if(original.getMoveSet()!=saved||!before.equals(read(saved))||!noAlias(saved,clone.getMoveSet())||
               !limitedShape(before,read(clone.getMoveSet()),slot,status,move.getName(),move.getPp(),charges,false))return Optional.empty();
            var packed=BattleRegistry.INSTANCE.packTeam(List.of(bp));
            if(!packedExpected(packed,original.getUuid(),clone.getUuid(),status,move.getName())||!before.equals(read(saved)))return Optional.empty();
            var digest=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(packed.getBytes(StandardCharsets.UTF_8)));
            return Optional.of(new LimitedCopy(original,saved,before,bp,clone,slot,status,move.getName(),move.getPp(),charges,digest));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static boolean limitedStillIsolated(LimitedCopy v,boolean spent){
        try{
            if(v==null||v.original().getMoveSet()!=v.originalMoves()||!v.snapshot().equals(read(v.originalMoves()))||
                v.record().getOriginalPokemon()!=v.original()||v.record().getEffectedPokemon()!=v.clonePokemon()||
                !isolatedIds(v.original().getUuid(),v.clonePokemon().getUuid())||!v.clonePokemon().isBattleClone()||
                !UncatchableProperty.INSTANCE.uncatchable().matches(v.clonePokemon())||v.clonePokemon().getStoreCoordinates().get()!=null||
                !noAlias(v.originalMoves(),v.clonePokemon().getMoveSet())||
                !limitedShape(v.snapshot(),read(v.clonePokemon().getMoveSet()),v.slot(),v.originalName(),v.temporaryName(),v.maximumPp(),v.charges(),spent))return false;
            var packed=BattleRegistry.INSTANCE.packTeam(List.of(v.record()));
            if(!packedExpected(packed,v.original().getUuid(),v.clonePokemon().getUuid(),v.originalName(),v.temporaryName()))return false;
            return spent||HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(packed.getBytes(StandardCharsets.UTF_8))).equals(v.packedSha256());
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
    /** Other original partners also get an unchanged stock safe copy in a
     * no-native-XP rehearsal; only the signed blocked root may add a move. */
    record StockCopy(Pokemon original,MoveSet originalMoves,List<Stamp> snapshot,BattlePokemon record,
                     Pokemon clonePokemon,String packedSha256){}
    static boolean stockShape(List<Stamp> original,List<Stamp> clone,boolean spent){
        if(original==null||clone==null||original.isEmpty()||original.size()!=clone.size()||original.size()>4)return false;
        Set<Integer> seen=new HashSet<>();
        for(var s:original){
            if(s==null||s.slot()<0||s.slot()>3||!seen.add(s.slot())||s.name()==null||s.maxPp()<=0||s.pp()<0||s.pp()>s.maxPp())return false;
            var c=clone.stream().filter(x->x!=null&&x.slot()==s.slot()).findFirst().orElse(null);
            if(c==null||!s.name().equals(c.name())||s.maxPp()!=c.maxPp()||s.raised()!=c.raised()||
                (spent?c.pp()<0||c.pp()>s.pp():c.pp()!=s.pp()))return false;
        }
        return true;
    }
    static boolean packedStock(String packed,UUID original,UUID clone,List<Stamp> moves){
        if(packed==null||!isolatedIds(original,clone)||packed.contains(original.toString())||!packed.contains(clone.toString())||moves==null||moves.isEmpty())return false;
        int count=0;String expected=String.join(",",moves.stream().map(Stamp::name).toList());
        for(String field:packed.split("\\|",-1))if(field.equals(expected))count++;
        return count==1;
    }
    static Optional<StockCopy> copyStock(Pokemon original){
        try{
            if(original==null||original.isBattleClone()||original.getEntity()!=null||original.getCurrentHealth()<=0||
                original.getStatus()!=null||!original.heldItem().method_7960())return Optional.empty();
            var saved=original.getMoveSet();var before=read(saved);if(!stockShape(before,before,false))return Optional.empty();
            var bp=BattlePokemon.Companion.safeCopyOf(original);var clone=bp.getEffectedPokemon();
            if(bp.getOriginalPokemon()!=original||clone==original||!isolatedIds(original.getUuid(),clone.getUuid())||!bp.getUuid().equals(clone.getUuid())||
                !clone.isBattleClone()||!UncatchableProperty.INSTANCE.uncatchable().matches(clone)||clone.getStoreCoordinates().get()!=null||clone.getEntity()!=null||
                bp.getMoveSet()!=clone.getMoveSet()||!noAlias(saved,clone.getMoveSet())||!before.equals(read(saved))||
                !stockShape(before,read(clone.getMoveSet()),false)||clone.getSpecies()!=original.getSpecies()||clone.getForm()!=original.getForm()||
                clone.getLevel()!=original.getLevel()||clone.getCurrentHealth()!=original.getCurrentHealth()||clone.getMaxHealth()!=original.getMaxHealth()||
                !clone.getAbility().getName().equals(original.getAbility().getName())||!clone.heldItem().method_7960())return Optional.empty();
            var packed=BattleRegistry.INSTANCE.packTeam(List.of(bp));
            if(!packedStock(packed,original.getUuid(),clone.getUuid(),before)||!before.equals(read(saved)))return Optional.empty();
            return Optional.of(new StockCopy(original,saved,before,bp,clone,HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(packed.getBytes(StandardCharsets.UTF_8)))));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static boolean stockStillIsolated(StockCopy v,boolean spent){
        try{
            if(v==null||v.original().getMoveSet()!=v.originalMoves()||!v.snapshot().equals(read(v.originalMoves()))||
                v.record().getOriginalPokemon()!=v.original()||v.record().getEffectedPokemon()!=v.clonePokemon()||
                !isolatedIds(v.original().getUuid(),v.clonePokemon().getUuid())||!v.clonePokemon().isBattleClone()||
                !UncatchableProperty.INSTANCE.uncatchable().matches(v.clonePokemon())||v.clonePokemon().getStoreCoordinates().get()!=null||
                !noAlias(v.originalMoves(),v.clonePokemon().getMoveSet())||!stockShape(v.snapshot(),read(v.clonePokemon().getMoveSet()),spent))return false;
            var packed=BattleRegistry.INSTANCE.packTeam(List.of(v.record()));
            return packedStock(packed,v.original().getUuid(),v.clonePokemon().getUuid(),v.snapshot())&&
                (spent||HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(packed.getBytes(StandardCharsets.UTF_8))).equals(v.packedSha256()));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return false;}
    }
    /** Real stock safe-copy code is called only by a future explicit scenario
     * authority. It generates a fresh BattleClone UUID; never modifies a
     * stored Pokémon or assigns a new move to any native family record. */
    Optional<Prepared> prepare(class_3222 p,Object exactSession,Pokemon original){
        if(spent||!current(p,exactSession,original))return Optional.empty();
        spent=true;
        try{
            var old=original.getMoveSet();var before=read(old);int slot=emptySlot(before);
            if(slot<0)return Optional.empty();
            var tackle=Moves.getByName("tackle");
            if(!stockTackle(tackle))return Optional.empty();
            var bp=BattlePokemon.Companion.safeCopyOf(original);var clone=bp.getEffectedPokemon();
            if(bp.getOriginalPokemon()!=original||clone==original||!isolatedIds(original.getUuid(),clone.getUuid())||!bp.getUuid().equals(clone.getUuid())||
                !clone.isBattleClone()||!UncatchableProperty.INSTANCE.uncatchable().matches(clone)||
                clone.getStoreCoordinates().get()!=null||clone.getEntity()!=null||bp.getMoveSet()!=clone.getMoveSet()||
                !noAlias(old,clone.getMoveSet())||!before.equals(read(old))||!before.equals(read(clone.getMoveSet()))||
                clone.getLevel()!=original.getLevel()||clone.getSpecies()!=original.getSpecies()||clone.getForm()!=original.getForm()||
                clone.getCurrentHealth()!=original.getCurrentHealth()||clone.getMaxHealth()!=original.getMaxHealth()||
                !clone.getAbility().getName().equals(original.getAbility().getName())||!clone.heldItem().method_7960())return Optional.empty();
            // Only the isolated effected battle record gains an ordinary
            // stock move; native F003 natural level-up learnset stays Splash.
            clone.getMoveSet().setMove(slot,tackle.create());
            if(original.getMoveSet()!=old||!before.equals(read(old))||!noAlias(old,clone.getMoveSet())||
                !exactTemporaryShape(before,read(clone.getMoveSet()),slot,false)||!current(p,exactSession,original))return Optional.empty();
            var packed=BattleRegistry.INSTANCE.packTeam(List.of(bp));
            if(!packedScenario(packed,original.getUuid(),clone.getUuid())||!before.equals(read(old)))return Optional.empty();
            var digest=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(packed.getBytes(StandardCharsets.UTF_8)));
            prepared=new Prepared(permit,original,old,before,bp,clone,slot,digest);return Optional.of(prepared);
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    /** Future scenario observer may recheck at native start/terminal;
     * no native award/dispatch or canonical approval comes from this class. */
    boolean stillIsolated(Prepared v){
        try{return v!=null&&v==prepared&&v.original().getMoveSet()==v.originalMoves()&&v.snapshot().equals(read(v.originalMoves()))&&
            v.battleRecord().getOriginalPokemon()==v.original()&&v.battleRecord().getEffectedPokemon()==v.clonePokemon()&&
            isolatedIds(v.original().getUuid(),v.clonePokemon().getUuid())&&v.clonePokemon().isBattleClone()&&
            v.clonePokemon().getStoreCoordinates().get()==null&&noAlias(v.originalMoves(),v.clonePokemon().getMoveSet())&&
            exactTemporaryShape(v.snapshot(),read(v.clonePokemon().getMoveSet()),v.temporarySlot(),true)&&
            packedScenario(BattleRegistry.INSTANCE.packTeam(List.of(v.battleRecord())),v.original().getUuid(),v.clonePokemon().getUuid());}
        catch(RuntimeException|LinkageError denied){return false;}
    }
}
