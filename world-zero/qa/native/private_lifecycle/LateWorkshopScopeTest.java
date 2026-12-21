package origins.qa.lifecycle;

import java.io.IOException;
import java.nio.file.Path;
import java.nio.file.Files;
import java.security.KeyPairGenerator;
import java.security.Signature;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.zip.ZipFile;
import static origins.qa.lifecycle.LateWorkshopRehearsalAdmission.*;
final class LateWorkshopScopeTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    public static void main(String[] args)throws Exception{
        var order=new ArrayList<String>();order.add("vanilla");order.add("fabric");order.addAll(LateNativePackInventory.WORKSHOP_IDS);
        need(LateNativePackInventory.exactWorkshopOrder(order,order,order,order));
        need(!LateNativePackInventory.exactOrder(order,order,order,order));
        var old=new ArrayList<String>();old.add("vanilla");old.add("fabric");old.addAll(LateNativePackInventory.FILE_IDS);
        need(!LateNativePackInventory.exactWorkshopOrder(old,old,old,old));
        var mods=new ArrayList<>(List.of("minecraft@1.21.1","fabricloader@0.20.1","fabric-api@0.116.19+1.21.1","cobblemon@1.8.4+1.21.1"));mods.sort(String::compareTo);
        var run=new UUID(1,1);var world=new UUID(1,2);var roster=List.of(new UUID(1,3));
        var p=new LateWorkshopOperatorAuthority.Permit(run,world,ARCHIVE,GEOMETRY,INPUT,PACKSET,LateWorkshopOperatorAuthority.INVENTORY,"a".repeat(64),1200,order,mods,roster,true,true);
        need(p.valid());
        var pair=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();var sig=Signature.getInstance("Ed25519");sig.initSign(pair.getPrivate());sig.update(LateWorkshopOperatorAuthority.payload(p));byte[] signed=sig.sign();
        need(LateWorkshopOperatorAuthority.verifies(pair.getPublic(),p,signed));
        var wrong=new LateWorkshopOperatorAuthority.Permit(run,world,LateCommercialRehearsalAdmission.ARCHIVE,GEOMETRY,INPUT,PACKSET,LateWorkshopOperatorAuthority.INVENTORY,"a".repeat(64),1200,order,mods,roster,true,true);
        need(!wrong.valid()&&!LateWorkshopOperatorAuthority.verifies(pair.getPublic(),wrong,signed));
        var q=new Request(new Object(),run,world,10);
        need(shape(new Review(q,ARCHIVE,GEOMETRY,INPUT,PACKSET,55,32,true,true,true,true),q));
        need(!shape(new Review(q,LateCommercialRehearsalAdmission.ARCHIVE,GEOMETRY,INPUT,LateCommercialRehearsalAdmission.PACKSET,55,31,true,true,true,true),q));
        need(!verifiedLive(null,null,run,world,10));
        need(LateWorkshopOperatorAuthority.candidateOnly(false,null,null,null,null,null)==null);
        var off=FabricPrivateLifecycle.lateWorkshopCombatCandidateOnly(false,null,null,null,null,null,null,null,null,null);
        need(!off.evidence().isCurrentFactory()&&off.evidence().archive().isEmpty());
        need(FabricPrivateLifecycle.workshopGuardianSelectionOnly(false,null,null,null).refresh(null,null,0)==GuardianSelectionLease.Outcome.OFF);
        need(FabricPrivateLifecycle.workshopHuntProgressionOnly(false,null,null).read(null,null,0).isEmpty());
        need(!LateNativeLifecycleRegistration.registerWorkshop(false,null,null,null,null,null,null,null,null,null,null).active());
        try{LateWorkshopOperatorAuthority.candidateOnly(true,null,pair.getPublic(),p,signed,null);throw new AssertionError("no actual native runtime");}catch(IOException expected){n++;}
        if(args.length>0){
            var archive=Path.of(args[0]);need(FabricPrivateLifecycle.lateWorkshopArchive(archive)&&!FabricPrivateLifecycle.lateCommercialArchive(archive));
            var dir=Files.createTempDirectory("origins-32-pack-proof").toRealPath();
            try(var z=new ZipFile(args[0])){
                for(String file:LateNativePackInventory.WORKSHOP_FILES.keySet()){
                    try(var in=z.getInputStream(z.getEntry("ORIGINS-Staged-Late-Workshop-OFF/datapacks/"+file))){Files.copy(in,dir.resolve(file));}}
                need(LateNativePackInventory.scanWorkshopOffThread(dir).workshop());
                try{LateNativePackInventory.scanOffThread(dir);throw new AssertionError("31 alias");}catch(IOException expected){n++;}
            }finally{try(var list=Files.list(dir)){for(var f:list.toList())Files.delete(f);}Files.delete(dir);}
        }
        System.out.println("PASS "+n+" separate exact 32 operator/archive/pack/hash/roster and 31 alias refusals; no live registration");
    }
}
