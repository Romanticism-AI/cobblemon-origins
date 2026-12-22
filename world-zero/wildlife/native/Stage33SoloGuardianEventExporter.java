package origins.nativeproof;

import com.google.gson.GsonBuilder;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.*;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Separate native Stage33 solo terminal exporter. Actual private native
 * victory and direct HP observation are mandatory. No shipped mount,
 * operator approval, real signing key, admission or reward is supplied. */
final class Stage33SoloGuardianEventExporter implements AutoCloseable {
    static final String FORMAT="ORIGINS-STAGE33-SOLO-GUARDIAN-EXPORT-APPROVAL-1";
    static final String REEDGLASS="de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016";
    static final String OTHERS="db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3";
    static final Set<String> SITES=Set.of("reedglass","moraine","cinderline","iceglass","fulgar","blackglass");
    record Permit(Map<String,String> scope,String run,String site,String manifest,UUID player,UUID session,UUID lead,UUID guardianEntity,UUID guardianPokemon,
                  long issued,long expires,String approvalSha){}
    interface WorldAuthority {
        /** Separately reviewed exact installed Stage33 source, current original
         * scheduler run and signed native connection/session, not a client assertion. */
        boolean current(Permit permit,class_3218 world,class_3222 player,Object exactConnection);
    }
    private final Permit permit;
    private final class_3218 world;
    private final WorldAuthority authority;
    private final Stage33NativeEventSpool spool;
    private final Path spoolPath;
    private final byte[] key;
    private boolean attempted,closed,published;
    private final Thread nativeThread;
    private record Pending(byte[] evidence,byte[] raw,String event){}
    private Pending pending;
    private Stage33SoloGuardianEventExporter(Permit p,class_3218 w,WorldAuthority a,Stage33NativeEventSpool spool,Path spoolPath,byte[] key){
        permit=p;world=w;authority=a;this.spool=spool;this.spoolPath=spoolPath;this.key=key.clone();nativeThread=Thread.currentThread();
    }
    static UUID uuid(String s){if(!Stage33NativeEventSpool.id(s))throw new IllegalArgumentException("noncanonical UUID hex");return UUID.fromString(s.replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));}
    static String hex(UUID id){return id.toString().replace("-","");}
    static String sha(byte[] r){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(r));}catch(NoSuchAlgorithmException x){throw new IllegalStateException(x);}}
    static Permit verify(byte[] key,byte[] raw,String mac,Map<String,String> scope,long now){
        try{
            if(!Stage33NativeEventSpool.exactScope(scope)||key==null||key.length<32||raw==null||raw.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            var v=new String(raw,StandardCharsets.US_ASCII).split("\n",-1);
            if(v.length!=18||!v[0].equals(FORMAT)||!v[1].equals(scope.get("deployment"))||!v[2].equals(scope.get("world"))||
                !v[3].equals(scope.get("archive"))||!v[4].equals(scope.get("stage"))||!v[5].equals(scope.get("packset"))||!v[6].equals(scope.get("policy"))||
                !SITES.contains(v[8])||!v[9].equals(v[8].equals("reedglass")?REEDGLASS:OTHERS)||!v[15].matches("0|[1-9][0-9]{0,18}")||
                !v[16].matches("[1-9][0-9]{0,18}")||!v[17].equals("explicit-authenticated-solo-terminal-export-no-reward"))return null;
            var ids=List.of(uuid(v[1]),uuid(v[2]),uuid(v[7]),uuid(v[10]),uuid(v[11]),uuid(v[12]),uuid(v[13]),uuid(v[14]));
            long issued=Long.parseLong(v[15]),expires=Long.parseLong(v[16]);
            if(new HashSet<>(ids).size()!=ids.size()||issued>now||expires<=now||expires-issued>12000)return null;
            return new Permit(Map.copyOf(scope),v[7],v[8],v[9],ids.get(3),ids.get(4),ids.get(5),ids.get(6),ids.get(7),issued,expires,sha(raw));
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    static Optional<Stage33SoloGuardianEventExporter> openReviewed(boolean explicit,class_3218 w,WorldAuthority authority,Path spoolPath,
         Map<String,String> scope,byte[] permitKey,byte[] raw,String mac,String permitPin,byte[] eventKey,String eventPin,String deploymentPin){
        if(!explicit||w==null||authority==null||permitKey==null||eventKey==null||permitPin==null||eventPin==null||deploymentPin==null||
            new HashSet<>(List.of(permitPin,eventPin,deploymentPin)).size()!=3||!permitPin.equals(sha(permitKey))||!eventPin.equals(sha(eventKey)))return Optional.empty();
        try{
            if(!w.method_8503().method_18854())return Optional.empty();
            var p=verify(permitKey,raw,mac,scope,w.method_8510());
            if(p==null)return Optional.empty();
            var spool=Stage33NativeEventSpool.openReviewed(true,spoolPath,scope,"guardian",eventKey,eventPin,deploymentPin).orElse(null);
            return spool==null?Optional.empty():Optional.of(new Stage33SoloGuardianEventExporter(p,w,authority,spool,spoolPath,eventKey));
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private static byte[] canonical(Object v){return new GsonBuilder().disableHtmlEscaping().create().toJson(v).getBytes(StandardCharsets.US_ASCII);}
    static String eventId(Permit p,UUID battle){
        return hex(UUID.nameUUIDFromBytes(("ORIGINS-STAGE33-SOLO-GUARDIAN-TERMINAL-V1\n"+p.run()+"\n"+hex(battle)).getBytes(StandardCharsets.US_ASCII)));
    }
    static byte[] encode(Permit p,UUID battle,long tick,String nativeProofSha,String directProofSha){
        var event=new TreeMap<String,Object>();event.put("scope",new TreeMap<>(p.scope()));event.put("kind","guardian");event.put("run",p.run());
        event.put("event",eventId(p,battle));event.put("actor",hex(p.player()));event.put("session",hex(p.session()));event.put("observed",tick);
        event.put("nativeProofSha",nativeProofSha);
        var payload=new TreeMap<String,Object>();payload.put("guardianEntity",hex(p.guardianEntity()));payload.put("guardianPokemon",hex(p.guardianPokemon()));
        payload.put("battle",hex(battle));payload.put("leads",List.of(hex(p.lead())));payload.put("participants",List.of(hex(p.player())));payload.put("directContributionProofSha",directProofSha);event.put("payload",payload);
        return canonical(List.of(Stage33NativeEventSpool.DOMAIN,event));
    }
    static byte[] evidenceEnvelope(byte[] canonical,byte[] key)throws IOException{
        if(canonical==null||canonical.length<1||canonical.length>Stage33NativeEventSpool.MAX_GUARDIAN_EVIDENCE)throw new IOException("bounded exact native evidence required");
        byte[] head=("ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-SPOOL-1\n"+canonical.length+"\n"+GuardianMultiReviewReceipt.mac(key,canonical)+"\n").getBytes(StandardCharsets.US_ASCII);
        byte[] raw=Arrays.copyOf(head,head.length+canonical.length);System.arraycopy(canonical,0,raw,head.length,canonical.length);return raw;
    }
    /** Only the private native post-close callback plus exact direct HP
     * evidence can reach event signing; no arbitrary source payload is accepted. */
    synchronized boolean freezeTerminal(GuardianEvidence.NativeVictoryObservation v,GuardianSoloDamageEvidence contribution){
        if(closed||attempted||Thread.currentThread()!=nativeThread||v==null||contribution==null)return false;
        try{
            var p=permit;var b=v.binding();var proof=v.proof();var seat=v.seats().get(p.player());long tick=v.worldTick();
            if(v.world()!=world||!world.method_8503().method_18854()||world.method_8510()!=tick||tick<p.issued()||tick>=p.expires()||
                !p.run().equals(b.encounterId())||!"minecraft:overworld".equals(b.world())||!p.guardianEntity().equals(b.guardian())||
                !p.guardianPokemon().equals(b.pokemon())||!b.enrolled().equals(Set.of(p.player()))||!proof.encounterId().equals(p.run())||
                !proof.actor().equals(p.player())||!proof.guardianEntity().equals(p.guardianEntity())||!proof.participants().equals(Set.of(p.player()))||
                !proof.phase().equals("guardian")||!proof.source().equals("native-victory")||seat==null||v.seats().size()!=1||
                !(seat.nativePlayer() instanceof class_3222 player)||!p.player().equals(player.method_5667())||
                !authority.current(p,world,player,seat.connection()))return false;
            var c=contribution.contribution(v.battle(),p.player(),p.lead(),p.guardianPokemon()).orElse(null);if(c==null)return false;
            attempted=true;
            var directData=List.of("ORIGINS-STAGE33-NATIVE-SOLO-DIRECT-HP-V1",new TreeMap<>(p.scope()),p.run(),p.site(),hex(v.battle()),hex(p.lead()),hex(p.guardianPokemon()),c.total(),
                c.hits().stream().map(h->List.of(h.turn(),h.move(),h.before(),h.after())).toList());
            var direct=sha(canonical(directData));
            var nativeData=List.of("ORIGINS-STAGE33-NATIVE-SOLO-POST-CLOSE-V1",new TreeMap<>(p.scope()),p.run(),p.site(),p.manifest(),p.approvalSha(),hex(v.battle()),
                hex(p.player()),hex(p.session()),hex(p.guardianEntity()),hex(p.guardianPokemon()),tick,direct);
            var nativeProof=sha(canonical(nativeData));
            byte[] raw=encode(p,v.battle(),tick,nativeProof,direct);
            byte[] evidence=canonical(List.of("ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-V1",directData,nativeData));
            if(evidence.length>Stage33NativeEventSpool.MAX_GUARDIAN_EVIDENCE||world.method_8510()!=tick||!authority.current(p,world,player,seat.connection()))return false;
            pending=new Pending(evidence,raw,eventId(p,v.battle()));return true;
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
