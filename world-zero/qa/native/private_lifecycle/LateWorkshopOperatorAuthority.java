package origins.qa.lifecycle;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.security.GeneralSecurityException;
import java.security.PublicKey;
import java.security.Signature;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_5218;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.qa.lifecycle.LateWorkshopRehearsalAdmission.*;

/** Independent signed 32-pack authorization; never an automatic promotion
 * from the earlier stage. No key, server or activation is provisioned here. */
final class LateWorkshopOperatorAuthority implements Authority{
    static final String INVENTORY="72b5f95c65ddc738de3a869059690484fe9d73366b2d27c3ef25b1ebf24ff70e";
    static final String DOMAIN="ORIGINS/late-workshop-private-activation/1";
    record Permit(UUID run,UUID world,String archive,String geometry,String input,String packset,String pristineInventory,
                  String rootPath,int lastTick,List<String> enabledOrder,List<String> mods,List<UUID> roster,
                  boolean explicitPrivateActivation,boolean operatorAttestsNoAuthAlteringMods){
        boolean valid(){
            return run!=null&&world!=null&&!run.equals(world)&&!run.equals(new UUID(0,0))&&!world.equals(new UUID(0,0))
                &&ARCHIVE.equals(archive)&&GEOMETRY.equals(geometry)&&INPUT.equals(input)&&PACKSET.equals(packset)&&INVENTORY.equals(pristineInventory)
                &&rootPath!=null&&rootPath.matches("[0-9a-f]{64}")&&lastTick>0&&lastTick<=24*60*60*20
                &&enabledOrder!=null&&enabledOrder.size()>=33&&enabledOrder.size()<=80
                &&LateNativePackInventory.exactWorkshopOrder(enabledOrder,enabledOrder,enabledOrder,enabledOrder)
                &&mods!=null&&mods.size()>=4&&mods.size()<=250&&mods.equals(mods.stream().distinct().sorted().toList())
                &&mods.stream().allMatch(v->v.matches("[a-z0-9_.-]{1,64}@[A-Za-z0-9_.+:-]{1,120}"))
                &&mods.containsAll(List.of("minecraft@1.21.1","fabricloader@0.20.1","fabric-api@0.116.19+1.21.1","cobblemon@1.8.4+1.21.1"))
                &&roster!=null&&!roster.isEmpty()&&roster.size()<=2&&!roster.contains(new UUID(0,0))&&roster.equals(roster.stream().distinct().sorted().toList())
                &&explicitPrivateActivation&&operatorAttestsNoAuthAlteringMods;
        }
    }
    static byte[] payload(Permit p)throws IOException{
        if(p==null||!p.valid())throw new IOException("invalid separate 32 approval");
        var b=new ByteArrayOutputStream();
        try(var o=new DataOutputStream(b)){
            for(String x:List.of(DOMAIN,p.run.toString(),p.world.toString(),p.archive,p.geometry,p.input,p.packset,p.pristineInventory,p.rootPath))o.writeUTF(x);
            o.writeInt(p.lastTick);o.writeInt(p.enabledOrder.size());for(String x:p.enabledOrder)o.writeUTF(x);
            o.writeInt(p.mods.size());for(String x:p.mods)o.writeUTF(x);
            o.writeInt(p.roster.size());for(UUID x:p.roster)o.writeUTF(x.toString());
            o.writeBoolean(p.explicitPrivateActivation);o.writeBoolean(p.operatorAttestsNoAuthAlteringMods);
        }return b.toByteArray();
    }
    static boolean verifies(PublicKey key,Permit p,byte[] sig){
        if(key==null||sig==null||sig.length!=64)return false;
        try{var v=Signature.getInstance("Ed25519");v.initVerify(key);v.update(payload(p));return v.verify(sig);}
        catch(IOException|GeneralSecurityException|RuntimeException denied){return false;}
    }
    private final MinecraftServer server;private final Permit permit;private final LateNativePackInventory.FileWitness files;
    private Request last;private LateNativePackInventory.NativeRead read;
    private LateWorkshopOperatorAuthority(MinecraftServer s,Permit p,LateNativePackInventory.FileWitness f){server=s;permit=p;files=f;}
    boolean matches(Set<UUID> roster,UUID run,UUID world){return roster!=null&&permit.run.equals(run)&&permit.world.equals(world)&&Set.copyOf(permit.roster).equals(roster);}
    static LateWorkshopOperatorAuthority candidateOnly(boolean enabled,MinecraftServer s,PublicKey operator,Permit p,byte[] sig,LateNativePackInventory.FileWitness f)throws IOException{
        if(!enabled)return null;
        if(!verifies(operator,p,sig)||!LateCommercialOperatorAuthority.online(s)||s.method_3788()!=0||f==null||!f.exact()||!f.workshop()
            ||!LateCommercialOperatorAuthority.closedScoreboard(s)
            ||!LateCommercialOperatorAuthority.zero(s.method_3845(),class_9015.method_55422("#armed"),"owfn_gate")
            ||!LateCommercialOperatorAuthority.zero(s.method_3845(),class_9015.method_55422("#native_host"),"owfn_host")
            ||!LateCommercialOperatorAuthority.exactMods(p.mods))throw new IOException("separate authenticated 32 operator, roster and fresh default-off input gate required");
        try{
            var root=s.method_27050(class_5218.field_24188).toAbsolutePath().normalize();
            if(!LateCommercialOperatorAuthority.pathHash(root).equals(p.rootPath)||!root.resolve("datapacks").equals(f.directory())||s.method_3780()>p.lastTick
                ||LateNativePackInventory.observe(s,f,p.enabledOrder,s.method_3780())==null)throw new IOException("installed 32 registry scope differs");
        }catch(GeneralSecurityException|RuntimeException denied){throw new IOException("native 32 custody unavailable",denied);}
        return new LateWorkshopOperatorAuthority(s,new Permit(p.run,p.world,p.archive,p.geometry,p.input,p.packset,p.pristineInventory,p.rootPath,p.lastTick,
            List.copyOf(p.enabledOrder),List.copyOf(p.mods),List.copyOf(p.roster),true,true),f);
    }
    @Override public Review current(Request q){
        last=null;read=null;
        if(q==null||q.server()!=server||!permit.run.equals(q.run())||!permit.world.equals(q.savedWorld())||q.tick()<0||q.tick()>permit.lastTick
            ||q.tick()!=server.method_3780()||!LateCommercialOperatorAuthority.online(server)||!LateCommercialOperatorAuthority.exactMods(permit.mods))return null;
        var r=LateNativePackInventory.observe(server,files,permit.enabledOrder,(int)q.tick());if(r==null||!r.workshop())return null;
        last=q;read=r;return new Review(q,ARCHIVE,GEOMETRY,INPUT,PACKSET,55,32,true,true,true,true);
    }
    @Override public LateNativePackInventory.NativeRead nativeRegistry(Request q){
        if(q==null||q!=last)return null;var r=read;last=null;read=null;return r!=null&&r.exact(server,q.tick())?r:null;
    }
}
