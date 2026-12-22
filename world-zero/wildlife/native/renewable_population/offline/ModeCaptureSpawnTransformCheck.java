import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.FabricLauncher;
import net.fabricmc.loader.impl.launch.FabricLauncherBase;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.transformer.IMixinTransformer;
/** Test-only exact released Mixin transform. No target class loading or server. */
final class ModeCaptureSpawnTransformCheck {
    private static final String ROOT="com.cobblemon.mod.common.";
    private static byte[] bytes(ClassLoader l,String dotted)throws Exception{
        try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
    }
    public static void main(String[] args)throws Exception{
        var loader=ModeCaptureSpawnTransformCheck.class.getClassLoader();
        var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);
        properties.setAccessible(true);properties.invoke(null,new HashMap<>());
        FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(loader,new Class<?>[]{FabricLauncher.class},
            (self,method,p)->switch(method.getName()){
                case "getEnvironmentType" -> EnvType.SERVER;
                case "getTargetClassLoader" -> loader;
                case "isDevelopment","isClassLoaded" -> false;
                case "getResourceAsStream" -> loader.getResourceAsStream((String)p[0]);
                case "getClassByteArray" -> bytes(loader,(String)p[0]);
                default -> throw new UnsupportedOperationException(method.getName());
            }));
        MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        Mixins.addConfiguration("origins.mode-capture-spawn.offline-test.mixins.json");
        var finish=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");finish.setAccessible(true);finish.invoke(null);
        var transform=(IMixinTransformer)env.getActiveTransformer();
        for(var entry:Map.ofEntries(
                Map.entry("entity.pokeball.EmptyPokeBallEntity",List.of("stockCatchability","failedRoll","released","missDrop")),
                Map.entry("item.PokeBallItem",List.of("denyWrongPaidHand","witnessLaunch","witnessDebit")),
                Map.entry("net.serverhandling.ChallengeHandler",List.of("denyManagedCaptureChallenge","withholdV2OrdinaryFirstPacket","observeV2OrdinaryRejection")),
                Map.entry("net.minecraft.class_1542",List.of("beforeMissPickup","afterMissPickup","missMerge","missReplacement")),
                Map.entry("net.minecraft.class_3218",List.of("observeModeV2OrdinaryFlush")),
                Map.entry("api.storage.adapter.flatfile.OneToOneFileStoreAdapter",List.of("observeOnlineStore")),
                Map.entry("net.serverhandling.storage.SendOutPokemonHandler",List.of("holdOwnedSend")),
                Map.entry("net.serverhandling.storage.pc.ReleasePartyPokemonHandler",List.of("holdOwnedPartyRelease")),
                Map.entry("net.serverhandling.storage.party.ReleasePCPokemonHandler",List.of("holdOwnedPCRelease")),
                Map.entry("trade.ActiveTrade",List.of("holdOwnedOffer","holdOwnedAcceptance","holdOwnedPerform")),
                Map.entry("trade.TradeManager",List.of("holdOwnedActualTrade")),
                Map.entry("battles.BattleRegistry",List.of("holdOwnedBattle"))).entrySet()){
            String dotted=entry.getKey().startsWith("net.minecraft.")?entry.getKey():ROOT+entry.getKey();byte[] output=transform.transformClass(env,dotted,bytes(loader,dotted));
            var result=new ClassNode();new ClassReader(output).accept(result,0);
            for(String suffix:entry.getValue()){
                var matches=result.methods.stream().filter(m->m.name.endsWith("$origins$"+suffix)).toList();
                if(matches.size()!=1)throw new AssertionError("missing exact native hook "+suffix);
                var merged=matches.getFirst();int bridge=0,hook=0;
                for(var insn:merged.instructions.toArray())if(insn instanceof MethodInsnNode call&&(call.owner.equals("origins/nativeproof/ModeCaptureNativeObserver")||call.owner.equals("origins/nativeproof/ModeOrdinaryFirstEngagementHost")||call.owner.equals("origins/nativeproof/ModeOrdinaryNativeSaveBoundary")||call.owner.equals("origins/nativeproof/ModeCaptureNativeSaveBoundary")||call.owner.equals("origins/nativeproof/ModeCaptureOnlineStoreWitness")||call.owner.equals("origins/nativeproof/ModeCaptureOwnedCustody")||call.owner.equals("origins/nativeproof/ModeCaptureSpawnHost")))bridge++;
                if(bridge!=(suffix.equals("observeModeV2OrdinaryFlush")||suffix.equals("holdOwnedActualTrade")?2:1))throw new AssertionError("missing one observer bridge "+suffix);
                for(var method:result.methods)for(var insn:method.instructions.toArray())if(insn instanceof MethodInsnNode call&&call.name.equals(merged.name)){
                    hook++;new Analyzer<>(new BasicVerifier()).analyze(result.name,method);
                }
                if(hook!=(suffix.equals("afterMissPickup")||suffix.equals("observeModeV2OrdinaryFlush")?2:1))throw new AssertionError("wrong native call census "+suffix+" "+hook);
                new Analyzer<>(new BasicVerifier()).analyze(result.name,merged);
            }
            var expected=switch(entry.getKey()){
                case "entity.pokeball.EmptyPokeBallEntity" -> List.of("CatchabilityMounted","FailureMounted","MissMounted");
                case "item.PokeBallItem" -> List.of("UseMounted","ThrowMounted");
                case "net.minecraft.class_1542" -> List.of("PickupMounted");
                case "net.minecraft.class_3218" -> List.of("SaveMounted","CaptureSaveMounted");
                case "api.storage.adapter.flatfile.OneToOneFileStoreAdapter" -> List.of("OnlineStoreMounted");
                case "net.serverhandling.storage.SendOutPokemonHandler" -> List.of("SendMounted");
                case "net.serverhandling.storage.pc.ReleasePartyPokemonHandler" -> List.of("PartyMounted");
                case "net.serverhandling.storage.party.ReleasePCPokemonHandler" -> List.of("PCMounted");
                case "trade.ActiveTrade" -> List.of("TradeMounted");
                case "trade.TradeManager" -> List.of("TradeManagerMounted");
                case "battles.BattleRegistry" -> List.of("BattleMounted");
                default -> List.of("ChallengeMounted","GateMounted");
            };
            for(var i:expected)if(!result.interfaces.contains(i.equals("GateMounted")?"origins/nativeproof/ModeOrdinaryFirstEngagementHost$GateMounted":i.equals("SaveMounted")?"origins/nativeproof/ModeOrdinaryNativeSaveBoundary$SaveMounted":i.equals("CaptureSaveMounted")?"origins/nativeproof/ModeCaptureNativeSaveBoundary$SaveMounted":i.equals("OnlineStoreMounted")?"origins/nativeproof/ModeCaptureOnlineStoreWitness$Mounted":List.of("SendMounted","PartyMounted","PCMounted","TradeMounted","TradeManagerMounted","BattleMounted").contains(i)?"origins/nativeproof/ModeCaptureOwnedCustody$"+i:"origins/nativeproof/ModeCaptureSpawnHost$"+i))throw new AssertionError("missing transformed marker "+i);
            if(args.length==1){var path=Path.of(args[0]).resolve(result.name+".class");Files.createDirectories(path.getParent());Files.write(path,output);}
            System.out.println("PASS actual offline transform "+dotted+" "+expected+" "+entry.getValue());
        }
    }
}
