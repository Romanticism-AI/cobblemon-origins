package origins.nativeproof;
import com.google.gson.GsonBuilder;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.class_3218;

/** Separate Stage33 native pair terminal exporter, not a mounted host or
 * signer of arbitrary review records. Requires a private verified native
 * Stage33Terminal from exact 2+2 battle completion. */
final class Stage33PairGuardianEventExporter implements AutoCloseable {
    static final String FORMAT="ORIGINS-STAGE33-PAIR-GUARDIAN-EXPORT-APPROVAL-1";
    record Permit(Map<String,String> scope,String run,String site,UUID first,UUID firstSession,UUID firstLead,UUID second,UUID secondSession,UUID secondLead,
                  UUID guardianEntity,UUID guardianPokemon,UUID supportEntity,UUID supportPokemon,long issued,long expires,String approvalSha){}
    interface WorldAuthority {
        /** Independent signed exact installed Stage33, original pair and
         * both native authenticated channels. Not implemented here. */
        boolean current(Permit permit,GuardianMultiEvidence.Reservation reservation);
    }
    private final Permit permit;private final class_3218 world;private final WorldAuthority authority;
    private final Stage33NativeEventSpool spool;private final Path spoolPath;private final byte[] key;
    private boolean attempted,closed,published;
    private final Thread nativeThread;
    private record Pending(byte[] evidence,byte[] raw,String event){}
    private Pending pending;
    private Stage33PairGuardianEventExporter(Permit p,class_3218 w,WorldAuthority a,Stage33NativeEventSpool spool,Path path,byte[] key){
        permit=p;world=w;authority=a;this.spool=spool;spoolPath=path;this.key=key.clone();nativeThread=Thread.currentThread();
    }
    static Permit verify(byte[] key,byte[] raw,String mac,Map<String,String> scope,long now){
        try{
            if(!Stage33NativeEventSpool.exactScope(scope)||key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=23||!v[0].equals(FORMAT)||!v[1].equals(scope.get("deployment"))||!v[2].equals(scope.get("world"))||
                !v[3].equals(scope.get("archive"))||!v[4].equals(scope.get("stage"))||!v[5].equals(scope.get("packset"))||!v[6].equals(scope.get("policy"))||
                GuardianMultiSeatAuthority.site(v[8],GuardianMultiArena.stage33PairScope(v[8]))==null||!v[9].equals(GuardianMultiArena.stage33PairScope(v[8]).manifest())||
                !v[20].matches("0|[1-9][0-9]{0,18}")||!v[21].matches("[1-9][0-9]{0,18}")||
                !v[22].equals("explicit-authenticated-original-pair-terminal-export-no-reward"))return null;
            var ids=new ArrayList<UUID>();for(int i:new int[]{1,2,7,10,11,12,13,14,15,16,17,18,19})ids.add(Stage33SoloGuardianEventExporter.uuid(v[i]));
            long issued=Long.parseLong(v[20]),expires=Long.parseLong(v[21]);
            if(new HashSet<>(ids).size()!=ids.size()||issued>now||expires<=now||expires-issued>12000)return null;
            return new Permit(Map.copyOf(scope),v[7],v[8],ids.get(3),ids.get(4),ids.get(5),ids.get(6),ids.get(7),ids.get(8),ids.get(9),ids.get(10),ids.get(11),ids.get(12),
                issued,expires,Stage33SoloGuardianEventExporter.sha(raw));
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static Optional<Stage33PairGuardianEventExporter> openReviewed(boolean explicit,class_3218 world,WorldAuthority authority,Path path,Map<String,String> scope,
        byte[] permitKey,byte[] raw,String mac,String permitPin,byte[] eventKey,String eventPin,String deploymentPin){
        if(!explicit||world==null||authority==null||permitKey==null||eventKey==null||permitPin==null||eventPin==null||deploymentPin==null||
            new HashSet<>(List.of(permitPin,eventPin,deploymentPin)).size()!=3||!permitPin.equals(Stage33SoloGuardianEventExporter.sha(permitKey))||
            !eventPin.equals(Stage33SoloGuardianEventExporter.sha(eventKey)))return Optional.empty();
        try{
            if(!world.method_8503().method_18854())return Optional.empty();
            var p=verify(permitKey,raw,mac,scope,world.method_8510());if(p==null)return Optional.empty();
            var spool=Stage33NativeEventSpool.openReviewed(true,path,scope,"guardian",eventKey,eventPin,deploymentPin).orElse(null);
            return spool==null?Optional.empty():Optional.of(new Stage33PairGuardianEventExporter(p,world,authority,spool,path,eventKey));
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static boolean modes(List<GuardianMultiEvidence.DirectChange> changes,String first,String second){
        if(changes==null||changes.isEmpty()||changes.size()>2048)return false;
        boolean aAttack=false,aHeal=false,bAttack=false,bHeal=false;int turn=0;
        for(var c:changes){
            if(c==null||c.turn()<1||c.turn()<turn||c.move()==null||!c.move().matches("[a-z0-9_]{1,40}")||
                !Set.of("first","second").contains(c.actor())||c.before()<0||c.after()<0)return false;
            turn=c.turn();boolean a=c.actor().equals("first");
            if(c.kind().equals("attack")){
                if(!Set.of("guardian","support").contains(c.target())||c.before()<=c.after())return false;
                if(a)aAttack=true;else bAttack=true;
            }else if(c.kind().equals("heal")){
                if(!c.target().equals(a?"second":"first")||c.after()<=c.before()||c.before()<=0)return false;
                if(a)aHeal=true;else bHeal=true;
            }else return false;
        }
        return (aAttack||bAttack)&&mode(aAttack,aHeal).equals(first)&&mode(bAttack,bHeal).equals(second)&&!first.equals("none")&&!second.equals("none");
    }
    private static String mode(boolean a,boolean h){return a?(h?"both":"attack"):(h?"heal":"none");}
    private static String hex(UUID id){return Stage33SoloGuardianEventExporter.hex(id);}
    static byte[] canonical(Object v){return new GsonBuilder().disableHtmlEscaping().create().toJson(v).getBytes(StandardCharsets.US_ASCII);}
    static String eventId(Permit p,UUID battle){return hex(UUID.nameUUIDFromBytes(("ORIGINS-STAGE33-PAIR-GUARDIAN-TERMINAL-V1\n"+p.run()+"\n"+hex(battle)).getBytes(StandardCharsets.US_ASCII)));}
    static byte[] encode(Permit p,UUID battle,long tick,String nativeProofSha,String directProofSha){
        var event=new TreeMap<String,Object>();event.put("scope",new TreeMap<>(p.scope()));event.put("kind","guardian");event.put("run",p.run());
        event.put("event",eventId(p,battle));event.put("actor",hex(p.first()));event.put("session",hex(p.firstSession()));event.put("observed",tick);event.put("nativeProofSha",nativeProofSha);
        var payload=new TreeMap<String,Object>();payload.put("guardianEntity",hex(p.guardianEntity()));payload.put("guardianPokemon",hex(p.guardianPokemon()));
        payload.put("supportEntity",hex(p.supportEntity()));payload.put("supportPokemon",hex(p.supportPokemon()));payload.put("battle",hex(battle));
        payload.put("participants",List.of(hex(p.first()),hex(p.second())));payload.put("leads",List.of(hex(p.firstLead()),hex(p.secondLead())));
        payload.put("directContributionProofSha",directProofSha);event.put("payload",payload);
        return canonical(List.of(Stage33NativeEventSpool.DOMAIN,event));
    }
    static byte[] evidenceEnvelope(byte[] canonical,byte[] key)throws IOException{
        if(canonical==null||canonical.length<1||canonical.length>Stage33NativeEventSpool.MAX_GUARDIAN_EVIDENCE)throw new IOException("bounded exact native pair evidence required");
        byte[] head=("ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-SPOOL-1\n"+canonical.length+"\n"+GuardianMultiReviewReceipt.mac(key,canonical)+"\n").getBytes(StandardCharsets.US_ASCII);
        byte[] raw=Arrays.copyOf(head,head.length+canonical.length);System.arraycopy(canonical,0,raw,head.length,canonical.length);return raw;
    }
    synchronized boolean freezeTerminal(GuardianMultiSession.Stage33Terminal terminal){
        if(closed||attempted||Thread.currentThread()!=nativeThread||terminal==null)return false;
        try{
            var p=permit;var r=terminal.review();var reserve=terminal.reservation();long tick=terminal.worldTick();
            if(r==null||reserve==null||reserve.world()!=world||!world.method_8503().method_18854()||world.method_8510()!=tick||tick<p.issued()||tick>=p.expires()||
                !GuardianMultiArena.stage33PairScope(p.site()).equals(r.scope())||!p.run().equals(r.run())||!p.site().equals(r.site())||
                !p.first().equals(r.first())||!p.second().equals(r.second())||!p.firstLead().equals(terminal.firstLead())||!p.secondLead().equals(terminal.secondLead())||
                !p.guardianEntity().equals(r.guardianEntity())||!p.guardianPokemon().equals(r.guardian())||!p.supportEntity().equals(r.supportEntity())||
                !p.supportPokemon().equals(r.support())||r.guardianFaint()<0||r.supportFaint()<0||
                !p.first().equals(reserve.first().player().method_5667())||!p.second().equals(reserve.second().player().method_5667())||
                !modes(terminal.changes(),r.firstMode(),r.secondMode())||!authority.current(p,reserve))return false;
            attempted=true;
            var directData=List.of("ORIGINS-STAGE33-NATIVE-PAIR-DIRECT-HP-V1",new TreeMap<>(p.scope()),p.run(),p.site(),hex(r.battle()),hex(p.firstLead()),
                hex(p.secondLead()),hex(p.guardianPokemon()),hex(p.supportPokemon()),r.firstMode(),r.secondMode(),
                terminal.changes().stream().map(c->List.of(c.kind(),c.actor(),c.target(),c.move(),c.turn(),c.before(),c.after())).toList());
            var direct=Stage33SoloGuardianEventExporter.sha(canonical(directData));
            var nativeData=List.of("ORIGINS-STAGE33-NATIVE-PAIR-POST-CLOSE-V1",new TreeMap<>(p.scope()),p.run(),p.site(),GuardianMultiArena.stage33PairScope(p.site()).manifest(),p.approvalSha(),
                hex(r.battle()),hex(p.first()),hex(p.firstSession()),hex(p.second()),hex(p.secondSession()),hex(p.guardianEntity()),hex(p.guardianPokemon()),
                hex(p.supportEntity()),hex(p.supportPokemon()),tick,r.guardianFaint(),r.supportFaint(),direct);
            var proof=Stage33SoloGuardianEventExporter.sha(canonical(nativeData));
            byte[] raw=encode(p,r.battle(),tick,proof,direct);
            byte[] evidence=canonical(List.of("ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-V1",directData,nativeData));
            if(evidence.length>Stage33NativeEventSpool.MAX_GUARDIAN_EVIDENCE||world.method_8510()!=tick||!authority.current(p,reserve))return false;
            pending=new Pending(evidence,raw,eventId(p,r.battle()));return true;
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{if(attempted&&pending==null)close();}
    }
    /** Off-thread durable no-clobber publication. Never inspect world or
     * player state here; exact observed-tick bytes were privately frozen.
     * A partial I/O failure permits only the same immutable retry. */
    synchronized boolean publishPending(){
        if(closed||published||pending==null||Thread.currentThread()==nativeThread)return false;
        try{
            GuardianMultiReviewSpool.publishNativeStage33GuardianEvidence(spoolPath,pending.event(),evidenceEnvelope(pending.evidence(),key));
            spool.publish(pending.raw(),GuardianMultiReviewReceipt.mac(key,pending.raw()));
            published=true;return true;
        }catch(IOException|RuntimeException|LinkageError denied){return false;}
    }
    @Override public synchronized void close(){if(closed)return;closed=true;pending=null;spool.close();Arrays.fill(key,(byte)0);}
}
