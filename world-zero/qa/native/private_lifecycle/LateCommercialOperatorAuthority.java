package origins.qa.lifecycle;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.security.PublicKey;
import java.security.Signature;
import java.util.HexFormat;
import java.util.List;
import java.util.Set;
import net.fabricmc.loader.api.FabricLoader;
import java.util.UUID;
import net.minecraft.class_274;
import net.minecraft.class_5218;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.qa.lifecycle.LateCommercialRehearsalAdmission.*;

/** Real read-only source for the late private lifecycle custody, not a
 * registration/activation entrypoint. A separately provisioned public key and
 * operator-signed specific private permit are mandatory. Never deploy keys
 * from source, never infer approval from the exact OFF stage. */
final class LateCommercialOperatorAuthority implements Authority {
    static final String INSTALL_INVENTORY="10c165dcd2f9df51d21cdad40b05c8ba14a272b38a784c67e1c7dfbb7910f69e";
    private static final String DOMAIN="ORIGINS/late-commercial-private-activation/1";
    private static final List<String> ARMED=List.of(
        "owmc_gate","owca_gate","owxb_gate","owpg_g3","owpa_gate","owdsc_gate","owad_gate","owgt_gate","owhat_gate","owmft_gate",
        "owxft_gate","owpg_g1","owxk_gate","owrg_gate","ocs_ctl","owxsf_gate","owpg_g2","owxt_gate","owcpx_gate","owzt_foundry",
        "owsc_gate","owfs_gate","owml_gate","owpy_gate","owpr4_gate","owpc_gate","owst_gate","owrs4_gate","owcse_gate","owrf_gate",
        "owrc_gate","owxsh_gate","owxsh_cook","owcp_gate","owxmf_gate","owic_gate");
    record Permit(UUID run,UUID savedWorld,String archive,String geometry,String packset,String qualification,String commercial,
                  String pristineInventory,String rootPathSha256,int lastElapsedTick,List<String> enabledOrder,List<String> exactMods,List<UUID> testRoster,boolean explicitPrivateActivation,boolean operatorAttestsNoAuthAlteringMods){
        boolean valid(){
            return run!=null&&savedWorld!=null&&!run.equals(savedWorld)&&!run.equals(new UUID(0,0))&&!savedWorld.equals(new UUID(0,0))
                &&ARCHIVE.equals(archive)&&GEOMETRY.equals(geometry)&&PACKSET.equals(packset)
                &&QUAL.equals(qualification)&&COMMERCIAL.equals(commercial)&&INSTALL_INVENTORY.equals(pristineInventory)
                &&rootPathSha256!=null&&rootPathSha256.matches("[0-9a-f]{64}")&&lastElapsedTick>0&&lastElapsedTick<=24*60*60*20
                &&enabledOrder!=null&&enabledOrder.size()>=32&&enabledOrder.size()<=80
                &&LateNativePackInventory.exactOrder(enabledOrder,enabledOrder,enabledOrder,enabledOrder)
                &&exactMods!=null&&exactMods.size()>=4&&exactMods.size()<=250
                &&exactMods.equals(exactMods.stream().distinct().sorted().toList())
                &&exactMods.stream().allMatch(v->v!=null&&v.matches("[a-z0-9_.-]{1,64}@[A-Za-z0-9_.+:-]{1,120}"))
                &&exactMods.containsAll(List.of("minecraft@1.21.1","fabricloader@0.20.1","fabric-api@0.116.19+1.21.1","cobblemon@1.8.4+1.21.1"))
                &&testRoster!=null&&!testRoster.isEmpty()&&testRoster.size()<=2&&!testRoster.contains(new UUID(0,0))
                &&testRoster.equals(testRoster.stream().distinct().sorted().toList())
                &&explicitPrivateActivation&&operatorAttestsNoAuthAlteringMods;
        }
    }
    static byte[] payload(Permit p)throws IOException{
        if(p==null||!p.valid())throw new IOException("invalid private activation permit");
        var b=new ByteArrayOutputStream();
        try(var out=new DataOutputStream(b)){
            for(String v:List.of(DOMAIN,p.run.toString(),p.savedWorld.toString(),p.archive,p.geometry,p.packset,p.qualification,p.commercial,p.pristineInventory,p.rootPathSha256))
                out.writeUTF(v);
            out.writeInt(p.lastElapsedTick);out.writeInt(p.enabledOrder.size());
            for(String v:p.enabledOrder)out.writeUTF(v);
            out.writeInt(p.exactMods.size());for(String v:p.exactMods)out.writeUTF(v);
            out.writeInt(p.testRoster.size());for(UUID v:p.testRoster)out.writeUTF(v.toString());
            out.writeBoolean(p.explicitPrivateActivation);out.writeBoolean(p.operatorAttestsNoAuthAlteringMods);
        }
        return b.toByteArray();
    }
    static boolean verifies(PublicKey trusted,Permit p,byte[] signature){
        if(trusted==null||p==null||signature==null||signature.length!=64)return false;
        try{var verifier=Signature.getInstance("Ed25519");verifier.initVerify(trusted);verifier.update(payload(p));return verifier.verify(signature);}
        catch(IOException|GeneralSecurityException|RuntimeException denied){return false;}
    }
    private final MinecraftServer server;
    private final Permit permit;
    private final LateNativePackInventory.FileWitness files;
    private Request lastRequest;
    private LateNativePackInventory.NativeRead lastRead;
    private LateCommercialOperatorAuthority(MinecraftServer s,Permit p,LateNativePackInventory.FileWitness f){server=s;permit=p;files=f;}
    static String pathHash(Path p)throws GeneralSecurityException{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(p.toString().getBytes(StandardCharsets.UTF_8)));
    }
    static boolean online(MinecraftServer s){
        return s!=null&&s.method_18854()&&s.method_3860()&&s.method_3828()&&s.method_43500()&&!s.method_3724()&&java.net.Proxy.NO_PROXY.equals(s.method_36113());
    }
    private static boolean exactMods(Permit p){return exactMods(p.exactMods);}
    static boolean exactMods(List<String> mods){
        try{
            var actual=FabricLoader.getInstance().getAllMods().stream()
                .map(m->m.getMetadata().getId()+"@"+m.getMetadata().getVersion().getFriendlyString()).sorted().toList();
            return actual.equals(mods);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    boolean matches(Set<UUID> roster,UUID run,UUID world){
        return roster!=null&&permit.run.equals(run)&&permit.savedWorld.equals(world)&&Set.copyOf(permit.testRoster).equals(roster);
    }
    static boolean closedScoreboard(MinecraftServer s){
        try{
            var b=s.method_3845();var armed=class_9015.method_55422("#armed");
            for(String k:ARMED)if(!zero(b,armed,k))return false;
            return zero(b,class_9015.method_55422("#native_host"),"owic_host")
                &&zero(b,class_9015.method_55422("#survey"),"owsuv_gate");
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean zero(net.minecraft.class_269 b,class_9015 who,String key){
        var o=b.method_1170(key);if(o==null||o.method_1116()!=class_274.field_1468)return false;
        var v=b.method_55430(who,o);return v!=null&&v.method_55397()==0;
    }
    /** Called only by a future authorized host on the actual dedicated native
     * server thread after normal load, before any player joins or gates arm. */
    static LateCommercialOperatorAuthority candidateOnly(boolean enabled,MinecraftServer server,PublicKey provisionedTrustedOperator,
            Permit permit,byte[] signature,LateNativePackInventory.FileWitness files)throws IOException{
        if(!enabled)return null;
        if(!verifies(provisionedTrustedOperator,permit,signature)||!online(server)||server.method_3788()!=0
            ||files==null||!files.exact()||!closedScoreboard(server)||!exactMods(permit))
            throw new IOException("no independently signed exact private deployment or fresh native default-off gates");
        try{
            var nativeRoot=server.method_27050(class_5218.field_24188).toAbsolutePath().normalize();
            if(!pathHash(nativeRoot).equals(permit.rootPathSha256)||!nativeRoot.resolve("datapacks").equals(files.directory())
                ||server.method_3780()>permit.lastElapsedTick
                ||LateNativePackInventory.observe(server,files,permit.enabledOrder,server.method_3780())==null)
                throw new IOException("actual native installed path/pack registry differs from approved permit");
        }catch(GeneralSecurityException|RuntimeException unavailable){throw new IOException("native installation custody unavailable",unavailable);}
        return new LateCommercialOperatorAuthority(server,new Permit(permit.run,permit.savedWorld,permit.archive,permit.geometry,
            permit.packset,permit.qualification,permit.commercial,permit.pristineInventory,permit.rootPathSha256,permit.lastElapsedTick,
            List.copyOf(permit.enabledOrder),List.copyOf(permit.exactMods),List.copyOf(permit.testRoster),true,true),files);
    }
    @Override public Review current(Request q){
        lastRequest=null;lastRead=null;
        if(q==null||q.server()!=server||!permit.run.equals(q.run())||!permit.savedWorld.equals(q.savedWorld())
            ||q.tick()<0||q.tick()>permit.lastElapsedTick||q.tick()!=server.method_3780()||!online(server)||!exactMods(permit))return null;
        var nativeRead=LateNativePackInventory.observe(server,files,permit.enabledOrder,(int)q.tick());
        if(nativeRead==null)return null;
        lastRequest=q;lastRead=nativeRead;
        // The separate lifecycle factory checks exact Fabric/Cobblemon versions,
        // dedicated private runtime, roster, actual encryption and callbacks.
        // The signed permit is an operator attestation of the pristine audit;
        // it is not proof of a native save after later player writes.
        return new Review(q,ARCHIVE,GEOMETRY,QUAL,COMMERCIAL,PACKSET,55,31,true,true,true,true,true,true);
    }
    @Override public LateNativePackInventory.NativeRead actualNativeRegistry(Request q){
        if(q==null||q!=lastRequest)return null;
        var r=lastRead;lastRequest=null;lastRead=null;
        return r!=null&&r.exact(server,q.tick())?r:null;
    }
}
