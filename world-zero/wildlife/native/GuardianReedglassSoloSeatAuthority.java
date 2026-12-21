package origins.nativeproof;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Instant;
import java.util.*;
import java.util.function.ToIntFunction;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_9015;

/** Read-only exact existing solo survey admission and frozen linked native
 * lead. No scoreboard writes, synthetic tickets, hooks or progression. */
final class GuardianReedglassSoloSeatAuthority implements GuardianReedglassSoloRoster.Room, GuardianLimitedRootScenarioAffordance.Room {
    static final String FORMAT="ORIGINS-REEDGLASS-SOLO-SEAT-REVIEW-1";
    static final String LATE_FORMAT="ORIGINS-REEDGLASS-SOLO-SEAT-LATE-STAGE-REVIEW-1";
    record Ticket(UUID deployment,String run,String map,String manifest,UUID player,UUID formationLead,UUID guardianEntity,UUID guardian,
                  String species,int level,int role,int nonce,int issuedTick,int expiryTick,Instant expiry,GuardianMultiLateInstalledWorldTrust.Stage stage){}
    private final class_3218 world;
    private final GuardianMultiApprovalProvider.WorldTrust trust;
    private final Ticket ticket;
    private final String keyPin;
    private GuardianReedglassSoloSeatAuthority(class_3218 w,GuardianMultiApprovalProvider.WorldTrust t,Ticket k,String pin){
        world=w;trust=t;ticket=k;keyPin=pin;
    }
    String keyPin(){return keyPin;}
    private static UUID id(String s){var u=UUID.fromString(s);if(!u.toString().equals(s)||u.equals(new UUID(0,0)))throw new IllegalArgumentException();return u;}
    private static int intValue(String s){if(!s.matches("0|[1-9][0-9]{0,9}"))throw new IllegalArgumentException();return Integer.parseInt(s);}
    static Ticket verify(byte[] key,byte[] raw,String mac,Instant now,GuardianMultiLateInstalledWorldTrust.Stage stage){
        try{
            if(key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||now==null||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);var map=stage==null?GuardianReedglassSoloRoster.MAP:GuardianReedglassSoloRoster.LATE_MAP;
            var manifest=stage==null?GuardianReedglassSoloRoster.PIN:GuardianReedglassSoloRoster.LATE_PIN;
            if(stage==null&&(v.length!=17||!v[0].equals(FORMAT)))return null;
            if(stage!=null&&(v.length!=20||!v[0].equals(LATE_FORMAT)||!v[17].equals(stage.code)||!v[18].equals(stage.archive)||!v[19].equals(stage.packset)))return null;
            if(!v[2].matches("[a-f0-9]{32}")||!v[3].equals(map)||!v[4].equals(manifest)||
                !v[9].matches("cobblemon:[a-z0-9_]{1,40}")||!v[15].matches("[1-9][0-9]{0,10}")||!v[16].equals("explicit-linked-solo-post-survey"))return null;
            var ids=List.of(id(v[1]),id(v[5]),id(v[6]),id(v[7]),id(v[8]));
            int lv=intValue(v[10]),role=intValue(v[11]),nonce=intValue(v[12]),issued=intValue(v[13]),end=intValue(v[14]);
            var expiry=Instant.ofEpochSecond(Long.parseLong(v[15]));
            if(new HashSet<>(ids).size()!=5||lv<3||lv>10||role<1||role>6||nonce<1||end<=issued||end-issued>12000||!expiry.isAfter(now)||expiry.isAfter(now.plusSeconds(900)))return null;
            return new Ticket(ids.get(0),v[2],map,manifest,ids.get(1),ids.get(2),ids.get(3),ids.get(4),v[9],lv,role,nonce,issued,end,expiry,stage);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static Optional<GuardianReedglassSoloSeatAuthority> openReviewed(boolean explicit,class_3218 w,GuardianMultiApprovalProvider.WorldTrust trust,
        byte[] key,byte[] raw,String mac,String pin,GuardianMultiLateInstalledWorldTrust.Stage stage){
        try{
            if(!explicit||w==null||trust==null||key==null||pin==null||pin.equals(trust.installationKeyPin())||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(pin)||
                (stage==null?!(trust instanceof GuardianMultiInstalledWorldTrust):!(trust instanceof GuardianMultiLateInstalledWorldTrust lt)||lt.stage()!=stage))return Optional.empty();
            var ticket=verify(key,raw,mac,Instant.now(),stage);
            if(ticket==null||!trust.installed(w,ticket.deployment(),scope(stage)))return Optional.empty();
            return Optional.of(new GuardianReedglassSoloSeatAuthority(w,trust,ticket,pin));
        }catch(NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private static GuardianMultiArena.Scope scope(GuardianMultiLateInstalledWorldTrust.Stage stage){return stage==null?
        GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope:GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope;}
    static Map<String,Integer> exact(Ticket t){
        int n=t.nonce();
        return Map.ofEntries(Map.entry("owz_realm",2),Map.entry("owpa_home",2),Map.entry("owpa_slot1",1),
            Map.entry("owz_entry_safe",0),Map.entry("owca_death",0),Map.entry("owzp_lv",t.level()),Map.entry("owzp_class",t.role()),
            Map.entry("ocs_nonce",n),Map.entry("ocs_seen",n),Map.entry("ocs_group",n),Map.entry("ocs_bg",n),
            Map.entry("ocs_size",1),Map.entry("ocs_bz",1),Map.entry("ocs_role",1),Map.entry("ocs_br",1),Map.entry("ocs_site",2),
            Map.entry("ocs_bs",2),Map.entry("ocs_bw",2),Map.entry("ocs_min",3),Map.entry("ocs_level",t.level()),Map.entry("ocs_exp",t.expiryTick()),
            Map.entry("ocs_stage",4));
    }
    static boolean scoreMatch(Ticket t,ToIntFunction<String> score){
        if(t==null||score==null)return false;
        return exact(t).entrySet().stream().allMatch(e->score.applyAsInt(e.getKey())==e.getValue())&&
            score.applyAsInt("ocs_exit")!=t.nonce()&&score.applyAsInt("ocs_deaths")>=0&&score.applyAsInt("ocs_dm")==score.applyAsInt("ocs_deaths");
    }
    private int score(class_9015 holder,String key){
        var board=world.method_8503().method_3845();var o=board.method_1170(key);if(o==null)return Integer.MIN_VALUE;
        var v=board.method_55430(holder,o);return v==null?Integer.MIN_VALUE:v.method_55397();
    }
    private int flag(String holder,String key){return score(class_9015.method_55422(holder),key);}
    private boolean base(class_3222 p,Object session,Pokemon lead){
        try{
            if(p==null||lead==null||!ticket.expiry().isAfter(Instant.now())||!trust.installed(world,ticket.deployment(),scope(ticket.stage()))||
                !trust.authenticated(p,session)||!ticket.player().equals(p.method_5667())||!ticket.formationLead().equals(lead.getUuid())||
                !ticket.player().equals(lead.getOwnerUUID())||!ticket.species().equals(lead.getSpecies().getResourceIdentifier().toString())||
                lead.getForm()!=lead.getSpecies().getStandardForm()||lead.isBattleClone()||lead.getLevel()<1||lead.getLevel()>10)return false;
            long t=world.method_8510();
            return t>=ticket.issuedTick()&&t<ticket.expiryTick()&&t==flag("#now","ocs_clock")&&
                flag("#armed","owca_gate")==1&&flag("#armed","owpa_gate")==1&&flag("#armed","osa_state")==1&&flag("#armed","ocs_ctl")==1&&
                flag("#geometry","ocs_ctl")==1&&flag("#room_reedglass","ocs_ctl")==1&&flag("#r"+ticket.nonce(),"ocs_live")==1&&scoreMatch(ticket,k->score(p,k));
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean current(GuardianReedglassSoloRoster.Permit p,class_3222 player,Object session,Pokemon lead,GuardianMultiEvidence.Specimen g){
        try{return p!=null&&g!=null&&ticket.deployment().equals(p.deployment())&&ticket.run().equals(p.run())&&ticket.map().equals(p.map())&&
            ticket.manifest().equals(p.manifest())&&ticket.stage()==p.stage()&&ticket.player().equals(p.player())&&ticket.formationLead().equals(p.lead())&&
            ticket.guardianEntity().equals(p.guardianEntity())&&ticket.guardian().equals(p.guardian())&&!p.expires().isAfter(ticket.expiry())&&
            ticket.guardianEntity().equals(g.entity().method_5667())&&ticket.guardian().equals(g.pokemon().getUuid())&&base(player,session,lead);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    @Override public boolean current(GuardianLimitedRootScenarioAffordance.Permit p,class_3218 w,class_3222 player,Object session,Pokemon lead){
        try{return p!=null&&w==world&&p.rule()==GuardianLimitedRootScenarioAffordance.Rule.MAGIKARP&&"reedglass".equals(p.site())&&
            p.deployment().equals(ticket.deployment())&&p.run().equals(ticket.run())&&p.map().equals(ticket.map())&&p.geometry().equals(ticket.manifest())&&
            p.stage()==ticket.stage()&&p.player().equals(ticket.player())&&p.original().equals(ticket.formationLead())&&!p.expires().isAfter(ticket.expiry())&&base(player,session,lead);}
        catch(RuntimeException|LinkageError denied){return false;}
    }
}
