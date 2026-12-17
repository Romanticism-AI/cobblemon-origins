package origins.nativeproof;

import java.lang.reflect.Proxy;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Optional;
import java.util.UUID;
import net.fabricmc.api.DedicatedServerModInitializer;

public final class UncertifiedWildBoot implements DedicatedServerModInitializer {
    private static final String PIN="77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
    private static final System.Logger LOG=System.getLogger("origins.wild_boot_qa");

    @Override public void onInitializeServer() {
        try {
            Class<?> lifecycle=Class.forName("net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents");
            Class<?> callback=Class.forName(lifecycle.getName()+"$ServerStarted");
            Object hook=Proxy.newProxyInstance(callback.getClassLoader(),new Class<?>[]{callback},(proxy,method,args)->{
                if(method.getDeclaringClass()==Object.class) return switch(method.getName()){
                    case "hashCode" -> System.identityHashCode(proxy);
                    case "toString" -> "ORIGINS non-activating end-observer probe";
                    case "equals" -> proxy==args[0];
                    default -> null;
                };
                if(args!=null && args.length==1) check(args[0]);
                return null;
            });
            Class.forName("net.fabricmc.fabric.api.event.Event").getMethod("register",Object.class)
                .invoke(lifecycle.getField("SERVER_STARTED").get(null),hook);
        } catch(Exception e){ throw new IllegalStateException("setup probe failed",e); }
    }
    private static void check(Object server) throws Exception {
        boolean main=Boolean.TRUE.equals(server.getClass().getMethod("method_18854").invoke(server));
        if(!main) throw new IllegalStateException("not on authoritative server thread");
        var cl=UncertifiedWildBoot.class.getClassLoader();
        var n=Class.forName("com.cobblemon.mod.common.api.events.CobblemonEvents",false,cl);
        var e=Class.forName("com.cobblemon.mod.common.api.events.battles.BattleEndedEvent",false,cl);
        n.getField("BATTLE_ENDED"); // declaration only; never reads, emits or subscribes to the signal
        URI a=n.getProtectionDomain().getCodeSource().getLocation().toURI();
        URI b=e.getProtectionDomain().getCodeSource().getLocation().toURI();
        boolean exact=false;
        if(a.equals(b) && a.getScheme().equals("file") && Files.isRegularFile(Path.of(a))){
            try(var in=Files.newInputStream(Path.of(a))){
                var md=MessageDigest.getInstance("SHA-256");
                byte[] buf=new byte[65536];
                for(int count;(count=in.read(buf))!=-1;) md.update(buf,0,count);
                exact=PIN.equals(HexFormat.of().formatHex(md.digest()));
            }
        }
        try {
            AutoCloseable unexpectedlyArmed = WildDropEndObserver.openPrivate(new WildDropEndObserver.Host(){
                @Override public boolean privateSandbox(){return false;}
                @Override public boolean serverThread(){return main;}
                @Override public Optional<WildDropEndObserver.ManagedBinding> current(
                    Object player,Object wild,UUID specimen,UUID participant,UUID battle){
                    throw new AssertionError("OFF probe must never consult a target");
                }
                @Override public void observed(WildDropEndObserver.Observation snapshot){
                    throw new AssertionError("OFF probe must never observe a victory");
                }
            },cl);
            unexpectedlyArmed.close();
            throw new AssertionError("uncertified host did not fail closed");
        } catch(IllegalStateException expected){
            if(!"private server only".equals(expected.getMessage())) throw expected;
            LOG.log(System.Logger.Level.INFO, "ORIGINS_WILD_BOOT_QA_OFF host=uncertified exactLoadedJar="+exact
                    +" realServerThread="+main+" subscriber=none target=none award=none");
        }
    }
}
