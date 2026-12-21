package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.moves.MoveTemplate;
import com.cobblemon.mod.common.api.moves.Moves;
import com.cobblemon.mod.common.api.moves.categories.DamageCategories;
import com.cobblemon.mod.common.battles.MoveTarget;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Limited scenario-only native stock action for the only two exact natural
 * no-damage Alpha roots; no persisted move, no class or admission grant. */
final class GuardianLimitedRootScenarioAffordance {
    static final String FORMAT="ORIGINS-LIMITED-ROOT-SCENARIO-NATIVE-REVIEW-1";
    static final String LATE_FORMAT="ORIGINS-LIMITED-ROOT-SCENARIO-LATE-STAGE-REVIEW-1";
    static final String CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String AUDIT="834728a353c29626dfadf6b38fcdf8c490f23935f733dd45ba3fd8bac6ccf692";
    static final String MAP=GuardianReedglassSoloRoster.MAP;
    enum Rule {
        MAGIKARP("F003","cobblemon:magikarp","Warrior","splash","tackle","normal",40,35,5,false,Set.of("reedglass","moraine","fulgar","cinderline")),
        ABRA("F007","cobblemon:abra","Mage","teleport","confusion","psychic",50,25,2,true,Set.of("moraine"));
        final String root,species,role,status,move,type;
        final int power,pp,charges;
        final boolean special;
        final Set<String> sites;
        Rule(String root,String species,String role,String status,String move,String type,int power,int pp,int charges,boolean special,Set<String> sites){
            this.root=root;this.species=species;this.role=role;this.status=status;this.move=move;this.type=type;this.power=power;this.pp=pp;this.charges=charges;this.special=special;this.sites=sites;
        }
    }
    static Rule rule(String root){for(var r:Rule.values())if(r.root.equals(root))return r;return null;}
    static String scope(String site){return "reedglass".equals(site)?GuardianReedglassSoloRoster.PIN:
        Set.of("moraine","fulgar","cinderline").contains(site)?GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope.manifest():null;}
    static String lateScope(String site){return "reedglass".equals(site)?GuardianReedglassSoloRoster.LATE_PIN:
        Set.of("moraine","fulgar","cinderline").contains(site)?GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.manifest():null;}
    record Permit(UUID deployment,String run,String site,String geometry,UUID player,UUID original,Rule rule,Instant expires,
                  GuardianMultiLateInstalledWorldTrust.Stage stage,String map){
        Permit(UUID deployment,String run,String site,String geometry,UUID player,UUID original,Rule rule,Instant expires){
            this(deployment,run,site,geometry,player,original,rule,expires,null,MAP);
        }
    }
    interface Room {
        /** Independent original frozen lead/admission/site and explicit
         * agreement to copied scenario terms. Never supplied here. */
        boolean current(Permit p,class_3218 world,class_3222 player,Object session,Pokemon original);
    }
    record Prepared(Permit permit,GuardianMagikarpScenarioAffordance.LimitedCopy copy){}
    private final class_3218 world;
    private final GuardianMultiApprovalProvider.WorldTrust trust;
    private final Room room;
    private final Permit permit;
    private final String approvalKeyPin;
    private boolean spent;
    private Prepared prepared;
    private GuardianLimitedRootScenarioAffordance(class_3218 w,GuardianMultiApprovalProvider.WorldTrust t,Room r,Permit p,String pin){world=w;trust=t;room=r;permit=p;approvalKeyPin=pin;}
    private static UUID id(String s){var x=UUID.fromString(s);if(!x.toString().equals(s)||x.equals(new UUID(0,0)))throw new IllegalArgumentException();return x;}
    static Permit verify(byte[] key,byte[] raw,String mac,Instant now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>2048||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=15||!v[0].equals(FORMAT)||!v[2].matches("[a-f0-9]{32}")||!v[4].equals(MAP)||
                !v[6].equals(CATALOG)||!v[7].equals(AUDIT)||!v[13].matches("[1-9][0-9]{0,10}")||
                !v[14].equals("explicit-finite-clone-only-no-native-xp-no-reward"))return null;
            var r=rule(v[10]);var geom=scope(v[3]);
            if(r==null||geom==null||!geom.equals(v[5])||!r.sites.contains(v[3])||!r.move.equals(v[11])||!Integer.toString(r.charges).equals(v[12]))return null;
            var ids=List.of(id(v[1]),id(v[8]),id(v[9]));var expiry=Instant.ofEpochSecond(Long.parseLong(v[13]));
            if(new HashSet<>(ids).size()!=3||!expiry.isAfter(now)||expiry.isAfter(now.plusSeconds(900)))return null;
            return new Permit(ids.get(0),v[2],v[3],geom,ids.get(1),ids.get(2),r,expiry);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static Permit verifyLate(byte[] key,byte[] raw,String mac,GuardianMultiLateInstalledWorldTrust.Stage stage,Instant now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>2048||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||stage==null||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            var map=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.mapGeometry();
            if(v.length!=18||!v[0].equals(LATE_FORMAT)||!v[2].matches("[a-f0-9]{32}")||!v[4].equals(map)||
                !v[6].equals(CATALOG)||!v[7].equals(AUDIT)||!v[13].matches("[1-9][0-9]{0,10}")||
                !v[14].equals("explicit-finite-clone-only-exact-stage-no-native-xp-no-reward")||
                !v[15].equals(stage.code)||!v[16].equals(stage.archive)||!v[17].equals(stage.packset))return null;
            var r=rule(v[10]);var geom=lateScope(v[3]);
            if(r==null||geom==null||!geom.equals(v[5])||!r.sites.contains(v[3])||!r.move.equals(v[11])||!Integer.toString(r.charges).equals(v[12]))return null;
            var ids=List.of(id(v[1]),id(v[8]),id(v[9]));var expiry=Instant.ofEpochSecond(Long.parseLong(v[13]));
            if(new HashSet<>(ids).size()!=3||!expiry.isAfter(now)||expiry.isAfter(now.plusSeconds(900)))return null;
            return new Permit(ids.get(0),v[2],v[3],geom,ids.get(1),ids.get(2),r,expiry,stage,map);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static Optional<GuardianLimitedRootScenarioAffordance> openReviewed(boolean explicit,class_3218 world,GuardianMultiInstalledWorldTrust trust,Room room,
        byte[] key,String independentPin,byte[] raw,String mac){
        try{
            if(!explicit||world==null||trust==null||room==null||key==null||independentPin==null||trust.installationKeyPin().equals(independentPin)||
                (room instanceof GuardianReedglassSoloSeatAuthority seat&&seat.keyPin().equals(independentPin))||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(independentPin))return Optional.empty();
            var p=verify(key,raw,mac,Instant.now());
            if(p==null||!trust.installed(world,p.deployment(),GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope))return Optional.empty();
            return Optional.of(new GuardianLimitedRootScenarioAffordance(world,trust,room,p,independentPin));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static Optional<GuardianLimitedRootScenarioAffordance> openLateReviewed(boolean explicit,class_3218 world,GuardianMultiLateInstalledWorldTrust trust,Room room,
        byte[] key,String independentPin,byte[] raw,String mac){
        try{
            if(!explicit||world==null||trust==null||room==null||key==null||independentPin==null||trust.installationKeyPin().equals(independentPin)||
                (room instanceof GuardianReedglassSoloSeatAuthority seat&&seat.keyPin().equals(independentPin))||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(independentPin))return Optional.empty();
            var p=verifyLate(key,raw,mac,trust.stage(),Instant.now());
            if(p==null||!trust.installed(world,p.deployment(),GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope))return Optional.empty();
            return Optional.of(new GuardianLimitedRootScenarioAffordance(world,trust,room,p,independentPin));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private GuardianMultiArena.Scope worldScope(){return permit.stage()==null?GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope:
        GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope;}
    private boolean current(class_3222 p,Object session,Pokemon original){
        try{
            if(p==null||original==null)return false;
            var r=permit.rule();var party=Cobblemon.INSTANCE.getStorage().getParty(p);int found=0;
            for(var sample:party)if(sample!=null&&sample.getUuid().equals(original.getUuid())){if(sample!=original)return false;found++;}
            return found==1&&party.getPlayerUUID().equals(permit.player())&&permit.expires().isAfter(Instant.now())&&
                trust.installed(world,permit.deployment(),worldScope())&&trust.authenticated(p,session)&&
                permit.player().equals(p.method_5667())&&permit.original().equals(original.getUuid())&&permit.player().equals(original.getOwnerUUID())&&
                r.species.equals(original.getSpecies().getResourceIdentifier().toString())&&original.getForm()==original.getSpecies().getStandardForm()&&
                original.getLevel()>=1&&original.getLevel()<=10&&!original.isBattleClone()&&original.getCurrentHealth()>0&&
                original.getStatus()==null&&original.heldItem().method_7960()&&original.getEntity()==null&&room.current(permit,world,p,session,original);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    private static boolean stock(Rule r,MoveTemplate t){
        return t!=null&&r.move.equals(t.getName())&&t.getPower()==r.power&&t.getPp()==r.pp&&t.getAccuracy()==100&&t.getPriority()==0&&
            r.type.equalsIgnoreCase(t.getElementalType().getName())&&t.getTarget()==MoveTarget.normal&&
            t.getDamageCategory()==(r.special?DamageCategories.INSTANCE.getSPECIAL():DamageCategories.INSTANCE.getPHYSICAL());
    }
    Optional<Prepared> prepare(class_3222 p,Object session,Pokemon original){
        if(spent||!current(p,session,original))return Optional.empty();
        spent=true;
        try{
            var r=permit.rule();var move=Moves.getByName(r.move);
            if(!stock(r,move))return Optional.empty();
            var copy=GuardianMagikarpScenarioAffordance.copyOnly(original,r.status,move,r.charges).orElse(null);
            if(copy==null||!current(p,session,original)||!GuardianMagikarpScenarioAffordance.limitedStillIsolated(copy,false))return Optional.empty();
            prepared=new Prepared(permit,copy);return Optional.of(prepared);
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    String approvalKeyPin(){return approvalKeyPin;}
    boolean matchesOriginal(Prepared copy,GuardianMultiEvidence.Reservation reserve,GuardianMultiRoster.Lead lead,UUID deployment,GuardianMultiArena.Scope exact,GuardianMultiLateInstalledWorldTrust.Stage stage,boolean fresh){
        try{return copy!=null&&copy==prepared&&copy.permit()==permit&&reserve!=null&&lead!=null&&exact!=null&&
            deployment!=null&&permit.deployment().equals(deployment)&&permit.run().equals(reserve.run())&&permit.site().equals(reserve.site())&&
            reserve.world()==world&&permit.stage()==stage&&permit.geometry().equals(exact.manifest())&&permit.map().equals(exact.mapGeometry())&&
            !permit.expires().isAfter(reserve.expires())&&permit.player().equals(lead.seat().player().method_5667())&&
            permit.original().equals(lead.mon().getUuid())&&copy.copy().original()==lead.mon()&&
            (!fresh||current(lead.seat().player(),lead.seat().session(),lead.mon()))&&stillIsolated(copy,!fresh);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean matchesSolo(Prepared copy,GuardianReedglassSoloRoster.Permit solo,class_3218 exactWorld,class_3222 player,Object session,Pokemon original,boolean fresh){
        try{return copy!=null&&copy==prepared&&copy.permit()==permit&&solo!=null&&permit.rule()==Rule.MAGIKARP&&"reedglass".equals(permit.site())&&
            exactWorld==world&&permit.deployment().equals(solo.deployment())&&permit.run().equals(solo.run())&&permit.stage()==solo.stage()&&
            permit.map().equals(solo.map())&&permit.geometry().equals(solo.manifest())&&permit.player().equals(solo.player())&&
            permit.original().equals(solo.lead())&&permit.player().equals(player.method_5667())&&copy.copy().original()==original&&
            !permit.expires().isAfter(solo.expires())&&(!fresh||current(player,session,original))&&stillIsolated(copy,!fresh);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean stillIsolated(Prepared p,boolean spentMoves){
        return p!=null&&p==prepared&&p.permit()==permit&&permit.expires().isAfter(Instant.now())&&
            GuardianMagikarpScenarioAffordance.limitedStillIsolated(p.copy(),spentMoves);
    }
}
