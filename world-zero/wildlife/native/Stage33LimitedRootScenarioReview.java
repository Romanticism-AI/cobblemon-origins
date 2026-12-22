package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.moves.MoveTemplate;
import com.cobblemon.mod.common.api.moves.Moves;
import com.cobblemon.mod.common.api.moves.categories.DamageCategories;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.MoveTarget;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.lang.reflect.Field;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8609;

/** Distinct optional finite L3 pair scenario, not a native battle host.
 * Never adopts old Stage33 or previous stage permits, never saves a move,
 * never awards native XP, and never starts or exports a battle. */
final class Stage33LimitedRootScenarioReview {
    static final String FORMAT="ORIGINS-STAGE33-L3-LIMITED-PAIR-COPY-REVIEW-1";
    static final String POLICY="4d8f8e34d432666c30be489679543ab017ea8185d7ce51e4bb92c24d188dcfa9";
    static final Map<String,String> PROFILES=Map.of("reedglass","1ae6190e737c56d6135de77685550759c3fb5004dbfb7aa3ef36ad18534a38f8",
        "moraine","c61e2b2bd527a75de1f69818c0a40f4fac3d435bdc5f9a4e916f94746250c308","cinderline","a8d15020b1a15d0037e629ce0363b7e38fab8a320351575032c25b7276323abd");
    record Rule(String root,String species,String status,String move,String type,int power,int pp,int charges,boolean special,Set<String> sites){
        Rule{sites=Set.copyOf(sites);}
    }
    static final Rule MAGIKARP=new Rule("F003","cobblemon:magikarp","splash","tackle","normal",40,35,5,false,Set.of("reedglass","moraine","cinderline"));
    static final Rule ABRA=new Rule("F007","cobblemon:abra","teleport","confusion","psychic",50,25,2,true,Set.of("moraine"));
    static Rule rule(String key){return MAGIKARP.root().equals(key)?MAGIKARP:ABRA.root().equals(key)?ABRA:null;}
    record Permit(UUID deployment,UUID world,String correctedStage,String run,String site,String profile,UUID player,UUID session,UUID original,Rule rule,long issued,long expires){}
    interface WorldAuthority {
        /** Independently verifies exact installed corrected stage archive +
         * all enabled corrected providers, original ordered duo and linked
         * root/player actual connection, explicit separate clone-only consent.
         * No native issuer provided by this candidate. */
        boolean current(Permit permit,Path exactProviderDirectory,class_3218 world,class_3222 player,Stage33ReturnPathWitness.Session originalSession,Pokemon original);
    }
    record Prepared(Permit permit,GuardianMagikarpScenarioAffordance.LimitedCopy copy){}
    private final Permit permit;private final class_3218 world;private final class_3222 player;private final Stage33ReturnPathWitness.Session originalSession;
    private final WorldAuthority authority;private final Stage33SurveyProgressWitness.PhysicalReview physical;private final Field channel;
    private final Thread nativeThread;private boolean spent;private Prepared prepared;
    private Stage33LimitedRootScenarioReview(Permit permit,class_3218 world,class_3222 player,Stage33ReturnPathWitness.Session session,
            WorldAuthority authority,Stage33SurveyProgressWitness.PhysicalReview physical,Field channel){
        this.permit=permit;this.world=world;this.player=player;originalSession=session;this.authority=authority;this.physical=physical;this.channel=channel;nativeThread=Thread.currentThread();
    }
    static boolean hash(String value){return value!=null&&value.matches("[a-f0-9]{64}")&&!value.equals("0".repeat(64));}
    static boolean exactPolicy(byte[] raw){return raw!=null&&raw.length<=16384&&POLICY.equals(Stage33SoloGuardianEventExporter.sha(raw));}
    static Permit verify(byte[] key,byte[] raw,String mac,long now){
        try{
            if(key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||now<0||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var f=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(f.length!=19||!FORMAT.equals(f[0])||!Stage33NativeEventSpool.ARCHIVE.equals(f[3])||!hash(f[4])||
                Stage33NativeEventSpool.STAGE.equals(f[4])||!Stage33SurveyProgressWitness.CORRECTED_PACKSET.equals(f[5])||!POLICY.equals(f[6])||
                !hash(f[7])||!f[7].equals(PROFILES.get(f[9]))||new HashSet<>(List.of(f[3],f[4],f[5],f[6],f[7])).size()!=5||
                !f[16].matches("0|[1-9][0-9]{0,18}")||!f[17].matches("[1-9][0-9]{0,18}")||
                !f[18].equals("explicit-original-l3-duo-clone-only-no-native-xp-no-reward"))return null;
            var rule=rule(f[13]);if(rule==null||!rule.sites().contains(f[9])||!rule.move().equals(f[14])||!Integer.toString(rule.charges()).equals(f[15]))return null;
            var ids=new ArrayList<UUID>();for(int n:new int[]{1,2,8,10,11,12})ids.add(Stage33SoloGuardianEventExporter.uuid(f[n]));
            long issue=Long.parseLong(f[16]),expires=Long.parseLong(f[17]);
            if(new HashSet<>(ids).size()!=ids.size()||issue>now||expires<=now||expires-issue>12000)return null;
            return new Permit(ids.get(0),ids.get(1),f[4],f[8],f[9],f[7],ids.get(3),ids.get(4),ids.get(5),rule,issue,expires);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static boolean stock(Rule r,MoveTemplate t){
        return r!=null&&t!=null&&r.move().equals(t.getName())&&t.getPower()==r.power()&&t.getPp()==r.pp()&&t.getAccuracy()==100&&t.getPriority()==0&&
            r.type().equalsIgnoreCase(t.getElementalType().getName())&&t.getTarget()==MoveTarget.normal&&
            t.getDamageCategory()==(r.special()?DamageCategories.INSTANCE.getSPECIAL():DamageCategories.INSTANCE.getPHYSICAL());
    }
    static Optional<Stage33LimitedRootScenarioReview> openReviewed(boolean explicit,byte[] exactPolicy,byte[] profile,Stage33SurveyProgressWitness.PhysicalReview physical,
            class_3218 world,class_3222 player,Stage33ReturnPathWitness.Session original,WorldAuthority authority,Pokemon lead,
            byte[] key,byte[] raw,String mac,String permitPin,String deploymentPin){
        try{
            if(!explicit||!exactPolicy(exactPolicy)||profile==null||physical==null||!physical.fresh(Instant.now())||authority==null||player==null||
                original==null||lead==null||!hash(permitPin)||!hash(deploymentPin)||permitPin.equals(deploymentPin)||key==null||
                !permitPin.equals(Stage33SoloGuardianEventExporter.sha(key))||!Stage33ReturnEventExporter.context(world))return Optional.empty();
            var permit=verify(key,raw,mac,world.method_8510());
            if(permit==null||!permit.profile().equals(Stage33SoloGuardianEventExporter.sha(profile))||
                !permit.player().equals(player.method_5667())||!permit.original().equals(lead.getUuid()))return Optional.empty();
            var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return Optional.empty();
            var review=new Stage33LimitedRootScenarioReview(permit,world,player,original,authority,physical,f);
            return review.current(lead)?Optional.of(review):Optional.empty();
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private boolean current(Pokemon original){
        try{
            if(Thread.currentThread()!=nativeThread||!Stage33ReturnEventExporter.context(world)||!originalSession.same(Stage33ReturnEventExporter.session(world,player,channel))||
                world.method_8510()<permit.issued()||world.method_8510()>=permit.expires()||original==null||
                !permit.player().equals(player.method_5667())||!permit.original().equals(original.getUuid())||
                !permit.player().equals(original.getOwnerUUID())||original.isBattleClone()||original.getEntity()!=null||
                BattleRegistry.getBattleByParticipatingPlayer(player)!=null||original.getLevel()!=3||
                !permit.rule().species().equals(original.getSpecies().getResourceIdentifier().toString())||
                original.getForm()!=original.getSpecies().getStandardForm()||original.getCurrentHealth()<=0||original.getStatus()!=null||
                !original.heldItem().method_7960())return false;
            var party=Cobblemon.INSTANCE.getStorage().getParty(player);int count=0;
            for(var mon:party)if(mon!=null&&mon.getUuid().equals(original.getUuid())){if(mon!=original)return false;count++;}
            return count==1&&party.getPlayerUUID().equals(permit.player())&&authority.current(permit,physical.path(),world,player,originalSession,original);
        }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){return false;}
    }
    Optional<Prepared> prepare(Pokemon original){
        if(spent||!current(original))return Optional.empty();
        spent=true;
        try{
            var r=permit.rule();var m=Moves.getByName(r.move());if(!stock(r,m))return Optional.empty();
            var copy=GuardianMagikarpScenarioAffordance.copyOnly(original,r.status(),m,r.charges()).orElse(null);
            if(copy==null||!current(original)||!GuardianMagikarpScenarioAffordance.limitedStillIsolated(copy,false))return Optional.empty();
            prepared=new Prepared(permit,copy);return Optional.of(prepared);
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    boolean readyForDispatch(Prepared candidate){return stillIsolated(candidate,false)&&current(candidate.copy().original());}
    boolean stillIsolated(Prepared candidate,boolean used){
        return Thread.currentThread()==nativeThread&&prepared!=null&&candidate==prepared&&candidate.permit()==permit&&
            GuardianMagikarpScenarioAffordance.limitedStillIsolated(candidate.copy(),used);
    }
}
