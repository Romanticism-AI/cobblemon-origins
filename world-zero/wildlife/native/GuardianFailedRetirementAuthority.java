package origins.nativeproof;

import com.cobblemon.mod.common.battles.BattleRegistry;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** Separate reviewed native failure-retirement candidate. No automatic mount.
 * Exact independently signed worker review plus actual retained native failure;
 * neither a stale disconnect callback nor any packet may authorize flush. */
final class GuardianFailedRetirementAuthority {
    static final String DOMAIN="ORIGINS-CORRECTED-GUARDIAN-FAILURE-RETIREMENT-REVIEW-V1";
    record Wire(byte[] raw,String tag){Wire{raw=raw.clone();}public byte[] raw(){return raw.clone();}}
    private final CorrectedPartyDungeonFactory.Assembly assembly;
    private final MinecraftServer server;private final class_3218 world;private final UUID boot;
    private final CorrectedPartyDungeonFactory.Failure failure;
    private final byte[] flushKey;private final long issued,expires;private boolean attempted;
    private GuardianFailedRetirementAuthority(CorrectedPartyDungeonFactory.Assembly a,MinecraftServer s,class_3218 w,UUID boot,CorrectedPartyDungeonFactory.Failure failure,byte[] flush,long issued,long expires){assembly=a;server=s;world=w;this.boot=boot;this.failure=failure;flushKey=flush.clone();this.issued=issued;this.expires=expires;}
    private static boolean key(byte[] bytes,String pin){return bytes!=null&&bytes.length==32&&!Arrays.equals(bytes,new byte[32])&&Stage33SoloGuardianEventExporter.sha(bytes).equals(pin);}
    static GuardianFailedRetirementAuthority candidate(boolean explicit,CorrectedPartyDungeonFactory.Assembly a,MinecraftServer s,class_3218 w,UUID boot,String run,long issued,long expires,byte[] review,String tag,byte[] reviewKey,String reviewPin,byte[] flushKey,String flushPin){
        if(!explicit||a==null||s==null||w==null||boot==null||!FiftyRegionalAdmission.real(boot)||!boot.equals(a.failureBoot())||!s.method_18854()||s.method_30002()!=w||!Stage33ReturnEventExporter.context(w)||!key(reviewKey,reviewPin)||!key(flushKey,flushPin)||Objects.equals(reviewPin,flushPin)||review==null||review.length>8192||tag==null)return null;
        try{
            long n=w.method_8510();var f=a.retainedFailure(run);if(f==null||!a.failureCurrent(f,w,n))return null;
            var p=f.bound().prepared().permit();var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(p.scope()));v.put("boot",FiftyRegionalAdmission.hex(boot));v.put("run",p.run());v.put("nonce",FiftyRegionalAdmission.hex(p.nonce()));v.put("permitSha",p.permitSha());v.put("reason",f.reason());v.put("seats",p.seats().stream().map(x->List.of(FiftyRegionalAdmission.hex(x.actor()),FiftyRegionalAdmission.hex(x.session()),FiftyRegionalAdmission.hex(x.lead()))).toList());v.put("specimens",f.bound().prepared().identities().stream().map(x->List.of(FiftyRegionalAdmission.hex(x.entity()),FiftyRegionalAdmission.hex(x.pokemon()))).toList());v.put("issued",issued);v.put("expires",expires);
            if(!exactWire(review,tag,reviewKey,v,n,issued,expires))return null;
            return new GuardianFailedRetirementAuthority(a,s,w,boot,f,flushKey,issued,expires);
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    static boolean exactWire(byte[] raw,String tag,byte[] key,Map<String,Object> expected,long now,long issued,long expires){
        try{return raw!=null&&raw.length<=8192&&tag!=null&&tag.matches("[a-f0-9]{64}")&&key!=null&&key.length==32&&!Arrays.equals(key,new byte[32])&&issued>=0&&issued<=now&&now<expires&&expires-issued<=120&&Arrays.equals(raw,Stage33PairGuardianEventExporter.canonical(List.of(DOMAIN,new TreeMap<>(expected))))&&java.security.MessageDigest.isEqual(tag.getBytes(java.nio.charset.StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(java.nio.charset.StandardCharsets.US_ASCII));}catch(RuntimeException|LinkageError refused){return false;}
    }
    private boolean current(GuardianSelectedSpawnHost.Bound b,String why,long now){return server.method_18854()&&server.method_30002()==world&&world.method_8510()==now&&issued<=now&&now<expires&&failure.bound()==b&&failure.reason().equals(why)&&assembly.failureCurrent(failure,world,now);}
    /** No teleport or synthetic actor auth. A native absent account has no
     * player-manager or world-entity alias. A connected original account must
     * be a real authenticated current session, idle and completely outside
     * the arena envelope on loaded dry native ground. */
    private String safe(GuardianSelectedSpawnHost.Bound b,long now){
        if(!current(b,failure.reason(),now))return null;
        try{
            var room=CorrectedPartyDungeonCompositionUnit.RoomGeometry.create(b.prepared().selected());if(room==null)return null;
            var rows=new ArrayList<Object>();
            for(var seat:b.prepared().permit().seats()){
                var a=server.method_3760().method_14602(seat.actor());
                if(a==null){
                    if(server.method_3760().method_14571().stream().anyMatch(x->x.method_5667().equals(seat.actor())))return null;
                    for(var w:server.method_3738())if(w.method_14190(seat.actor())!=null)return null;
                    rows.add(List.of(FiftyRegionalAdmission.hex(seat.actor()),FiftyRegionalAdmission.hex(seat.session()),"native-absent"));continue;
                }
                if(!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,a)||a.method_45163()==null||BattleRegistry.getBattleByParticipatingPlayer(a)!=null||!a.method_24828()||!a.method_5805())return null;
                var box=a.method_5829();
                if(!(box.field_1320<room.minX()-2||box.field_1323>room.maxX()+2||box.field_1321<room.minZ()-2||box.field_1324>room.maxZ()+2))return null;
                var pos=a.method_24515();var below=pos.method_10074();var chunk=world.method_14178().method_21730(pos.method_10263()>>4,pos.method_10260()>>4);
                if(chunk==null)return null;var ground=chunk.method_8320(below);var feet=chunk.method_8320(pos);var head=chunk.method_8320(pos.method_10084());
                if(!ground.method_26227().method_15769()||!class_2248.method_9614(ground.method_26218(world,below))||!feet.method_26215()||!head.method_26215())return null;
                rows.add(List.of(FiftyRegionalAdmission.hex(seat.actor()),FiftyRegionalAdmission.hex(a.method_45163().comp_1085()),"grounded-outside-arena",pos.method_10263(),pos.method_10264(),pos.method_10260()));
            }
            return current(b,failure.reason(),now)?Stage33SoloGuardianEventExporter.sha(Stage33PairGuardianEventExporter.canonical(List.of("ORIGINS-CORRECTED-GUARDIAN-SAFE-FAILURE-SEATS-V1",b.prepared().permit().run(),FiftyRegionalAdmission.hex(boot),rows))):null;
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    synchronized boolean attempted(){return attempted;}
    synchronized Wire execute(){
        if(!server.method_18854())return null;long now=world.method_8510();var b=failure.bound();String reason=failure.reason();
        if(attempted||!current(b,reason,now)||safe(b,now)==null)return null;attempted=true;
        try{
            var r=GuardianSelectedRetirement.retire(true,world,b,reason,new GuardianSelectedRetirement.Host(){
                public boolean approvedFailure(GuardianSelectedSpawnHost.Bound original,String why,long tick){return current(original,why,tick);}
                public String safeOriginalSeatsProof(GuardianSelectedSpawnHost.Bound original,long tick){return safe(original,tick);}
                public UUID independentlyReviewedBoot(class_3218 w){return w==world?boot:null;}
            });
            return r==null?null:new Wire(r.raw(),r.seal(flushKey));
        }finally{Arrays.fill(flushKey,(byte)0);}
    }
}
