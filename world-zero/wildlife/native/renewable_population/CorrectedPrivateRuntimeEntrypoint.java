package origins.nativeproof;
import java.nio.file.Path;
import java.time.Instant;
import net.fabricmc.api.DedicatedServerModInitializer;
/** Explicit deployment entrypoint. Never part of the default OFF review jar.
 * With explicit installation, missing signer/manifest is a startup failure,
 * not silent vanilla fallback or an automatically approved server. */
public final class CorrectedPrivateRuntimeEntrypoint implements DedicatedServerModInitializer{
 private static CorrectedPrivateRuntimeInstaller active;
 private static String required(String name){String v=System.getProperty(name);if(v==null||v.isBlank())throw new IllegalStateException("explicit private runtime configuration missing");return v;}
 public synchronized void onInitializeServer(){
  if(active!=null)throw new IllegalStateException("duplicate explicit runtime boot");
  try{
   var path=Path.of(required("origins.privateRuntime.manifest"));
   var sig=Path.of(required("origins.privateRuntime.manifestSignature"));
   var key=Path.of(required("origins.privateRuntime.configPublicKey"));
   var pin=required("origins.privateRuntime.configPublicKeySha");
   var d=CorrectedPrivateRuntimeManifest.read(path,sig,key,pin);
   var jar=Path.of(getClass().getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();
   var installer=CorrectedPrivateRuntimeManifest.prepare(d,jar,Instant.now().getEpochSecond());
   if(installer==null)throw new IllegalStateException("independent private runtime provisioning denied");
   if(!installer.registerBeforeServerStart()){installer.close();throw new IllegalStateException("explicit native registration refused");}
   active=installer;
  }catch(Exception|LinkageError denied){throw new IllegalStateException("explicit private runtime is not authorized or not ready",denied);}
 }
}
